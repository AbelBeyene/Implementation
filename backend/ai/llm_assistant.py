"""
LLM integration for semantic understanding and mapping assistance.
Supports Paderborn University AI API (OpenAI-compatible), Anthropic, and local models.
"""
import json
import os
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import asyncio

logger = logging.getLogger(__name__)


@dataclass
class LLMConfig:
    """Configuration for LLM"""
    provider: str  # 'openai', 'anthropic', 'local'
    model: str
    api_key: Optional[str] = None
    endpoint: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 1000


class LLMAssistant:
    """LLM-powered semantic understanding and assistance"""
    
    def __init__(self, config: LLMConfig):
        self.config = config
        self.client = None
        self.is_available = False
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize LLM client based on provider"""
        if self.config.provider == 'openai':
            try:
                from openai import OpenAI
                
                # Use custom endpoint if provided (for university AI gateway)
                if self.config.endpoint:
                    self.client = OpenAI(
                        api_key=self.config.api_key,
                        base_url=self.config.endpoint
                    )
                    self.is_available = True
                    logger.info(f"✓ Connected to University AI Gateway: {self.config.endpoint}")
                    logger.info(f"  Model: {self.config.model}")
                    logger.info(f"  Provider: Paderborn University (OpenAI-compatible)")
                else:
                    self.client = OpenAI(api_key=self.config.api_key)
                    self.is_available = True
                    logger.info(f"✓ OpenAI client initialized successfully")
            except ImportError as e:
                logger.warning(f"⚠ OpenAI library not available ({e}). Using mock responses.")
            except Exception as e:
                logger.warning(f"⚠ Failed to initialize OpenAI client ({e}). Using mock responses.")
        
        elif self.config.provider == 'anthropic':
            try:
                from anthropic import Anthropic
                self.client = Anthropic(api_key=self.config.api_key)
                self.is_available = True
                logger.info(f"✓ Anthropic client initialized successfully")
            except ImportError as e:
                logger.warning(f"⚠ Anthropic library not installed. Run: pip install anthropic")
            except Exception as e:
                logger.warning(f"⚠ Failed to initialize Anthropic client ({e})")
    
    async def describe_geometry(
        self,
        geometric_features: Dict,
        context: str = ""
    ) -> Dict[str, Any]:
        """Generate semantic description of geometry"""
        prompt = self._create_geometry_description_prompt(
            geometric_features,
            context
        )
        
        response = await self._call_llm(prompt)
        
        return {
            'description': response,
            'features': geometric_features,
            'context': context
        }
    
    def _create_geometry_description_prompt(
        self,
        features: Dict,
        context: str
    ) -> str:
        """Create prompt for geometry description"""
        return f"""Analyze the following geometric features and provide a detailed description:

Geometric Features:
- Vertex Count: {features.get('vertex_count', 'N/A')}
- Face Count: {features.get('face_count', 'N/A')}
- Surface Area: {features.get('surface_area', 'N/A')}
- Volume: {features.get('volume', 'N/A')}
- Compactness: {features.get('compactness', 'N/A')}
- Symmetry Score: {features.get('symmetry_score', 'N/A')}
- Curvature Stats: {features.get('curvature_stats', 'N/A')}

Context: {context}

Please provide:
1. What type of geometric shape this likely represents
2. Key characteristics that define this shape
3. Potential STEP entity types that would best represent this geometry
4. Any special considerations for conversion

Respond in JSON format with keys: shape_type, characteristics, step_entities, considerations"""
    
    async def suggest_correspondence(
        self,
        stl_entity: Dict,
        step_schemas: List[Dict],
        historical_mappings: List[Dict] = None
    ) -> Dict[str, Any]:
        """Suggest best correspondence using LLM reasoning"""
        prompt = self._create_correspondence_prompt(
            stl_entity,
            step_schemas,
            historical_mappings
        )
        
        response = await self._call_llm(prompt)
        
        return self._parse_correspondence_response(response)
    
    def _create_correspondence_prompt(
        self,
        stl_entity: Dict,
        step_schemas: List[Dict],
        historical_mappings: List[Dict]
    ) -> str:
        """Create prompt for correspondence suggestion"""
        schemas_str = "\n".join([
            f"- {s.get('name', 'Unknown')}: {s.get('description', 'No description')}"
            for s in step_schemas[:10]
        ])
        
        history_str = ""
        if historical_mappings:
            history_str = "\n\nHistorical Successful Mappings:\n"
            for h in historical_mappings[:5]:
                history_str += f"- {h.get('stl_entity_type', '')} -> {h.get('step_entity_type', '')} (confidence: {h.get('confidence', 0)})\n"
        
        return f"""Given an STL entity with the following properties, suggest the best STEP entity correspondence:

