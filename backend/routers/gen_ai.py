from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
import openai
import structlog
import json

from ..core.database import get_db, TestCase, AIConversation, User
from ..core.config import settings
from ..schemas.gen_ai import (
    ChatRequest, ChatResponse, TestCaseGenerationRequest, 
    TestCaseGenerationResponse, TestCasePrioritizationRequest,
    TestCasePrioritizationResponse, TestCaseAdaptationRequest,
    TestCaseAdaptationResponse
)
from ..services.ai_service import AIService
from ..services.test_analysis_service import TestAnalysisService

router = APIRouter()
logger = structlog.get_logger()

# Initialize OpenAI
if settings.OPENAI_API_KEY:
    openai.api_key = settings.OPENAI_API_KEY

# Initialize services
ai_service = AIService()
test_analysis_service = TestAnalysisService()

@router.post("/chat", response_model=ChatResponse)
async def test_reference_chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Test Reference Chat Bot - AI-powered assistance for test-related queries
    """
    try:
        logger.info("Processing chat request", user_id=request.user_id, message_length=len(request.message))
        
        # Get user context
        user_result = await db.execute(select(User).where(User.id == request.user_id))
        user = user_result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Generate AI response
        response = await ai_service.generate_chat_response(
            message=request.message,
            context=request.context,
            user_id=request.user_id
        )
        
        # Store conversation
        conversation = AIConversation(
            user_id=request.user_id,
            session_id=request.session_id,
            message=request.message,
            response=response.response,
            model_used=response.model_used,
            tokens_used=response.tokens_used
        )
        db.add(conversation)
        await db.commit()
        
        logger.info("Chat response generated successfully", tokens_used=response.tokens_used)
        return response
        
    except Exception as e:
        logger.error("Error in chat endpoint", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to process chat request")

@router.post("/identify-test-cases", response_model=List[dict])
async def autonomous_test_case_identification(
    request: dict,
    db: AsyncSession = Depends(get_db)
):
    """
    Autonomous Test Case Identification - AI-driven test case discovery
    """
    try:
        logger.info("Starting autonomous test case identification", requirements=request.get("requirements"))
        
        # Analyze requirements and identify test scenarios
        test_scenarios = await ai_service.identify_test_scenarios(
            requirements=request.get("requirements", ""),
            application_context=request.get("application_context", ""),
            existing_tests=request.get("existing_tests", [])
        )
        
        # Store identified scenarios for review
        # This could be stored in a separate table for review and approval
        
        logger.info("Test case identification completed", scenarios_count=len(test_scenarios))
        return test_scenarios
        
    except Exception as e:
        logger.error("Error in test case identification", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to identify test cases")

@router.post("/prioritize-test-cases", response_model=TestCasePrioritizationResponse)
async def autonomous_test_case_prioritization(
    request: TestCasePrioritizationRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Autonomous Test Case Prioritization - Smart ranking of test cases
    """
    try:
        logger.info("Starting test case prioritization", test_case_ids=request.test_case_ids)
        
        # Get test cases from database
        test_cases_result = await db.execute(
            select(TestCase).where(TestCase.id.in_(request.test_case_ids))
        )
        test_cases = test_cases_result.scalars().all()
        
        if not test_cases:
            raise HTTPException(status_code=404, detail="No test cases found")
        
        # Analyze and prioritize test cases
        prioritized_cases = await test_analysis_service.prioritize_test_cases(
            test_cases=test_cases,
            business_context=request.business_context,
            risk_factors=request.risk_factors,
            execution_constraints=request.execution_constraints
        )
        
        logger.info("Test case prioritization completed", prioritized_count=len(prioritized_cases))
        return TestCasePrioritizationResponse(
            prioritized_cases=prioritized_cases,
            prioritization_reasoning=prioritized_cases[0].get("reasoning", "") if prioritized_cases else ""
        )
        
    except Exception as e:
        logger.error("Error in test case prioritization", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to prioritize test cases")

@router.post("/generate-test-case", response_model=TestCaseGenerationResponse)
async def autonomous_test_case_creation(
    request: TestCaseGenerationRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Autonomous TC Creation - Automated test case generation
    """
    try:
        logger.info("Starting test case generation", requirements=request.requirements)
        
        # Generate test case using AI
        generated_test_case = await ai_service.generate_test_case(
            requirements=request.requirements,
            test_type=request.test_type,
            application_context=request.application_context,
            existing_patterns=request.existing_patterns
        )
        
        # Create test case in database
        test_case = TestCase(
            name=generated_test_case["name"],
            description=generated_test_case["description"],
            test_type=generated_test_case["test_type"],
            priority=generated_test_case["priority"],
            test_data_requirements=generated_test_case["test_data_requirements"],
            execution_script=generated_test_case["execution_script"],
            created_by=request.created_by
        )
        
        db.add(test_case)
        await db.commit()
        await db.refresh(test_case)
        
        logger.info("Test case generated and stored", test_case_id=str(test_case.id))
        return TestCaseGenerationResponse(
            test_case=test_case,
            generation_metadata=generated_test_case.get("metadata", {})
        )
        
    except Exception as e:
        logger.error("Error in test case generation", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to generate test case")

@router.post("/adapt-test-case", response_model=TestCaseAdaptationResponse)
async def test_case_dynamic_adaptation(
    request: TestCaseAdaptationRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Test Case Dynamic Adaptation - Real-time test case optimization
    """
    try:
        logger.info("Starting test case adaptation", test_case_id=request.test_case_id)
        
        # Get current test case
        test_case_result = await db.execute(
            select(TestCase).where(TestCase.id == request.test_case_id)
        )
        test_case = test_case_result.scalar_one_or_none()
        
        if not test_case:
            raise HTTPException(status_code=404, detail="Test case not found")
        
        # Analyze and adapt test case
        adapted_test_case = await test_analysis_service.adapt_test_case(
            test_case=test_case,
            execution_results=request.execution_results,
            environment_changes=request.environment_changes,
            business_requirements=request.business_requirements
        )
        
        # Update test case in database
        test_case.description = adapted_test_case["description"]
        test_case.execution_script = adapted_test_case["execution_script"]
        test_case.test_data_requirements = adapted_test_case["test_data_requirements"]
        
        await db.commit()
        await db.refresh(test_case)
        
        logger.info("Test case adapted successfully", test_case_id=str(test_case.id))
        return TestCaseAdaptationResponse(
            adapted_test_case=test_case,
            adaptation_reasoning=adapted_test_case["reasoning"],
            changes_made=adapted_test_case["changes_made"]
        )
        
    except Exception as e:
        logger.error("Error in test case adaptation", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to adapt test case")

@router.post("/self-heal")
async def self_healing(
    request: dict,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Self Healing - Automated test recovery and maintenance
    """
    try:
        logger.info("Starting self-healing process", test_case_id=request.get("test_case_id"))
        
        # Add self-healing task to background queue
        background_tasks.add_task(
            test_analysis_service.perform_self_healing,
            test_case_id=request.get("test_case_id"),
            failure_patterns=request.get("failure_patterns", []),
            recovery_strategies=request.get("recovery_strategies", [])
        )
        
        logger.info("Self-healing task queued successfully")
        return {"message": "Self-healing process initiated", "status": "queued"}
        
    except Exception as e:
        logger.error("Error in self-healing", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to initiate self-healing")

@router.get("/conversation-history/{user_id}")
async def get_conversation_history(
    user_id: str,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """
    Get conversation history for a user
    """
    try:
        conversations_result = await db.execute(
            select(AIConversation)
            .where(AIConversation.user_id == user_id)
            .order_by(AIConversation.created_at.desc())
            .limit(limit)
        )
        conversations = conversations_result.scalars().all()
        
        return {
            "conversations": conversations,
            "total_count": len(conversations)
        }
        
    except Exception as e:
        logger.error("Error fetching conversation history", exc_info=e)
        raise HTTPException(status_code=500, detail="Failed to fetch conversation history")
