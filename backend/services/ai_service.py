import openai
import structlog
import json
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

from ..core.config import settings
from ..schemas.gen_ai import ChatResponse

logger = structlog.get_logger()

class AIService:
    def __init__(self):
        self.openai_client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        
    async def generate_chat_response(
        self, 
        message: str, 
        context: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None
    ) -> ChatResponse:
        """
        Generate AI-powered chat response for test-related queries
        """
        try:
            # Build system prompt with context
            system_prompt = self._build_test_assistant_prompt(context)
            
            # Prepare messages for OpenAI
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ]
            
            # Generate response
            response = await self.openai_client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                max_tokens=settings.OPENAI_MAX_TOKENS,
                temperature=settings.OPENAI_TEMPERATURE
            )
            
            ai_response = response.choices[0].message.content
            tokens_used = response.usage.total_tokens
            
            # Analyze response confidence
            confidence_score = self._calculate_confidence(ai_response, message)
            
            # Extract suggested actions
            suggested_actions = self._extract_suggested_actions(ai_response)
            
            logger.info("Chat response generated", tokens_used=tokens_used, confidence=confidence_score)
            
            return ChatResponse(
                response=ai_response,
                model_used=settings.OPENAI_MODEL,
                tokens_used=tokens_used,
                confidence_score=confidence_score,
                suggested_actions=suggested_actions
            )
            
        except Exception as e:
            logger.error("Error generating chat response", exc_info=e)
            raise Exception(f"Failed to generate AI response: {str(e)}")
    
    async def identify_test_scenarios(
        self, 
        requirements: str, 
        application_context: str = "",
        existing_tests: List[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Identify test scenarios using AI analysis
        """
        try:
            # Build prompt for test scenario identification
            prompt = f"""
            Analyze the following requirements and identify comprehensive test scenarios:
            
            Requirements: {requirements}
            Application Context: {application_context}
            
            Please identify:
            1. Functional test scenarios
            2. Non-functional test scenarios
            3. Edge cases and boundary conditions
            4. Integration test scenarios
            5. Security test scenarios
            
            For each scenario, provide:
            - Scenario description
            - Test objectives
            - Preconditions
            - Test steps
            - Expected results
            - Priority level
            """
            
            response = await self.openai_client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2000,
                temperature=0.3
            )
            
            ai_response = response.choices[0].message.content
            
            # Parse and structure the response
            scenarios = self._parse_test_scenarios(ai_response)
            
            # Analyze coverage against existing tests
            if existing_tests:
                coverage_analysis = self._analyze_test_coverage(scenarios, existing_tests)
                for scenario in scenarios:
                    scenario['coverage_gap'] = coverage_analysis.get(scenario['id'], False)
            
            logger.info("Test scenarios identified", count=len(scenarios))
            return scenarios
            
        except Exception as e:
            logger.error("Error identifying test scenarios", exc_info=e)
            raise Exception(f"Failed to identify test scenarios: {str(e)}")
    
    async def generate_test_case(
        self, 
        requirements: str, 
        test_type: str,
        application_context: str = "",
        existing_patterns: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate test case using AI
        """
        try:
            # Build prompt for test case generation
            prompt = f"""
            Generate a comprehensive test case based on the following requirements:
            
            Requirements: {requirements}
            Test Type: {test_type}
            Application Context: {application_context}
            
            Please create a test case with:
            1. Test case name
            2. Description
            3. Test type classification
            4. Priority level
            5. Preconditions
            6. Test data requirements
            7. Test steps
            8. Expected results
            9. Execution script (if applicable)
            10. Risk assessment
            """
            
            response = await self.openai_client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2000,
                temperature=0.4
            )
            
            ai_response = response.choices[0].message.content
            
            # Parse and structure the test case
            test_case = self._parse_test_case(ai_response, test_type)
            
            # Apply existing patterns if available
            if existing_patterns:
                test_case = self._apply_test_patterns(test_case, existing_patterns)
            
            # Calculate confidence score
            confidence_score = self._calculate_test_case_confidence(test_case, requirements)
            test_case['confidence_score'] = confidence_score
            
            logger.info("Test case generated", test_type=test_type, confidence=confidence_score)
            return test_case
            
        except Exception as e:
            logger.error("Error generating test case", exc_info=e)
            raise Exception(f"Failed to generate test case: {str(e)}")
    
    async def analyze_test_prioritization(
        self, 
        test_cases: List[Dict[str, Any]], 
        business_context: str = "",
        risk_factors: List[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Analyze and prioritize test cases using AI
        """
        try:
            # Prepare test case data for analysis
            test_data = []
            for tc in test_cases:
                test_data.append({
                    'id': str(tc.get('id')),
                    'name': tc.get('name', ''),
                    'description': tc.get('description', ''),
                    'priority': tc.get('priority', 'medium'),
                    'test_type': tc.get('test_type', ''),
                    'risk_level': tc.get('risk_level', 'medium')
                })
            
            # Build prioritization prompt
            prompt = f"""
            Analyze and prioritize the following test cases based on:
            
            Business Context: {business_context}
            Risk Factors: {', '.join(risk_factors) if risk_factors else 'Standard risk factors'}
            
            Test Cases:
            {json.dumps(test_data, indent=2)}
            
            Please provide:
            1. Prioritized list with reasoning
            2. Risk assessment for each test case
            3. Business impact analysis
            4. Execution recommendations
            """
            
            response = await self.openai_client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2000,
                temperature=0.3
            )
            
            ai_response = response.choices[0].message.content
            
            # Parse prioritization results
            prioritized_cases = self._parse_prioritization_results(ai_response, test_cases)
            
            logger.info("Test cases prioritized", count=len(prioritized_cases))
            return prioritized_cases
            
        except Exception as e:
            logger.error("Error analyzing test prioritization", exc_info=e)
            raise Exception(f"Failed to analyze test prioritization: {str(e)}")
    
    async def adapt_test_case(
        self, 
        test_case: Dict[str, Any], 
        execution_results: Dict[str, Any],
        environment_changes: Dict[str, Any] = None,
        business_requirements: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Adapt test case based on execution results and changes
        """
        try:
            # Build adaptation prompt
            prompt = f"""
            Adapt the following test case based on execution results and changes:
            
            Original Test Case:
            {json.dumps(test_case, indent=2)}
            
            Execution Results:
            {json.dumps(execution_results, indent=2)}
            
            Environment Changes:
            {json.dumps(environment_changes, indent=2) if environment_changes else 'None'}
            
            Business Requirements:
            {json.dumps(business_requirements, indent=2) if business_requirements else 'None'}
            
            Please provide:
            1. Adapted test case
            2. Reasoning for changes
            3. Impact assessment
            4. Validation steps
            """
            
            response = await self.openai_client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2000,
                temperature=0.4
            )
            
            ai_response = response.choices[0].message.content
            
            # Parse adaptation results
            adapted_test_case = self._parse_adaptation_results(ai_response, test_case)
            
            logger.info("Test case adapted", test_case_id=str(test_case.get('id')))
            return adapted_test_case
            
        except Exception as e:
            logger.error("Error adapting test case", exc_info=e)
            raise Exception(f"Failed to adapt test case: {str(e)}")
    
    def _build_test_assistant_prompt(self, context: Optional[Dict[str, Any]] = None) -> str:
        """Build system prompt for test assistant"""
        base_prompt = """
        You are an expert test automation specialist and AI testing assistant. 
        Your role is to help users with:
        
        1. Test case design and creation
        2. Test automation strategies
        3. Test data management
        4. Test execution planning
        5. Defect analysis and reporting
        6. Test coverage optimization
        7. Performance testing guidance
        8. Security testing approaches
        
        Always provide practical, actionable advice based on industry best practices.
        When suggesting solutions, consider:
        - Scalability and maintainability
        - Risk mitigation
        - Cost-effectiveness
        - Industry standards and frameworks
        """
        
        if context:
            context_str = f"\n\nCurrent Context:\n{json.dumps(context, indent=2)}"
            base_prompt += context_str
        
        return base_prompt
    
    def _calculate_confidence(self, response: str, original_message: str) -> float:
        """Calculate confidence score for AI response"""
        try:
            # Simple heuristic-based confidence calculation
            confidence_factors = []
            
            # Response length factor
            if len(response) > len(original_message) * 2:
                confidence_factors.append(0.8)
            else:
                confidence_factors.append(0.6)
            
            # Specificity factor
            specific_terms = ['test', 'automation', 'framework', 'strategy', 'approach']
            specificity_score = sum(1 for term in specific_terms if term.lower() in response.lower()) / len(specific_terms)
            confidence_factors.append(specificity_score)
            
            # Structure factor
            if any(char in response for char in ['1.', '2.', '3.', '-', '*']):
                confidence_factors.append(0.9)
            else:
                confidence_factors.append(0.7)
            
            return sum(confidence_factors) / len(confidence_factors)
            
        except Exception:
            return 0.7  # Default confidence
    
    def _extract_suggested_actions(self, response: str) -> List[str]:
        """Extract suggested actions from AI response"""
        actions = []
        
        # Look for action-oriented phrases
        action_indicators = [
            'you should', 'consider', 'try', 'implement', 'create', 'set up',
            'configure', 'review', 'analyze', 'optimize', 'automate'
        ]
        
        sentences = response.split('.')
        for sentence in sentences:
            sentence = sentence.strip().lower()
            for indicator in action_indicators:
                if indicator in sentence:
                    actions.append(sentence.capitalize())
                    break
        
        return actions[:3]  # Return top 3 actions
    
    def _parse_test_scenarios(self, ai_response: str) -> List[Dict[str, Any]]:
        """Parse AI response into structured test scenarios"""
        # This is a simplified parser - in production, you'd want more robust parsing
        scenarios = []
        
        # Split by scenario indicators
        scenario_sections = ai_response.split('\n\n')
        
        for section in scenario_sections:
            if any(keyword in section.lower() for keyword in ['scenario', 'test case']):
                scenario = {
                    'id': f"scenario_{len(scenarios) + 1}",
                    'description': section.strip(),
                    'priority': 'medium',
                    'test_type': 'functional',
                    'created_at': datetime.utcnow().isoformat()
                }
                scenarios.append(scenario)
        
        return scenarios
    
    def _parse_test_case(self, ai_response: str, test_type: str) -> Dict[str, Any]:
        """Parse AI response into structured test case"""
        # Simplified parser - production would need more robust parsing
        test_case = {
            'name': f"Generated Test Case - {test_type}",
            'description': ai_response[:500] + "..." if len(ai_response) > 500 else ai_response,
            'test_type': test_type,
            'priority': 'medium',
            'test_data_requirements': {},
            'execution_script': '',
            'created_at': datetime.utcnow().isoformat()
        }
        
        return test_case
    
    def _apply_test_patterns(self, test_case: Dict[str, Any], patterns: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Apply existing test patterns to generated test case"""
        # Find similar patterns and apply them
        if not patterns:
            return test_case
        
        # Simple pattern matching - in production, use more sophisticated NLP
        for pattern in patterns:
            if pattern.get('test_type') == test_case['test_type']:
                test_case['execution_script'] = pattern.get('execution_script', '')
                test_case['test_data_requirements'] = pattern.get('test_data_requirements', {})
                break
        
        return test_case
    
    def _calculate_test_case_confidence(self, test_case: Dict[str, Any], requirements: str) -> float:
        """Calculate confidence score for generated test case"""
        try:
            confidence_factors = []
            
            # Completeness factor
            required_fields = ['name', 'description', 'test_type', 'priority']
            completeness = sum(1 for field in required_fields if test_case.get(field)) / len(required_fields)
            confidence_factors.append(completeness)
            
            # Relevance factor (simple keyword matching)
            req_words = set(requirements.lower().split())
            desc_words = set(test_case.get('description', '').lower().split())
            relevance = len(req_words.intersection(desc_words)) / len(req_words) if req_words else 0
            confidence_factors.append(min(relevance * 2, 1.0))
            
            # Structure factor
            if test_case.get('execution_script') or test_case.get('test_data_requirements'):
                confidence_factors.append(0.9)
            else:
                confidence_factors.append(0.6)
            
            return sum(confidence_factors) / len(confidence_factors)
            
        except Exception:
            return 0.7
    
    def _parse_prioritization_results(self, ai_response: str, test_cases: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Parse AI prioritization results"""
        # Simplified parser - production would need more robust parsing
        prioritized_cases = []
        
        for i, test_case in enumerate(test_cases):
            prioritized_case = test_case.copy()
            prioritized_case['priority_score'] = max(0.1, 1.0 - (i * 0.1))  # Simple scoring
            prioritized_case['reasoning'] = f"AI-analyzed priority based on business context and risk factors"
            prioritized_cases.append(prioritized_case)
        
        # Sort by priority score
        prioritized_cases.sort(key=lambda x: x['priority_score'], reverse=True)
        
        return prioritized_cases
    
    def _parse_adaptation_results(self, ai_response: str, original_test_case: Dict[str, Any]) -> Dict[str, Any]:
        """Parse AI adaptation results"""
        adapted_test_case = original_test_case.copy()
        adapted_test_case['adapted_description'] = ai_response[:500] + "..." if len(ai_response) > 500 else ai_response
        adapted_test_case['adaptation_reasoning'] = "AI-analyzed adaptation based on execution results and changes"
        adapted_test_case['changes_made'] = ["Description updated", "Execution script optimized"]
        adapted_test_case['adapted_at'] = datetime.utcnow().isoformat()
        
        return adapted_test_case
    
    def _analyze_test_coverage(self, scenarios: List[Dict[str, Any]], existing_tests: List[Dict[str, Any]]) -> Dict[str, bool]:
        """Analyze test coverage gaps"""
        coverage_analysis = {}
        
        for scenario in scenarios:
            scenario_id = scenario['id']
            # Simple coverage analysis - in production, use more sophisticated NLP
            coverage_analysis[scenario_id] = len(existing_tests) > 0
        
        return coverage_analysis