STL Entity:
- Type: {stl_entity.get('type', 'Unknown')}
- Features: {json.dumps(stl_entity.get('features', {}), indent=2)}

Available STEP Entities:
{schemas_str}
{history_str}

Analyze and provide:
1. Top 3 recommended STEP entities with confidence scores (0-1)
2. Rationale for each recommendation
3. Required attribute mappings
4. Potential conversion challenges

Respond in JSON format with keys: recommendations (array), rationale, mappings, challenges"""
    
    async def explain_conversion(
        self,
        conversion_result: Dict,
        include_technical_details: bool = True
    ) -> str:
        """Generate human-readable explanation of conversion"""
        prompt = f"""Explain the following STL to STEP conversion result in clear terms:

Conversion Summary:
- Input: {conversion_result.get('input_type', 'Unknown')}
- Output: {conversion_result.get('output_type', 'Unknown')}
- Success: {conversion_result.get('success', False)}
- Confidence: {conversion_result.get('confidence', 0)}
- Mappings Applied: {len(conversion_result.get('mappings', []))}

Technical Details: {json.dumps(conversion_result, indent=2) if include_technical_details else 'Omitted'}

Provide a clear explanation suitable for both technical and non-technical users.
Focus on what was converted, how accurate it is, and any limitations."""
        
        return await self._call_llm(prompt)
    
    async def _call_llm(self, prompt: str) -> str:
        """Call LLM with prompt"""
        if not self.client:
            logger.debug(f"⚠ LLM client not available, using mock response")
            return self._mock_llm_response(prompt)
        
        try:
            if self.config.provider == 'openai':
                response = self.client.chat.completions.create(
                    model=self.config.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert in CAD, geometric modeling, STL and STEP file formats. Provide precise technical analysis."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=self.config.temperature,
                    max_tokens=self.config.max_tokens
                )
                logger.info(f"✓ AI call successful (model: {self.config.model})")
                return response.choices[0].message.content
            
            elif self.config.provider == 'anthropic':
                response = self.client.messages.create(
                    model=self.config.model,
                    max_tokens=self.config.max_tokens,
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
                logger.info(f"✓ Anthropic API call successful")
                return response.content[0].text
            
        except Exception as e:
            error_msg = f"{type(e).__name__}: {str(e)}"
            logger.warning(f"✗ AI API call failed: {error_msg}")
            logger.debug(f"⚠ Note: University AI Gateway has 10 RPM rate limit. Consider throttling requests.")
            return self._mock_llm_response(prompt)
    
    def _mock_llm_response(self, prompt: str) -> str:
        """Mock response when LLM not available"""
        if "describe" in prompt.lower() or "geometry" in prompt.lower():
            return json.dumps({
                "shape_type": "CYLINDRICAL",
                "characteristics": ["High symmetry", "Circular cross-section"],
                "step_entities": ["CYLINDRICAL_SURFACE", "ADVANCED_FACE"],
                "considerations": ["Ensure axis alignment", "Check radius accuracy"]
            })
        
        elif "correspondence" in prompt.lower():
            return json.dumps({
                "recommendations": [
                    {
                        "entity": "CYLINDRICAL_SURFACE",
                        "confidence": 0.85,
                        "rationale": "Strong geometric match"
                    }
                ],
                "mappings": [],
                "challenges": []
            })
        
        return json.dumps({"response": "LLM not configured. This is a mock response."})
    
    def _parse_correspondence_response(self, response: str) -> Dict:
        """Parse LLM correspondence response"""
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                'recommendations': [],
                'rationale': response,
                'mappings': [],
                'challenges': []
            }
