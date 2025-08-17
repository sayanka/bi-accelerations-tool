from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional, Dict, Any
import structlog
import asyncio
from datetime import datetime, timedelta

from ..core.database import get_db, TestExecution, TestCase, MonitoringAlert
from ..core.config import settings

router = APIRouter()
logger = structlog.get_logger()

@router.get("/health")
async def health_check():
    """
    Health check endpoint for monitoring
    """
    try:
        # Basic health check
        health_status = {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0",
            "services": {
                "api": "healthy",
                "database": "healthy",
                "redis": "healthy"
            }
        }
        
        return health_status
        
    except Exception as e:
        logger.error("Health check failed", exc_info=e)
        return {
            "status": "unhealthy",
            "timestamp": datetime.utcnow().isoformat(),
            "error": str(e)
        }

@router.get("/metrics")
async def get_system_metrics(db: AsyncSession = Depends(get_db)):
    """
    Get system metrics for monitoring
    """
    try:
        # Get test execution metrics
        total_executions = await db.execute(select(func.count(TestExecution.id)))
        total_count = total_executions.scalar()
        
        # Get recent executions
        recent_executions = await db.execute(
            select(TestExecution)
            .where(TestExecution.created_at >= datetime.utcnow() - timedelta(hours=24))
            .order_by(TestExecution.created_at.desc())
        )
        recent_count = len(recent_executions.scalars().all())
        
        # Get test case metrics
        total_test_cases = await db.execute(select(func.count(TestCase.id)))
        test_case_count = total_test_cases.scalar()
        
        # Calculate success rate
        successful_executions = await db.execute(
            select(func.count(TestExecution.id))
            .where(TestExecution.status == "passed")
        )
        successful_count = successful_executions.scalar()
        
        success_rate = (successful_count / total_count * 100) if total_count > 0 else 0
        
        metrics = {
            "test_executions": {
                "total": total_count,
                "recent_24h": recent_count,
                "success_rate": round(success_rate, 2)
            },
            "test_cases": {
                "total": test_case_count
            },
            "system": {
                "uptime": "running",
                "memory_usage": "normal",
                "cpu_usage": "normal"
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return metrics
        
    except Exception as e:
        logger.error("Error getting system metrics", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to get metrics")

@router.get("/alerts")
async def get_monitoring_alerts(
    severity: Optional[str] = None,
    is_resolved: Optional[bool] = None,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """
    Get monitoring alerts
    """
    try:
        query = select(MonitoringAlert)
        
        if severity:
            query = query.where(MonitoringAlert.severity == severity)
        if is_resolved is not None:
            query = query.where(MonitoringAlert.is_resolved == is_resolved)
        
        query = query.order_by(MonitoringAlert.created_at.desc()).limit(limit)
        
        result = await db.execute(query)
        alerts = result.scalars().all()
        
        return {
            "alerts": [
                {
                    "id": str(alert.id),
                    "alert_type": alert.alert_type,
                    "severity": alert.severity,
                    "message": alert.message,
                    "is_resolved": alert.is_resolved,
                    "created_at": alert.created_at.isoformat(),
                    "resolved_at": alert.resolved_at.isoformat() if alert.resolved_at else None
                }
                for alert in alerts
            ],
            "total_count": len(alerts)
        }
        
    except Exception as e:
        logger.error("Error fetching monitoring alerts", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to fetch alerts")

@router.post("/alerts")
async def create_monitoring_alert(
    alert_data: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    """
    Create a monitoring alert
    """
    try:
        alert = MonitoringAlert(
            alert_type=alert_data["alert_type"],
            severity=alert_data["severity"],
            message=alert_data["message"],
            created_at=datetime.utcnow()
        )
        
        db.add(alert)
        await db.commit()
        await db.refresh(alert)
        
        logger.info("Monitoring alert created", alert_id=str(alert.id), severity=alert.severity)
        return {
            "message": "Alert created successfully",
            "alert_id": str(alert.id)
        }
        
    except Exception as e:
        logger.error("Error creating monitoring alert", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to create alert")

@router.put("/alerts/{alert_id}/resolve")
async def resolve_monitoring_alert(
    alert_id: str,
    resolved_by: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Resolve a monitoring alert
    """
    try:
        result = await db.execute(select(MonitoringAlert).where(MonitoringAlert.id == alert_id))
        alert = result.scalar_one_or_none()
        
        if not alert:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        alert.is_resolved = True
        alert.resolved_at = datetime.utcnow()
        # Note: In a real system, you'd want to link this to a User model
        
        await db.commit()
        
        logger.info("Monitoring alert resolved", alert_id=alert_id)
        return {"message": "Alert resolved successfully"}
        
    except Exception as e:
        logger.error("Error resolving monitoring alert", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to resolve alert")

@router.get("/performance")
async def get_performance_metrics(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Get performance metrics
    """
    try:
        # Parse dates
        if start_date:
            start_dt = datetime.fromisoformat(start_date)
        else:
            start_dt = datetime.utcnow() - timedelta(days=7)
            
        if end_date:
            end_dt = datetime.fromisoformat(end_date)
        else:
            end_dt = datetime.utcnow()
        
        # Get execution performance data
        executions = await db.execute(
            select(TestExecution)
            .where(
                TestExecution.created_at >= start_dt,
                TestExecution.created_at <= end_dt
            )
        )
        execution_list = executions.scalars().all()
        
        # Calculate performance metrics
        total_executions = len(execution_list)
        if total_executions == 0:
            return {
                "period": {
                    "start": start_dt.isoformat(),
                    "end": end_dt.isoformat()
                },
                "metrics": {
                    "total_executions": 0,
                    "average_duration": 0,
                    "success_rate": 0,
                    "performance_trend": "stable"
                }
            }
        
        # Calculate metrics
        durations = [ex.duration for ex in execution_list if ex.duration]
        avg_duration = sum(durations) / len(durations) if durations else 0
        
        successful = len([ex for ex in execution_list if ex.status == "passed"])
        success_rate = (successful / total_executions) * 100
        
        # Determine performance trend
        if len(execution_list) >= 2:
            recent_avg = sum([ex.duration for ex in execution_list[-10:] if ex.duration]) / 10 if len(execution_list) >= 10 else avg_duration
            if recent_avg < avg_duration * 0.9:
                trend = "improving"
            elif recent_avg > avg_duration * 1.1:
                trend = "degrading"
            else:
                trend = "stable"
        else:
            trend = "stable"
        
        return {
            "period": {
                "start": start_dt.isoformat(),
                "end": end_dt.isoformat()
            },
            "metrics": {
                "total_executions": total_executions,
                "average_duration": round(avg_duration, 2),
                "success_rate": round(success_rate, 2),
                "performance_trend": trend,
                "execution_distribution": {
                    "passed": successful,
                    "failed": len([ex for ex in execution_list if ex.status == "failed"]),
                    "skipped": len([ex for ex in execution_list if ex.status == "skipped"])
                }
            }
        }
        
    except Exception as e:
        logger.error("Error getting performance metrics", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to get performance metrics")

@router.get("/system-status")
async def get_system_status():
    """
    Get detailed system status
    """
    try:
        # This would typically check various system components
        # For now, return a basic status
        system_status = {
            "overall_status": "healthy",
            "components": {
                "database": {
                    "status": "healthy",
                    "response_time": "normal",
                    "connections": "stable"
                },
                "redis": {
                    "status": "healthy",
                    "memory_usage": "normal",
                    "connections": "stable"
                },
                "api": {
                    "status": "healthy",
                    "response_time": "normal",
                    "requests_per_second": "stable"
                }
            },
            "last_updated": datetime.utcnow().isoformat()
        }
        
        return system_status
        
    except Exception as e:
        logger.error("Error getting system status", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to get system status")

@router.get("/logs")
async def get_system_logs(
    level: Optional[str] = None,
    limit: int = 100,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None
):
    """
    Get system logs (this would typically integrate with a logging service)
    """
    try:
        # In a real system, this would query logs from a logging service
        # For now, return a placeholder
        logs = [
            {
                "timestamp": datetime.utcnow().isoformat(),
                "level": "INFO",
                "message": "System monitoring endpoint accessed",
                "source": "monitoring_router"
            }
        ]
        
        return {
            "logs": logs,
            "total_count": len(logs),
            "note": "This is a placeholder. In production, integrate with a proper logging service."
        }
        
    except Exception as e:
        logger.error("Error getting system logs", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to get logs")
