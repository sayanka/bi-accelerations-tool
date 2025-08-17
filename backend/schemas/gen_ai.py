from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID

class ChatRequest(BaseModel):
    user_id: UUID
    session_id: str = Field(..., description="Unique session identifier")
    message: str = Field(..., min_length=1, max_length=2000, description="User message")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Additional context for the AI")
    
class ChatResponse(BaseModel):
    response: str = Field(..., description="AI-generated response")
    model_used: str = Field(..., description="AI model used for generation")
    tokens_used: int = Field(..., description="Number of tokens consumed")
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Confidence in the response")
    suggested_actions: Optional[List[str]] = Field(default=None, description="Suggested next actions")
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class TestCaseGenerationRequest(BaseModel):
    requirements: str = Field(..., min_length=10, description="Test requirements description")
    test_type: str = Field(..., description="Type of test (api, ui, performance, etc.)")
    application_context: Optional[str] = Field(default=None, description="Application context")
    existing_patterns: Optional[List[Dict[str, Any]]] = Field(default=None, description="Existing test patterns")
    created_by: UUID = Field(..., description="User ID creating the test case")
    priority: Optional[str] = Field(default="medium", description="Test case priority")

class TestCaseGenerationResponse(BaseModel):
    test_case: Dict[str, Any] = Field(..., description="Generated test case")
    generation_metadata: Dict[str, Any] = Field(default_factory=dict, description="Generation metadata")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence in generated test case")
    suggested_improvements: Optional[List[str]] = Field(default=None, description="Suggested improvements")

class TestCasePrioritizationRequest(BaseModel):
    test_case_ids: List[UUID] = Field(..., min_items=1, description="List of test case IDs to prioritize")
    business_context: Optional[str] = Field(default=None, description="Business context for prioritization")
    risk_factors: Optional[List[str]] = Field(default=None, description="Risk factors to consider")
    execution_constraints: Optional[Dict[str, Any]] = Field(default=None, description="Execution constraints")

class TestCasePrioritizationResponse(BaseModel):
    prioritized_cases: List[Dict[str, Any]] = Field(..., description="Prioritized test cases")
    prioritization_reasoning: str = Field(..., description="Reasoning behind prioritization")
    risk_assessment: Optional[Dict[str, Any]] = Field(default=None, description="Risk assessment")
    execution_recommendations: Optional[List[str]] = Field(default=None, description="Execution recommendations")

class TestCaseAdaptationRequest(BaseModel):
    test_case_id: UUID = Field(..., description="ID of test case to adapt")
    execution_results: Optional[Dict[str, Any]] = Field(default=None, description="Previous execution results")
    environment_changes: Optional[Dict[str, Any]] = Field(default=None, description="Environment changes")
    business_requirements: Optional[Dict[str, Any]] = Field(default=None, description="Updated business requirements")

class TestCaseAdaptationResponse(BaseModel):
    adapted_test_case: Dict[str, Any] = Field(..., description="Adapted test case")
    adaptation_reasoning: str = Field(..., description="Reasoning behind adaptation")
    changes_made: List[str] = Field(..., description="List of changes made")
    impact_assessment: Optional[Dict[str, Any]] = Field(default=None, description="Impact assessment of changes")

class TestScenarioIdentificationRequest(BaseModel):
    requirements: str = Field(..., min_length=10, description="Requirements to analyze")
    application_context: Optional[str] = Field(default=None, description="Application context")
    existing_tests: Optional[List[Dict[str, Any]]] = Field(default=None, description="Existing test cases")
    coverage_goals: Optional[Dict[str, Any]] = Field(default=None, description="Test coverage goals")

class TestScenarioIdentificationResponse(BaseModel):
    identified_scenarios: List[Dict[str, Any]] = Field(..., description="Identified test scenarios")
    coverage_analysis: Dict[str, Any] = Field(..., description="Coverage analysis")
    risk_areas: List[str] = Field(..., description="Identified risk areas")
    recommendations: List[str] = Field(..., description="Testing recommendations")

class SelfHealingRequest(BaseModel):
    test_case_id: UUID = Field(..., description="ID of test case for self-healing")
    failure_patterns: List[Dict[str, Any]] = Field(..., description="Patterns of failures")
    recovery_strategies: Optional[List[str]] = Field(default=None, description="Recovery strategies to try")
    environment_context: Optional[Dict[str, Any]] = Field(default=None, description="Environment context")

class SelfHealingResponse(BaseModel):
    healing_status: str = Field(..., description="Status of healing process")
    applied_strategies: List[str] = Field(..., description="Strategies applied")
    recovery_result: Optional[Dict[str, Any]] = Field(default=None, description="Result of recovery attempt")
    next_steps: Optional[List[str]] = Field(default=None, description="Recommended next steps")

class AIConversationHistory(BaseModel):
    id: UUID
    user_id: UUID
    session_id: str
    message: str
    response: str
    model_used: Optional[str]
    tokens_used: Optional[int]
    created_at: datetime

class ConversationHistoryResponse(BaseModel):
    conversations: List[AIConversationHistory]
    total_count: int
    pagination: Optional[Dict[str, Any]] = Field(default=None, description="Pagination information")
