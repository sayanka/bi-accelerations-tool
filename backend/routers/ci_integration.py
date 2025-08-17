from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional, Dict, Any
import structlog
import json
import asyncio
from datetime import datetime, time

from ..core.database import get_db, TestCase, TestExecution, TestSuite, JiraIntegration
from ..schemas.ci_integration import (
    TestExecutionRequest, TestExecutionResponse, TestSuiteRequest,
    TestSuiteResponse, JiraIntegrationRequest, JiraIntegrationResponse,
    ScheduledExecutionRequest, ScheduledExecutionResponse
)
from ..services.test_execution_service import TestExecutionService
from ..services.jira_integration_service import JiraIntegrationService
from ..services.scheduling_service import SchedulingService
from ..services.docker_service import DockerService

router = APIRouter()
logger = structlog.get_logger()

# Initialize services
test_execution_service = TestExecutionService()
jira_integration_service = JiraIntegrationService()
scheduling_service = SchedulingService()
docker_service = DockerService()

@router.post("/execute/headless", response_model=TestExecutionResponse)
async def headless_and_parallel_execution(
    request: TestExecutionRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Headless and parallel execution of tests
    """
    try:
        logger.info("Starting headless test execution", test_case_ids=request.test_case_ids)
        
        # Get test cases
        test_cases_result = await db.execute(
            select(TestCase).where(TestCase.id.in_(request.test_case_ids))
        )
        test_cases = test_cases_result.scalars().all()
        
        if not test_cases:
            raise HTTPException(status_code=404, detail="No test cases found")
        
        # Execute tests in parallel
        execution_results = await test_execution_service.execute_tests_parallel(
            test_cases=test_cases,
            execution_config=request.execution_config,
            headless_mode=request.headless_mode
        )
        
        # Store execution records
        execution_records = []
        for result in execution_results:
            execution_record = TestExecution(
                test_case_id=result['test_case_id'],
                status=result['status'],
                start_time=result['start_time'],
                end_time=result['end_time'],
                duration=result['duration'],
                result_details=result['result_details'],
                error_message=result.get('error_message'),
                executed_by=request.executed_by,
                environment=request.environment
            )
            db.add(execution_record)
            execution_records.append(execution_record)
        
        await db.commit()
        
        # Add background task for result analysis
        background_tasks.add_task(
            test_execution_service.analyze_execution_results,
            execution_ids=[str(er.id) for er in execution_records]
        )
        
        logger.info("Headless test execution completed", executed_count=len(execution_results))
        return TestExecutionResponse(
            execution_id=str(execution_records[0].id) if execution_records else None,
            status="completed",
            results=execution_results,
            execution_summary={
                "total_tests": len(test_cases),
                "passed": len([r for r in execution_results if r['status'] == 'passed']),
                "failed": len([r for r in execution_results if r['status'] == 'failed']),
                "execution_time": sum(r.get('duration', 0) for r in execution_results)
            }
        )
        
    except Exception as e:
        logger.error("Error in headless test execution", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to execute tests")

@router.post("/schedule/off-hours", response_model=ScheduledExecutionResponse)
async def scheduled_executions_during_off_hours(
    request: ScheduledExecutionRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Scheduled executions during off-hours
    """
    try:
        logger.info("Scheduling off-hours test execution", test_suite_id=request.test_suite_id)
        
        # Validate off-hours schedule
        if not scheduling_service.is_off_hours_time(request.schedule_time):
            raise HTTPException(status_code=400, detail="Schedule time must be during off-hours")
        
        # Create scheduled execution
        scheduled_execution = await scheduling_service.schedule_test_execution(
            test_suite_id=request.test_suite_id,
            schedule_time=request.schedule_time,
            execution_config=request.execution_config,
            priority=request.priority,
            notifications=request.notifications
        )
        
        # Store in database
        test_suite_result = await db.execute(
            select(TestSuite).where(TestSuite.id == request.test_suite_id)
        )
        test_suite = test_suite_result.scalar_one_or_none()
        
        if test_suite:
            test_suite.execution_schedule = request.schedule_time.isoformat()
            await db.commit()
        
        logger.info("Off-hours execution scheduled successfully", schedule_id=scheduled_execution['schedule_id'])
        return ScheduledExecutionResponse(
            schedule_id=scheduled_execution['schedule_id'],
            status="scheduled",
            next_execution=scheduled_execution['next_execution'],
            schedule_details=scheduled_execution
        )
        
    except Exception as e:
        logger.error("Error scheduling off-hours execution", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to schedule execution")

@router.post("/jira/integrate", response_model=JiraIntegrationResponse)
async def jira_integration(
    request: JiraIntegrationRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Jira Integration for seamless project management
    """
    try:
        logger.info("Setting up Jira integration", project_key=request.project_key)
        
        # Test Jira connection
        connection_test = await jira_integration_service.test_connection(
            jira_url=request.jira_url,
            username=request.username,
            api_token=request.api_token
        )
        
        if not connection_test['success']:
            raise HTTPException(status_code=400, detail=f"Jira connection failed: {connection_test['error']}")
        
        # Create Jira integration record
        jira_integration = JiraIntegration(
            project_key=request.project_key,
            issue_type=request.issue_type,
            custom_fields=request.custom_fields
        )
        
        db.add(jira_integration)
        await db.commit()
        await db.refresh(jira_integration)
        
        # Configure integration
        integration_config = await jira_integration_service.configure_integration(
            integration_id=str(jira_integration.id),
            project_key=request.project_key,
            issue_type=request.issue_type,
            custom_fields=request.custom_fields,
            webhook_url=request.webhook_url
        )
        
        logger.info("Jira integration configured successfully", integration_id=str(jira_integration.id))
        return JiraIntegrationResponse(
            integration_id=str(jira_integration.id),
            status="active",
            project_key=request.project_key,
            connection_status="connected",
            webhook_configured=bool(request.webhook_url)
        )
        
    except Exception as e:
        logger.error("Error setting up Jira integration", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to setup Jira integration")

@router.post("/jira/create-issue")
async def create_jira_issue(
    request: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    """
    Create Jira issue from test execution results
    """
    try:
        logger.info("Creating Jira issue", test_execution_id=request.get("test_execution_id"))
        
        # Get test execution details
        execution_result = await db.execute(
            select(TestExecution).where(TestExecution.id == request["test_execution_id"])
        )
        execution = execution_result.scalar_one_or_none()
        
        if not execution:
            raise HTTPException(status_code=404, detail="Test execution not found")
        
        # Create Jira issue
        jira_issue = await jira_integration_service.create_issue(
            summary=request.get("summary", f"Test Execution Issue - {execution.status}"),
            description=request.get("description", execution.error_message or "Test execution issue"),
            issue_type=request.get("issue_type", "Bug"),
            priority=request.get("priority", "Medium"),
            test_execution_id=str(execution.id),
            attachments=request.get("attachments", [])
        )
        
        logger.info("Jira issue created successfully", issue_key=jira_issue['key'])
        return {
            "message": "Jira issue created successfully",
            "issue_key": jira_issue['key'],
            "issue_url": jira_issue['url'],
            "test_execution_id": str(execution.id)
        }
        
    except Exception as e:
        logger.error("Error creating Jira issue", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to create Jira issue")

@router.post("/docker/containerize")
async def containerized_execution_with_docker(
    request: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    """
    Containerized execution with Docker
    """
    try:
        logger.info("Setting up containerized execution", test_suite_id=request.get("test_suite_id"))
        
        # Get test suite
        test_suite_result = await db.execute(
            select(TestSuite).where(TestSuite.id == request["test_suite_id"])
        )
        test_suite = test_suite_result.scalar_one_or_none()
        
        if not test_suite:
            raise HTTPException(status_code=404, detail="Test suite not found")
        
        # Create Docker container
        container_config = await docker_service.create_test_container(
            test_suite=test_suite,
            environment=request.get("environment", "test"),
            resources=request.get("resources", {}),
            network_config=request.get("network_config", {})
        )
        
        # Execute tests in container
        execution_result = await docker_service.execute_tests_in_container(
            container_id=container_config['container_id'],
            test_commands=request.get("test_commands", []),
            timeout=request.get("timeout", 300)
        )
        
        # Cleanup container
        await docker_service.cleanup_container(container_config['container_id'])
        
        logger.info("Containerized execution completed", container_id=container_config['container_id'])
        return {
            "message": "Containerized execution completed",
            "container_id": container_config['container_id'],
            "execution_result": execution_result,
            "execution_time": execution_result.get('duration', 0)
        }
        
    except Exception as e:
        logger.error("Error in containerized execution", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to execute containerized tests")

@router.post("/dashboard/report")
async def custom_dashboard_for_transparent_reporting(
    request: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    """
    Custom dashboard for transparent reporting
    """
    try:
        logger.info("Generating custom dashboard report", report_type=request.get("report_type"))
        
        # Generate report based on type
        if request.get("report_type") == "execution_summary":
            report = await test_execution_service.generate_execution_summary(
                start_date=request.get("start_date"),
                end_date=request.get("end_date"),
                environment=request.get("environment"),
                test_suite_id=request.get("test_suite_id")
            )
        elif request.get("report_type") == "coverage_analysis":
            report = await test_execution_service.generate_coverage_analysis(
                test_suite_id=request.get("test_suite_id"),
                environment=request.get("environment")
            )
        elif request.get("report_type") == "performance_metrics":
            report = await test_execution_service.generate_performance_metrics(
                start_date=request.get("start_date"),
                end_date=request.get("end_date"),
                test_type=request.get("test_type")
            )
        else:
            raise HTTPException(status_code=400, detail="Invalid report type")
        
        # Store report in database or cache
        report_metadata = {
            "report_type": request.get("report_type"),
            "generated_at": datetime.utcnow().isoformat(),
            "parameters": request,
            "report_size": len(str(report))
        }
        
        logger.info("Dashboard report generated successfully", report_type=request.get("report_type"))
        return {
            "report": report,
            "metadata": report_metadata,
            "export_formats": ["json", "csv", "pdf"]
        }
        
    except Exception as e:
        logger.error("Error generating dashboard report", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to generate report")

@router.post("/alerts/automated")
async def automated_alerts(
    request: Dict[str, Any],
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Automated alerts for test failures and issues
    """
    try:
        logger.info("Setting up automated alerts", alert_type=request.get("alert_type"))
        
        # Configure alert rules
        alert_config = await scheduling_service.configure_alert_rules(
            alert_type=request.get("alert_type"),
            conditions=request.get("conditions", {}),
            channels=request.get("channels", []),
            recipients=request.get("recipients", []),
            escalation_rules=request.get("escalation_rules", {})
        )
        
        # Add background task for alert monitoring
        background_tasks.add_task(
            scheduling_service.monitor_alerts,
            alert_config_id=alert_config['config_id'],
            monitoring_interval=request.get("monitoring_interval", 60)
        )
        
        logger.info("Automated alerts configured successfully", alert_config_id=alert_config['config_id'])
        return {
            "message": "Automated alerts configured successfully",
            "alert_config_id": alert_config['config_id'],
            "status": "active",
            "monitoring_interval": request.get("monitoring_interval", 60)
        }
        
    except Exception as e:
        logger.error("Error setting up automated alerts", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to setup automated alerts")

@router.get("/executions", response_model=List[TestExecutionResponse])
async def get_test_executions(
    status: Optional[str] = None,
    environment: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """
    Get test execution history
    """
    try:
        query = select(TestExecution)
        
        if status:
            query = query.where(TestExecution.status == status)
        if environment:
            query = query.where(TestExecution.environment == environment)
        
        query = query.order_by(TestExecution.created_at.desc()).offset(offset).limit(limit)
        
        result = await db.execute(query)
        executions = result.scalars().all()
        
        return [TestExecutionResponse.from_orm(execution) for execution in executions]
        
    except Exception as e:
        logger.error("Error fetching test executions", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to fetch test executions")

@router.get("/executions/{execution_id}", response_model=TestExecutionResponse)
async def get_test_execution_by_id(
    execution_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get specific test execution by ID
    """
    try:
        result = await db.execute(select(TestExecution).where(TestExecution.id == execution_id))
        execution = result.scalar_one_or_none()
        
        if not execution:
            raise HTTPException(status_code=404, detail="Test execution not found")
        
        return TestExecutionResponse.from_orm(execution)
        
    except Exception as e:
        logger.error("Error fetching test execution by ID", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to fetch test execution")

@router.get("/status")
async def get_ci_integration_status():
    """
    Get overall CI integration status
    """
    try:
        # Check service statuses
        services_status = {
            "test_execution": await test_execution_service.get_status(),
            "jira_integration": await jira_integration_service.get_status(),
            "scheduling": await scheduling_service.get_status(),
            "docker": await docker_service.get_status()
        }
        
        overall_status = "healthy" if all(
            status.get("status") == "healthy" for status in services_status.values()
        ) else "degraded"
        
        return {
            "overall_status": overall_status,
            "services": services_status,
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error("Error getting CI integration status", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to get integration status")
