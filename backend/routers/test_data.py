from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional, Dict, Any
import structlog
import json
import asyncio

from ..core.database import get_db, TestData, User, TestCase
from ..schemas.test_data import (
    TestDataCreate, TestDataResponse, TestDataUpdate, 
    TestDataGenerationRequest, TestDataGenerationResponse,
    TestDataUtilizationRequest, TestDataUtilizationResponse
)
from ..services.test_data_service import TestDataService
from ..services.data_generation_service import DataGenerationService

router = APIRouter()
logger = structlog.get_logger()

# Initialize services
test_data_service = TestDataService()
data_generation_service = DataGenerationService()

@router.post("/repository", response_model=TestDataResponse)
async def establish_centralized_repository(
    test_data: TestDataCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Establish centralized test data repository
    """
    try:
        logger.info("Creating centralized test data repository", data_type=test_data.data_type)
        
        # Create test data entry
        db_test_data = TestData(
            name=test_data.name,
            data_type=test_data.data_type,
            data_schema=test_data.data_schema,
            sample_data=test_data.sample_data,
            environment=test_data.environment,
            created_by=test_data.created_by
        )
        
        db.add(db_test_data)
        await db.commit()
        await db.refresh(db_test_data)
        
        logger.info("Test data repository created successfully", test_data_id=str(db_test_data.id))
        return TestDataResponse.from_orm(db_test_data)
        
    except Exception as e:
        logger.error("Error creating test data repository", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to create test data repository")

@router.post("/generate", response_model=TestDataGenerationResponse)
async def automated_test_data_generation(
    request: TestDataGenerationRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Automated test data generation using APIs
    """
    try:
        logger.info("Starting automated test data generation", data_type=request.data_type)
        
        # Generate test data
        generated_data = await data_generation_service.generate_test_data(
            data_type=request.data_type,
            schema=request.schema,
            count=request.count,
            constraints=request.constraints,
            environment=request.environment
        )
        
        # Store generated data
        test_data = TestData(
            name=f"Generated {request.data_type} Data",
            data_type=request.data_type,
            data_schema=request.schema,
            sample_data=generated_data,
            environment=request.environment,
            created_by=request.created_by
        )
        
        db.add(test_data)
        await db.commit()
        await db.refresh(test_data)
        
        # Add background task for data validation
        background_tasks.add_task(
            data_generation_service.validate_generated_data,
            test_data_id=str(test_data.id),
            data=generated_data
        )
        
        logger.info("Test data generated successfully", test_data_id=str(test_data.id))
        return TestDataGenerationResponse(
            test_data=TestDataResponse.from_orm(test_data),
            generation_metadata={
                "method": "automated_api",
                "count": len(generated_data),
                "validation_status": "pending"
            }
        )
        
    except Exception as e:
        logger.error("Error generating test data", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to generate test data")

@router.post("/utilize", response_model=TestDataUtilizationResponse)
async def test_data_utilization_across_environments(
    request: TestDataUtilizationRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Test Data utilization across different environments
    """
    try:
        logger.info("Starting test data utilization", source_env=request.source_environment, target_env=request.target_environment)
        
        # Get source test data
        source_data_result = await db.execute(
            select(TestData).where(
                TestData.id == request.source_data_id,
                TestData.environment == request.source_environment
            )
        )
        source_data = source_data_result.scalar_one_or_none()
        
        if not source_data:
            raise HTTPException(status_code=404, detail="Source test data not found")
        
        # Transform data for target environment
        transformed_data = await test_data_service.transform_data_for_environment(
            source_data=source_data.sample_data,
            source_schema=source_data.data_schema,
            target_environment=request.target_environment,
            transformation_rules=request.transformation_rules
        )
        
        # Create new test data entry for target environment
        target_test_data = TestData(
            name=f"{source_data.name} - {request.target_environment}",
            data_type=source_data.data_type,
            data_schema=source_data.data_schema,
            sample_data=transformed_data,
            environment=request.target_environment,
            created_by=request.created_by
        )
        
        db.add(target_test_data)
        await db.commit()
        await db.refresh(target_test_data)
        
        logger.info("Test data utilization completed", target_data_id=str(target_test_data.id))
        return TestDataUtilizationResponse(
            source_data=TestDataResponse.from_orm(source_data),
            target_data=TestDataResponse.from_orm(target_test_data),
            transformation_summary={
                "records_transformed": len(transformed_data),
                "transformation_rules_applied": len(request.transformation_rules) if request.transformation_rules else 0
            }
        )
        
    except Exception as e:
        logger.error("Error in test data utilization", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to utilize test data")

@router.post("/integrated-setup")
async def integrated_ui_and_api_scripts(
    request: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    """
    Integrated UI and API Scripts for seamless data setup and utilization
    """
    try:
        logger.info("Starting integrated data setup", setup_type=request.get("setup_type"))
        
        # Execute data setup based on type
        if request.get("setup_type") == "api":
            setup_result = await test_data_service.setup_data_via_api(
                endpoint=request.get("api_endpoint"),
                data_payload=request.get("data_payload"),
                headers=request.get("headers", {}),
                authentication=request.get("authentication", {})
            )
        elif request.get("setup_type") == "ui":
            setup_result = await test_data_service.setup_data_via_ui(
                url=request.get("ui_url"),
                selectors=request.get("ui_selectors"),
                data_values=request.get("data_values"),
                browser_config=request.get("browser_config", {})
            )
        else:
            raise HTTPException(status_code=400, detail="Invalid setup type")
        
        # Store setup result
        setup_record = {
            "setup_type": request.get("setup_type"),
            "timestamp": asyncio.get_event_loop().time(),
            "result": setup_result,
            "metadata": request
        }
        
        logger.info("Integrated data setup completed", setup_type=request.get("setup_type"))
        return {
            "message": "Data setup completed successfully",
            "setup_result": setup_result,
            "setup_record": setup_record
        }
        
    except Exception as e:
        logger.error("Error in integrated data setup", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to complete data setup")

@router.get("/repository", response_model=List[TestDataResponse])
async def get_test_data_repository(
    data_type: Optional[str] = None,
    environment: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """
    Get test data from centralized repository with filtering
    """
    try:
        query = select(TestData)
        
        if data_type:
            query = query.where(TestData.data_type == data_type)
        if environment:
            query = query.where(TestData.environment == environment)
        
        query = query.offset(offset).limit(limit)
        
        result = await db.execute(query)
        test_data_list = result.scalars().all()
        
        return [TestDataResponse.from_orm(td) for td in test_data_list]
        
    except Exception as e:
        logger.error("Error fetching test data repository", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to fetch test data")

@router.get("/repository/{test_data_id}", response_model=TestDataResponse)
async def get_test_data_by_id(
    test_data_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get specific test data by ID
    """
    try:
        result = await db.execute(select(TestData).where(TestData.id == test_data_id))
        test_data = result.scalar_one_or_none()
        
        if not test_data:
            raise HTTPException(status_code=404, detail="Test data not found")
        
        return TestDataResponse.from_orm(test_data)
        
    except Exception as e:
        logger.error("Error fetching test data by ID", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to fetch test data")

@router.put("/repository/{test_data_id}", response_model=TestDataResponse)
async def update_test_data(
    test_data_id: str,
    test_data_update: TestDataUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update test data in repository
    """
    try:
        result = await db.execute(select(TestData).where(TestData.id == test_data_id))
        test_data = result.scalar_one_or_none()
        
        if not test_data:
            raise HTTPException(status_code=404, detail="Test data not found")
        
        # Update fields
        for field, value in test_data_update.dict(exclude_unset=True).items():
            setattr(test_data, field, value)
        
        await db.commit()
        await db.refresh(test_data)
        
        logger.info("Test data updated successfully", test_data_id=test_data_id)
        return TestDataResponse.from_orm(test_data)
        
    except Exception as e:
        logger.error("Error updating test data", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to update test data")

@router.delete("/repository/{test_data_id}")
async def delete_test_data(
    test_data_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete test data from repository
    """
    try:
        result = await db.execute(select(TestData).where(TestData.id == test_data_id))
        test_data = result.scalar_one_or_none()
        
        if not test_data:
            raise HTTPException(status_code=404, detail="Test data not found")
        
        await db.delete(test_data)
        await db.commit()
        
        logger.info("Test data deleted successfully", test_data_id=test_data_id)
        return {"message": "Test data deleted successfully"}
        
    except Exception as e:
        logger.error("Error deleting test data", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to delete test data")

@router.post("/upload")
async def upload_test_data_file(
    file: UploadFile = File(...),
    data_type: str = None,
    environment: str = None,
    created_by: str = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Upload test data file to repository
    """
    try:
        logger.info("Uploading test data file", filename=file.filename, data_type=data_type)
        
        # Read and parse file content
        content = await file.read()
        
        if file.filename.endswith('.json'):
            data = json.loads(content.decode())
        elif file.filename.endswith('.csv'):
            # Handle CSV parsing
            import pandas as pd
            import io
            df = pd.read_csv(io.StringIO(content.decode()))
            data = df.to_dict('records')
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")
        
        # Create test data entry
        test_data = TestData(
            name=f"Uploaded {file.filename}",
            data_type=data_type or "unknown",
            data_schema={"source": "file_upload", "filename": file.filename},
            sample_data=data,
            environment=environment or "default",
            created_by=created_by
        )
        
        db.add(test_data)
        await db.commit()
        await db.refresh(test_data)
        
        logger.info("Test data file uploaded successfully", test_data_id=str(test_data.id))
        return {
            "message": "File uploaded successfully",
            "test_data_id": str(test_data.id),
            "records_count": len(data)
        }
        
    except Exception as e:
        logger.error("Error uploading test data file", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to upload file")

@router.get("/statistics")
async def get_test_data_statistics(db: AsyncSession = Depends(get_db)):
    """
    Get statistics about test data repository
    """
    try:
        # Get basic counts
        total_data = await db.execute(select(TestData))
        total_count = len(total_data.scalars().all())
        
        # Get counts by type
        type_counts = {}
        data_types = await db.execute(select(TestData.data_type))
        for dt in data_types.scalars().all():
            type_counts[dt] = type_counts.get(dt, 0) + 1
        
        # Get counts by environment
        env_counts = {}
        environments = await db.execute(select(TestData.environment))
        for env in environments.scalars().all():
            env_counts[env] = env_counts.get(env, 0) + 1
        
        return {
            "total_test_data": total_count,
            "by_type": type_counts,
            "by_environment": env_counts,
            "last_updated": asyncio.get_event_loop().time()
        }
        
    except Exception as e:
        logger.error("Error fetching test data statistics", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to fetch statistics")
