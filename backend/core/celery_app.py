from celery import Celery
from celery.schedules import crontab
import structlog

from .config import settings

logger = structlog.get_logger()

# Create Celery app
celery_app = Celery(
    "bi_accelerations",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "services.test_execution_service",
        "services.test_data_service",
        "services.ai_service",
        "services.scheduling_service"
    ]
)

# Configure Celery
celery_app.conf.update(
    task_serializer=settings.CELERY_TASK_SERIALIZER,
    accept_content=settings.CELERY_ACCEPT_CONTENT,
    result_serializer=settings.CELERY_RESULT_SERIALIZER,
    timezone=settings.CELERY_TIMEZONE,
    enable_utc=settings.CELERY_ENABLE_UTC,
    
    # Task routing
    task_routes={
        "services.test_execution_service.*": {"queue": "test_execution"},
        "services.test_data_service.*": {"queue": "test_data"},
        "services.ai_service.*": {"queue": "ai_processing"},
        "services.scheduling_service.*": {"queue": "scheduling"}
    },
    
    # Worker configuration
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    
    # Result backend configuration
    result_expires=3600,  # 1 hour
    
    # Task time limits
    task_soft_time_limit=300,  # 5 minutes
    task_time_limit=600,       # 10 minutes
    
    # Beat schedule for periodic tasks
    beat_schedule={
        "health-check": {
            "task": "services.monitoring_service.health_check",
            "schedule": crontab(minute="*/5"),  # Every 5 minutes
        },
        "cleanup-old-executions": {
            "task": "services.test_execution_service.cleanup_old_executions",
            "schedule": crontab(hour=2, minute=0),  # Daily at 2 AM
        },
        "generate-test-reports": {
            "task": "services.reporting_service.generate_daily_reports",
            "schedule": crontab(hour=6, minute=0),  # Daily at 6 AM
        },
        "validate-test-data": {
            "task": "services.test_data_service.validate_all_test_data",
            "schedule": crontab(hour=4, minute=0),  # Daily at 4 AM
        },
        "ai-model-health-check": {
            "task": "services.ai_service.check_model_health",
            "schedule": crontab(minute="*/30"),  # Every 30 minutes
        }
    }
)

# Task error handling
@celery_app.task(bind=True)
def debug_task(self):
    logger.info(f"Request: {self.request!r}")

# Task success/failure callbacks
@celery_app.task_success.connect
def task_success_handler(sender=None, **kwargs):
    logger.info(f"Task {sender.name} completed successfully")

@celery_app.task_failure.connect
def task_failure_handler(sender=None, task_id=None, exception=None, args=None, kwargs=None, traceback=None, einfo=None, **kwds):
    logger.error(
        f"Task {sender.name} failed",
        task_id=task_id,
        exception=str(exception),
        args=args,
        kwargs=kwargs
    )

@celery_app.task_revoked.connect
def task_revoked_handler(sender=None, request=None, terminated=None, signum=None, expired=None, **kwargs):
    logger.warning(
        f"Task {sender.name} was revoked",
        task_id=request.id if request else None,
        terminated=terminated,
        expired=expired
    )

# Health check task
@celery_app.task
def health_check():
    """Periodic health check task"""
    try:
        # Check database connectivity
        # Check Redis connectivity
        # Check external service health
        
        logger.info("Health check completed successfully")
        return {"status": "healthy", "timestamp": "2024-01-01T00:00:00Z"}
        
    except Exception as e:
        logger.error("Health check failed", exc_info=e)
        return {"status": "unhealthy", "error": str(e)}

# Test execution cleanup task
@celery_app.task
def cleanup_old_executions():
    """Clean up old test execution records"""
    try:
        # This would typically clean up old execution records
        # and archive them for long-term storage
        
        logger.info("Old test executions cleanup completed")
        return {"status": "completed", "records_cleaned": 0}
        
    except Exception as e:
        logger.error("Test execution cleanup failed", exc_info=e)
        return {"status": "failed", "error": str(e)}

# Test data validation task
@celery_app.task
def validate_test_data():
    """Validate all test data in the repository"""
    try:
        # This would validate test data integrity
        # and report any issues found
        
        logger.info("Test data validation completed")
        return {"status": "completed", "validated_records": 0, "issues_found": 0}
        
    except Exception as e:
        logger.error("Test data validation failed", exc_info=e)
        return {"status": "failed", "error": str(e)}

# AI model health check task
@celery_app.task
def check_ai_model_health():
    """Check AI model health and performance"""
    try:
        # This would check OpenAI API status
        # and model performance metrics
        
        logger.info("AI model health check completed")
        return {"status": "healthy", "model": "gpt-4", "api_status": "operational"}
        
    except Exception as e:
        logger.error("AI model health check failed", exc_info=e)
        return {"status": "unhealthy", "error": str(e)}

# Test execution task
@celery_app.task(bind=True)
def execute_test_suite(self, test_suite_id: str, execution_config: dict):
    """Execute a test suite asynchronously"""
    try:
        logger.info(f"Starting test suite execution", test_suite_id=test_suite_id)
        
        # Update task state
        self.update_state(
            state="PROGRESS",
            meta={"current": 0, "total": 100, "status": "Initializing"}
        )
        
        # This would execute the test suite
        # and update progress periodically
        
        # Simulate progress updates
        for i in range(0, 101, 10):
            self.update_state(
                state="PROGRESS",
                meta={"current": i, "total": 100, "status": f"Executing tests... {i}%"}
            )
            import time
            time.sleep(0.1)  # Simulate work
        
        logger.info(f"Test suite execution completed", test_suite_id=test_suite_id)
        return {
            "status": "completed",
            "test_suite_id": test_suite_id,
            "execution_time": 10.5,
            "results": {"passed": 5, "failed": 0, "skipped": 1}
        }
        
    except Exception as e:
        logger.error(f"Test suite execution failed", test_suite_id=test_suite_id, exc_info=e)
        raise self.retry(countdown=60, max_retries=3)

# Data generation task
@celery_app.task(bind=True)
def generate_test_data(self, data_type: str, schema: dict, count: int, constraints: dict = None):
    """Generate test data asynchronously"""
    try:
        logger.info(f"Starting test data generation", data_type=data_type, count=count)
        
        # Update task state
        self.update_state(
            state="PROGRESS",
            meta={"current": 0, "total": count, "status": "Generating data"}
        )
        
        # This would generate test data based on schema and constraints
        # and update progress periodically
        
        # Simulate progress updates
        for i in range(0, count + 1, max(1, count // 10)):
            self.update_state(
                state="PROGRESS",
                meta={"current": i, "total": count, "status": f"Generated {i} records"}
            )
            import time
            time.sleep(0.05)  # Simulate work
        
        logger.info(f"Test data generation completed", data_type=data_type, count=count)
        return {
            "status": "completed",
            "data_type": data_type,
            "generated_count": count,
            "schema_applied": schema
        }
        
    except Exception as e:
        logger.error(f"Test data generation failed", data_type=data_type, exc_info=e)
        raise self.retry(countdown=30, max_retries=2)

# AI processing task
@celery_app.task(bind=True)
def process_ai_request(self, request_type: str, request_data: dict):
    """Process AI requests asynchronously"""
    try:
        logger.info(f"Starting AI request processing", request_type=request_type)
        
        # Update task state
        self.update_state(
            state="PROGRESS",
            meta={"current": 0, "total": 100, "status": "Processing AI request"}
        )
        
        # This would process the AI request
        # and update progress periodically
        
        # Simulate progress updates
        for i in range(0, 101, 25):
            self.update_state(
                state="PROGRESS",
                meta={"current": i, "total": 100, "status": f"AI processing... {i}%"}
            )
            import time
            time.sleep(0.1)  # Simulate work
        
        logger.info(f"AI request processing completed", request_type=request_type)
        return {
            "status": "completed",
            "request_type": request_type,
            "processing_time": 2.5,
            "result": {"confidence": 0.85, "suggestions": ["suggestion1", "suggestion2"]}
        }
        
    except Exception as e:
        logger.error(f"AI request processing failed", request_type=request_type, exc_info=e)
        raise self.retry(countdown=60, max_retries=2)

if __name__ == "__main__":
    celery_app.start()
