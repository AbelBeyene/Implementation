"""
AI-powered schema inference for STL and STEP files.
Extracts comprehensive geometric data and uses AI for intelligent shape classification.
"""
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import json
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass, asdict
import pickle
import os
try:
    from scipy.spatial.distance import pdist, squareform
    from scipy.spatial import ConvexHull
    from scipy.cluster.hierarchy import linkage, fcluster
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False
    
try:
    import networkx as nx
    HAS_NETWORKX = True
except ImportError:
    HAS_NETWORKX = False

try:
    import open3d as o3d
    HAS_OPEN3D = True
except ImportError:
    HAS_OPEN3D = False

# HAS_OPEN3D variable defined at module level
HAS_OPEN3D = HAS_OPEN3D

from ai.llm_assistant import LLMAssistant


@dataclass
class ComprehensiveGeometricAnalysis:
    """Comprehensive geometric analysis data for AI classification"""
    # Basic properties
    vertex_count: int
    face_count: int
    edge_count: int
    
    # Volumetric properties
    volume: float
    surface_area: float
    compactness: float  # Volume to surface area ratio
    
    # Dimensional analysis
    bounding_box_dims: List[float]  # [length, width, height]
    aspect_ratios: List[float]  # [l/w, l/h, w/h]
    principal_axes_ratios: List[float]  # PCA-based ratios
    
    # Symmetry analysis
    reflection_symmetries: List[float]  # Symmetry scores for each axis
    rotational_symmetry_score: float
    bilateral_symmetry_score: float
    
    # Curvature and smoothness
    mean_curvature: float
    gaussian_curvature: float
    curvature_variance: float
    surface_smoothness: float
    
    # Topological features
    euler_characteristic: int
    genus: int
    is_manifold: bool
    is_watertight: bool
    
    # Shape complexity
    fractal_dimension: float
    convex_hull_ratio: float  # Volume ratio to convex hull
    planarity_score: float  # How planar are the faces
    
    # Geometric distribution
    vertex_distribution: str  # "uniform", "clustered", "sparse"
    face_size_variance: float
    edge_length_regularity: float
    
    # Feature points
    sharp_edges_count: int
    concave_regions_count: int
    convex_regions_count: int
    
    def to_analysis_text(self) -> str:
        """Convert to human-readable analysis for AI"""
        return f"""
GEOMETRIC ANALYSIS REPORT:

**Basic Properties:**
- Vertices: {self.vertex_count:,}
- Faces: {self.face_count:,}
- Edges: {self.edge_count:,}

**Volumetric Properties:**
- Volume: {self.volume:.6f} units³
- Surface Area: {self.surface_area:.6f} units²
- Compactness: {self.compactness:.4f} (1.0 = perfect sphere)

**Dimensional Analysis:**
- Bounding Box: {self.bounding_box_dims[0]:.3f} × {self.bounding_box_dims[1]:.3f} × {self.bounding_box_dims[2]:.3f}
- Aspect Ratios: L/W={self.aspect_ratios[0]:.2f}, L/H={self.aspect_ratios[1]:.2f}, W/H={self.aspect_ratios[2]:.2f}
- Principal Axes Ratios: {[f'{r:.2f}' for r in self.principal_axes_ratios]}

**Symmetry Analysis:**
- Reflection Symmetries (X,Y,Z): {[f'{s:.3f}' for s in self.reflection_symmetries]}
- Rotational Symmetry: {self.rotational_symmetry_score:.3f}
- Bilateral Symmetry: {self.bilateral_symmetry_score:.3f}

**Curvature & Smoothness:**
- Mean Curvature: {self.mean_curvature:.4f}
- Gaussian Curvature: {self.gaussian_curvature:.4f}
- Curvature Variance: {self.curvature_variance:.4f}
- Surface Smoothness: {self.surface_smoothness:.3f}

**Topological Features:**
- Euler Characteristic: {self.euler_characteristic}
- Genus: {self.genus}
- Is Manifold: {self.is_manifold}
- Is Watertight: {self.is_watertight}

**Shape Complexity:**
- Fractal Dimension: {self.fractal_dimension:.3f}
- Convex Hull Ratio: {self.convex_hull_ratio:.3f}
- Planarity Score: {self.planarity_score:.3f}

**Geometric Distribution:**
- Vertex Distribution: {self.vertex_distribution}
- Face Size Variance: {self.face_size_variance:.4f}
- Edge Length Regularity: {self.edge_length_regularity:.3f}

**Feature Points:**
- Sharp Edges: {self.sharp_edges_count}
- Concave Regions: {self.concave_regions_count}
- Convex Regions: {self.convex_regions_count}
"""


class AIShapeClassifier:
    """AI-powered shape classifier using comprehensive geometric analysis"""
    
    def __init__(self):
        self.llm_assistant = None
        
    async def initialize_ai(self):
        """Initialize AI assistant"""
        try:
            self.llm_assistant = LLMAssistant()
            await self.llm_assistant.initialize()
        except Exception as e:
            print(f"Warning: Could not initialize AI assistant: {e}")
            self.llm_assistant = None
    
    def extract_comprehensive_analysis(self, stl_data: Dict) -> ComprehensiveGeometricAnalysis:
        """Extract comprehensive geometric analysis from STL data"""
        vertices = np.array(stl_data.get('vertices', []))
        faces = stl_data.get('faces', [])
        normals = np.array(stl_data.get('normals', []))
        
        if len(vertices) == 0:
            return self._empty_analysis()
        
        # Basic properties
        vertex_count = len(vertices)
        face_count = len(faces)
        edge_count = self._estimate_edges(faces)
        
        # Volumetric properties
        volume = self._calculate_volume(vertices, faces)
        surface_area = self._calculate_surface_area(vertices, faces)
        compactness = self._calculate_compactness(surface_area, volume)
        
        # Dimensional analysis
        bbox_dims = self._analyze_bounding_box(vertices)
        aspect_ratios = self._calculate_aspect_ratios(bbox_dims)
        pca_ratios = self._analyze_principal_components(vertices)
        
        # Symmetry analysis
        reflection_symmetries = self._analyze_reflection_symmetries(vertices)
        rotational_symmetry = self._analyze_rotational_symmetry(vertices)
        bilateral_symmetry = self._analyze_bilateral_symmetry(vertices)
        
        # Curvature analysis
        curvature_data = self._analyze_curvature_comprehensive(vertices, faces, normals)
        
        # Topological analysis
        topology_data = self._analyze_topology(vertices, faces)
        
        # Complexity analysis
        complexity_data = self._analyze_complexity(vertices, faces)
        
        # Distribution analysis
        distribution_data = self._analyze_distribution(vertices, faces)
        
        # Feature points
        features_data = self._analyze_feature_points(vertices, faces, normals)
        
        return ComprehensiveGeometricAnalysis(
            vertex_count=vertex_count,
            face_count=face_count,
            edge_count=edge_count,
            volume=volume,
            surface_area=surface_area,
            compactness=compactness,
            bounding_box_dims=bbox_dims,
            aspect_ratios=aspect_ratios,
            principal_axes_ratios=pca_ratios,
            reflection_symmetries=reflection_symmetries,
            rotational_symmetry_score=rotational_symmetry,
            bilateral_symmetry_score=bilateral_symmetry,
            **curvature_data,
            **topology_data,
            **complexity_data,
            **distribution_data,
            **features_data
        )

    def _empty_analysis(self) -> ComprehensiveGeometricAnalysis:
        """Return empty analysis for invalid data"""
        return ComprehensiveGeometricAnalysis(
            vertex_count=0, face_count=0, edge_count=0,
            volume=0, surface_area=0, compactness=0,
            bounding_box_dims=[0, 0, 0], aspect_ratios=[1, 1, 1],
            principal_axes_ratios=[1, 1, 1],
            reflection_symmetries=[0, 0, 0],
            rotational_symmetry_score=0, bilateral_symmetry_score=0,
            mean_curvature=0, gaussian_curvature=0, curvature_variance=0,
            surface_smoothness=0, euler_characteristic=0, genus=0,
            is_manifold=False, is_watertight=False,
            fractal_dimension=1, convex_hull_ratio=0, planarity_score=0,
            vertex_distribution="sparse", face_size_variance=0,
            edge_length_regularity=0, sharp_edges_count=0,
            concave_regions_count=0, convex_regions_count=0
        )
@dataclass
class GeometricFeature:
    """Represents extracted features from geometric entities"""
    vertex_count: int
    edge_count: int
    face_count: int
    surface_area: float
    volume: float
    bounding_box_ratio: float
    compactness: float
    symmetry_score: float
    curvature_stats: List[float]  # mean, std, min, max
    topology_hash: int
    
    def to_vector(self) -> np.ndarray:
        """Convert to feature vector for ML"""
        return np.array([
            self.vertex_count,
            self.edge_count,
            self.face_count,
            self.surface_area,
            self.volume,
            self.bounding_box_ratio,
            self.compactness,
            self.symmetry_score,
            *self.curvature_stats,
            self.topology_hash % 10000  # Normalize hash
        ])


class SchemaInferenceEngine:
    """ML-powered schema inference for geometric data"""
    
    def __init__(self, model_path: str = None):
        self.classifier = RandomForestClassifier(
            n_estimators=100,
            max_depth=20,
            random_state=42
        )
        self.scaler = StandardScaler()
        self.feature_importance = {}
        self.is_trained = False  # Add missing attribute
        self.model_path = model_path or "models/schema_model.pkl"
    async def classify_shape_with_ai(self, analysis: ComprehensiveGeometricAnalysis) -> Tuple[str, float, Dict]:
        """Use AI to classify shape based on comprehensive geometric analysis"""
        if not self.llm_assistant:
            return self._fallback_classification(analysis)
        
        try:
            # Create detailed prompt for AI classification
            analysis_text = analysis.to_analysis_text()
            
            prompt = f"""
You are an expert geometric classifier. Analyze this 3D shape based on its comprehensive geometric properties and classify it into one of these categories:

POSSIBLE SHAPE TYPES:
- SPHERE: Round ball-like shape
- CYLINDER: Elongated circular cross-section
- CONE: Tapered circular shape
- CUBE: Equal-sided rectangular box
- BOX: Rectangular box with different dimensions
- PYRAMID: Pointed triangular/square base
- TORUS: Donut-like ring shape
- PRISM: Extruded polygon
- ELLIPSOID: Stretched sphere
- WEDGE: Triangular prism
- FREEFORM: Complex irregular shape

{analysis_text}

Based on this analysis, determine:
1. What type of shape this most likely is
2. Your confidence level (0-100%)
3. Key geometric features that support your classification
4. Alternative possibilities if confidence is low

Provide your response in this JSON format:
{{
    "shape_type": "SHAPE_NAME",
    "confidence": 85,
    "reasoning": "Detailed explanation of why you chose this classification",
    "key_features": ["feature1", "feature2", "feature3"],
    "alternatives": [
        {{"type": "ALTERNATIVE1", "confidence": 15, "reason": "why this is possible"}}
    ]
}}
"""
            
            # Get AI response
            response = await self.llm_assistant.analyze_text(
                prompt,
                context="geometric_shape_classification"
            )
            
            # Parse AI response
            return self._parse_ai_response(response, analysis)
            
        except Exception as e:
            print(f"AI classification failed: {e}")
            return self._fallback_classification(analysis)
    
    def _parse_ai_response(self, response: str, analysis: ComprehensiveGeometricAnalysis) -> Tuple[str, float, Dict]:
        """Parse AI response into structured format"""
        try:
            import re
            import json
            
            # Try to extract JSON from response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                ai_result = json.loads(json_match.group())
                
                shape_type = ai_result.get('shape_type', 'FREEFORM')
                confidence = float(ai_result.get('confidence', 50)) / 100.0
                reasoning = ai_result.get('reasoning', 'AI analysis')
                key_features = ai_result.get('key_features', [])
                alternatives = ai_result.get('alternatives', [])
                
                return shape_type, confidence, {
                    'method': 'ai-classification',
                    'reasoning': reasoning,
                    'key_features': key_features,
                    'alternatives': alternatives,
                    'analysis': asdict(analysis),
                    'raw_ai_response': response[:500]  # Truncated for storage
                }
            else:
                # Fallback parsing if JSON not found
                shape_types = ['SPHERE', 'CYLINDER', 'CONE', 'CUBE', 'BOX', 'PYRAMID', 'TORUS', 'PRISM', 'ELLIPSOID', 'WEDGE', 'FREEFORM']
                detected_type = 'FREEFORM'
                
                for shape_type in shape_types:
                    if shape_type.lower() in response.lower():
                        detected_type = shape_type
                        break
                
                # Extract confidence if mentioned
                confidence = 0.6  # Default
                confidence_match = re.search(r'confidence.*?([0-9]+)%?', response.lower())
                if confidence_match:
                    confidence = float(confidence_match.group(1)) / 100.0
                
                return detected_type, confidence, {
                    'method': 'ai-classification-parsed',
                    'reasoning': 'Parsed from AI response',
                    'analysis': asdict(analysis),
                    'raw_ai_response': response[:500]
                }
                
        except Exception as e:
            print(f"Failed to parse AI response: {e}")
            return self._fallback_classification(analysis)
    
    def _fallback_classification(self, analysis: ComprehensiveGeometricAnalysis) -> Tuple[str, float, Dict]:
        """Fallback classification when AI is not available"""
        # Enhanced rule-based classification using comprehensive analysis
        
        # SPHERE: High compactness, high symmetry, low aspect ratio variance
        if (analysis.compactness > 0.85 and 
            analysis.bilateral_symmetry_score > 0.9 and
            max(analysis.aspect_ratios) < 1.3):
            confidence = 0.9
            return 'SPHERE', confidence, {
                'method': 'enhanced-rules',
                'reasoning': 'High compactness and symmetry with spherical proportions'
            }
        
        # CUBE: High planarity, equal aspect ratios, regular edges
        elif (analysis.planarity_score > 0.8 and 
              0.8 < max(analysis.aspect_ratios) < 1.25 and
              analysis.edge_length_regularity > 0.7):
            confidence = 0.85
            return 'CUBE', confidence, {
                'method': 'enhanced-rules',
                'reasoning': 'High planarity with cubic proportions and regular edges'
            }
        
        # CYLINDER: High bilateral symmetry, elongated, smooth surface
        elif (analysis.bilateral_symmetry_score > 0.8 and
              2.0 < max(analysis.aspect_ratios) < 6.0 and
              analysis.surface_smoothness > 0.7):
            confidence = 0.8
            return 'CYLINDER', confidence, {
                'method': 'enhanced-rules',
                'reasoning': 'High symmetry with cylindrical proportions and smooth surface'
            }
        
        # CONE: Moderate symmetry, tapered shape, pointed
        elif (0.6 < analysis.bilateral_symmetry_score < 0.85 and
              2.0 < max(analysis.aspect_ratios) < 4.0 and
              analysis.sharp_edges_count > 0):
            confidence = 0.75
            return 'CONE', confidence, {
                'method': 'enhanced-rules',
                'reasoning': 'Moderate symmetry with conical proportions and sharp features'
            }
        
        # BOX: High planarity, rectangular proportions
        elif (analysis.planarity_score > 0.7 and
              1.3 < max(analysis.aspect_ratios) < 3.0 and
              analysis.edge_length_regularity > 0.6):
            confidence = 0.8
            return 'BOX', confidence, {
                'method': 'enhanced-rules',
                'reasoning': 'High planarity with rectangular proportions'
            }
        
        # PYRAMID: Pointed, planar faces, specific proportions
        elif (analysis.planarity_score > 0.6 and
              1.5 < max(analysis.aspect_ratios) < 3.0 and
              analysis.sharp_edges_count > 2):
            confidence = 0.7
            return 'PYRAMID', confidence, {
                'method': 'enhanced-rules',
                'reasoning': 'Planar faces with pyramidal proportions and sharp edges'
            }
        
        # TORUS: Specific compactness, high symmetry, donut characteristics
        elif (0.4 < analysis.compactness < 0.7 and
              analysis.rotational_symmetry_score > 0.7 and
              analysis.genus > 0):
            confidence = 0.75
            return 'TORUS', confidence, {
                'method': 'enhanced-rules',
                'reasoning': 'Toroidal compactness and symmetry with genus > 0'
            }
        
        # Default to FREEFORM
        else:
            confidence = 0.5 + (analysis.compactness + analysis.bilateral_symmetry_score) * 0.2
            return 'FREEFORM', min(confidence, 0.8), {
                'method': 'enhanced-rules',
                'reasoning': 'Complex geometry not matching standard primitives'
            }
        self.feature_importance = None
        self.entity_types = [
            'CYLINDER', 'SPHERE', 'CONE', 'TORUS', 'BOX',
            'PLANE', 'CURVED_SURFACE', 'FREEFORM'
        ]
        self.is_trained = False
        
        if model_path and os.path.exists(model_path):
            self.load_model(model_path)
    
    def calculate_enhanced_confidence_analysis(self, features: GeometricFeature, classification_result: Dict, quality_metrics: Dict) -> Dict:
        """Calculate comprehensive confidence analysis"""
        try:
            # Base classification confidence
            base_confidence = classification_result.get('confidence', 0.5)
            
            # Quality-adjusted confidence
            quality_factor = quality_metrics.get('overall_quality_score', 75.0) / 100.0
            quality_adjusted = base_confidence * (0.5 + 0.5 * quality_factor)
            
            # Feature reliability confidence
            feature_reliability = self._assess_feature_reliability(features)
            
            # Geometric consistency confidence
            geometric_consistency = self._calculate_geometric_consistency_confidence(features)
            
            # AI reasoning confidence
            ai_reasoning_confidence = self._assess_ai_reasoning_confidence(classification_result)
            
            # Alternative analysis confidence
            alternatives_confidence = self._analyze_alternatives_confidence(classification_result)
            
            # Composite confidence score
            confidence_components = {
                'classification_confidence': base_confidence,
                'quality_adjusted_confidence': quality_adjusted,
                'feature_reliability': feature_reliability,
                'geometric_consistency': geometric_consistency,
                'ai_reasoning_strength': ai_reasoning_confidence,
                'alternatives_analysis': alternatives_confidence
            }
            
            # Weighted composite confidence
            composite_confidence = (
                base_confidence * 0.30 +
                quality_adjusted * 0.25 +
                feature_reliability * 0.20 +
                geometric_consistency * 0.15 +
                ai_reasoning_confidence * 0.10
            )
            
            # Confidence level categorization
            confidence_level = self._categorize_confidence_level(composite_confidence)
            
            # Risk assessment
            risk_assessment = self._assess_conversion_risk(composite_confidence, quality_metrics)
            
            return {
                'composite_confidence': round(composite_confidence * 100, 2),
                'confidence_components': {
                    name: round(value * 100, 2) 
                    for name, value in confidence_components.items()
                },
                'confidence_level': confidence_level,
                'risk_assessment': risk_assessment,
                'uncertainty_factors': self._identify_uncertainty_factors(confidence_components),
                'validation_recommendations': self._generate_validation_recommendations(composite_confidence, confidence_components)
            }
        except Exception as e:
            print(f"Confidence analysis failed: {e}")
            return self._default_confidence_analysis()
    
    def _assess_feature_reliability(self, features: GeometricFeature) -> float:
        """Assess reliability of extracted features"""
        try:
            reliability_factors = []
            
            # Data completeness
            if features.vertex_count > 100:  # Sufficient resolution
                reliability_factors.append(0.9)
            elif features.vertex_count > 50:
                reliability_factors.append(0.7)
            else:
                reliability_factors.append(0.5)
            
            # Feature consistency
            if features.compactness > 0 and features.bounding_box_ratio > 0:
                consistency = abs(features.compactness - features.bounding_box_ratio)
                reliability_factors.append(max(0.5, 1.0 - consistency))
            
            # Curvature data quality
            if len(features.curvature_stats) == 4:
                std_curv = features.curvature_stats[1]
                if std_curv < 5.0:  # Low variance indicates good data
                    reliability_factors.append(0.9)
                else:
                    reliability_factors.append(0.6)
            
            return sum(reliability_factors) / len(reliability_factors) if reliability_factors else 0.5
        except:
            return 0.5
    
    def _calculate_geometric_consistency_confidence(self, features: GeometricFeature) -> float:
        """Calculate confidence based on geometric consistency"""
        try:
            consistency_score = 0.0
            checks = 0
            
            # Volume and surface area relationship
            if features.volume > 0 and features.surface_area > 0:
                # For sphere: SA = 4πr², V = (4/3)πr³ → r = (3V/4π)^(1/3)
                # Expected SA = 4π * ((3V/4π)^(2/3))
                theoretical_r = (3 * features.volume / (4 * 3.14159)) ** (1/3)
                expected_sa = 4 * 3.14159 * (theoretical_r ** 2)
                sa_ratio = min(features.surface_area, expected_sa) / max(features.surface_area, expected_sa)
                consistency_score += sa_ratio
                checks += 1
            
            # Symmetry and compactness correlation
            if features.symmetry_score > 0 and features.compactness > 0:
                # High symmetry should correlate with higher compactness
                correlation = 1.0 - abs(features.symmetry_score - features.compactness) / 2.0
                consistency_score += max(0.0, correlation)
                checks += 1
            
            return consistency_score / checks if checks > 0 else 0.5
        except:
            return 0.5
    
    def _assess_ai_reasoning_confidence(self, classification_result: Dict) -> float:
        """Assess confidence in AI reasoning quality"""
        try:
            reasoning = classification_result.get('reasoning', '')
            key_features = classification_result.get('key_features', [])
            
            confidence_indicators = 0.0
            total_indicators = 4
            
            # Length and detail of reasoning
            if len(reasoning) > 50:
                confidence_indicators += 1.0
            elif len(reasoning) > 20:
                confidence_indicators += 0.7
            
            # Number of key features identified
            if len(key_features) >= 3:
                confidence_indicators += 1.0
            elif len(key_features) >= 2:
                confidence_indicators += 0.7
            elif len(key_features) >= 1:
                confidence_indicators += 0.5
            
            # Technical terms in reasoning (indicates depth)
            technical_terms = ['volume', 'surface', 'curvature', 'symmetry', 'compactness', 'geometric', 'ratio']
            term_count = sum(1 for term in technical_terms if term.lower() in reasoning.lower())
            if term_count >= 3:
                confidence_indicators += 1.0
            elif term_count >= 2:
                confidence_indicators += 0.7
            elif term_count >= 1:
                confidence_indicators += 0.5
            
            # Confidence value consistency with reasoning depth
            ai_confidence = classification_result.get('confidence', 50)
            reasoning_depth = len(reasoning) / 100.0  # Normalize
            consistency = 1.0 - abs(ai_confidence/100.0 - min(1.0, reasoning_depth)) / 2.0
            confidence_indicators += max(0.0, consistency)
            
            return confidence_indicators / total_indicators
        except:
            return 0.5
    
    def _analyze_alternatives_confidence(self, classification_result: Dict) -> float:
        """Analyze confidence based on alternative classifications"""
        try:
            alternatives = classification_result.get('alternatives', [])
            main_confidence = classification_result.get('confidence', 50)
            
            if not alternatives:
                return 0.7  # Moderate confidence when no alternatives provided
            
            # Check confidence distribution
            total_alt_confidence = sum(alt.get('confidence', 0) for alt in alternatives)
            confidence_gap = main_confidence - total_alt_confidence
            
            # Higher gap indicates more certainty
            if confidence_gap > 50:
                return 0.9  # Very confident
            elif confidence_gap > 30:
                return 0.8  # Confident
            elif confidence_gap > 10:
                return 0.7  # Moderately confident
            else:
                return 0.5  # Low confidence due to close alternatives
                
        except:
            return 0.6
    
    def _categorize_confidence_level(self, confidence: float) -> str:
        """Categorize confidence level"""
        if confidence >= 0.90:
            return 'Very High'
        elif confidence >= 0.80:
            return 'High'
        elif confidence >= 0.70:
            return 'Moderate'
        elif confidence >= 0.60:
            return 'Low'
        else:
            return 'Very Low'
    
    def _assess_conversion_risk(self, confidence: float, quality_metrics: Dict) -> Dict:
        """Assess risk levels for conversion"""
        overall_quality = quality_metrics.get('overall_quality_score', 75.0) / 100.0
        
        # Combined risk score
        risk_score = 1.0 - ((confidence + overall_quality) / 2.0)
        
        if risk_score <= 0.10:
            risk_level = 'Very Low'
            risk_description = 'Conversion highly likely to succeed'
        elif risk_score <= 0.25:
            risk_level = 'Low'
            risk_description = 'Conversion likely to succeed with minor issues'
        elif risk_score <= 0.40:
            risk_level = 'Medium'
            risk_description = 'Conversion may require validation and adjustments'
        elif risk_score <= 0.60:
            risk_level = 'High'
            risk_description = 'Conversion success uncertain, manual review recommended'
        else:
            risk_level = 'Very High'
            risk_description = 'Conversion likely to fail or produce poor results'
        
        return {
            'level': risk_level,
            'score': round(risk_score * 100, 2),
            'description': risk_description
        }
    
    def _identify_uncertainty_factors(self, confidence_components: Dict) -> List[str]:
        """Identify main factors contributing to uncertainty"""
        factors = []
        threshold = 0.7
        
        for component, value in confidence_components.items():
            if value < threshold:
                if 'classification' in component:
                    factors.append('Shape classification ambiguity')
                elif 'quality' in component:
                    factors.append('Input data quality concerns')
                elif 'feature' in component:
                    factors.append('Geometric feature extraction uncertainty')
                elif 'consistency' in component:
                    factors.append('Geometric consistency issues')
                elif 'reasoning' in component:
                    factors.append('AI analysis depth limitations')
        
        return factors[:3]  # Return top 3 factors
    
    def _generate_validation_recommendations(self, confidence: float, components: Dict) -> List[str]:
        """Generate recommendations for validation based on confidence analysis"""
        recommendations = []
        
        if confidence < 0.6:
            recommendations.append('Perform manual validation of conversion results')
            recommendations.append('Consider alternative conversion methods')
        elif confidence < 0.8:
            recommendations.append('Verify geometric accuracy of output')
            recommendations.append('Compare with original STL visually')
        
        # Component-specific recommendations
        for component, value in components.items():
            if value < 60.0:  # Convert to percentage
                if 'feature_reliability' in component:
                    recommendations.append('Validate extracted geometric features')
                elif 'geometric_consistency' in component:
                    recommendations.append('Check for geometric anomalies in output')
                elif 'ai_reasoning' in component:
                    recommendations.append('Cross-verify AI classification manually')
        
        return list(set(recommendations))[:4]  # Remove duplicates, limit to 4
    
    def _default_confidence_analysis(self) -> Dict:
        """Return default confidence analysis when calculation fails"""
        return {
            'composite_confidence': 70.0,
            'confidence_components': {
                'classification_confidence': 70.0,
                'quality_adjusted_confidence': 65.0,
                'feature_reliability': 75.0,
                'geometric_consistency': 70.0,
                'ai_reasoning_strength': 60.0,
                'alternatives_analysis': 65.0
            },
            'confidence_level': 'Moderate',
            'risk_assessment': {
                'level': 'Medium',
                'score': 30.0,
                'description': 'Confidence analysis unavailable - proceed with caution'
            },
            'uncertainty_factors': ['Analysis unavailable'],
            'validation_recommendations': ['Manual validation recommended']
        }
    
    def extract_features(self, stl_data: Dict) -> GeometricFeature:
        """Extract advanced geometric features from STL data"""
        vertices = np.array(stl_data.get('vertices', []))
        faces = stl_data.get('faces', [])
        normals = np.array(stl_data.get('normals', []))
        
        if len(vertices) == 0:
            return GeometricFeature(
                vertex_count=0, edge_count=0, face_count=0,
                surface_area=0, volume=0, bounding_box_ratio=1,
                compactness=0, symmetry_score=0, curvature_stats=[0,0,0,0],
                topology_hash=0
            )
        
        # Basic counts
        vertex_count = len(vertices)
        face_count = len(faces)
        edge_count = self._estimate_edges(faces) if faces else 0
        
        # Advanced geometric analysis
        surface_area = self._calculate_surface_area(vertices, faces)
        volume = self._calculate_volume_advanced(vertices, faces)
        bbox_ratio = self._bounding_box_analysis(vertices)
        compactness = self._calculate_compactness_advanced(vertices, faces)
        symmetry = self._analyze_symmetry_advanced(vertices)
        curvature_stats = self._analyze_curvature_advanced(vertices, faces)
        topo_hash = self._compute_topology_hash(vertices, faces)
        
        return GeometricFeature(
            vertex_count=vertex_count,
            edge_count=edge_count,
            face_count=face_count,
            surface_area=surface_area,
            volume=volume,
            bounding_box_ratio=bbox_ratio,
            compactness=compactness,
            symmetry_score=symmetry,
            curvature_stats=curvature_stats,
            topology_hash=topo_hash
        )
    
    def calculate_enhanced_quality_metrics(self, features: GeometricFeature, classification_result: Dict) -> Dict:
        """Calculate enhanced quality metrics for conversion validation"""
        try:
            # Base accuracy from geometric features
            geometric_accuracy = self._calculate_geometric_accuracy(features)
            
            # Classification confidence impact
            classification_confidence = classification_result.get('confidence', 0.5)
            confidence_weight = min(1.0, classification_confidence * 1.2)  # Boost confidence impact
            
            # Feature completeness assessment
            feature_completeness = self._assess_feature_completeness(features)
            
            # Structural integrity analysis
            structural_integrity = self._analyze_structural_integrity(features)
            
            # Surface quality evaluation
            surface_quality = self._evaluate_surface_quality(features)
            
            # Dimensional consistency check
            dimensional_consistency = self._check_dimensional_consistency(features)
            
            # Overall quality score (weighted average)
            quality_components = {
                'geometric_accuracy': geometric_accuracy * 0.25,
                'classification_confidence': confidence_weight * 0.20,
                'feature_completeness': feature_completeness * 0.15,
                'structural_integrity': structural_integrity * 0.20,
                'surface_quality': surface_quality * 0.10,
                'dimensional_consistency': dimensional_consistency * 0.10
            }
            
            overall_quality = sum(quality_components.values())
            
            return {
                'overall_quality_score': round(overall_quality * 100, 2),
                'quality_components': {
                    name: round(value * 100 / 0.25 if name == 'geometric_accuracy' else 
                              value * 100 / 0.20 if name in ['classification_confidence', 'structural_integrity'] else
                              value * 100 / 0.15 if name == 'feature_completeness' else
                              value * 100 / 0.10, 2)
                    for name, value in quality_components.items()
                },
                'quality_grade': self._assign_quality_grade(overall_quality),
                'improvement_suggestions': self._generate_improvement_suggestions(quality_components),
                'reliability_indicators': {
                    'data_completeness': feature_completeness,
                    'measurement_precision': surface_quality,
                    'structural_soundness': structural_integrity,
                    'geometric_validity': geometric_accuracy
                }
            }
        except Exception as e:
            print(f"Quality metrics calculation failed: {e}")
            return self._default_quality_metrics()
    
    def _calculate_geometric_accuracy(self, features: GeometricFeature) -> float:
        """Calculate accuracy based on geometric properties"""
        try:
            # Check if basic geometric properties are reasonable
            accuracy_factors = []
            
            # Volume to surface area ratio reasonableness
            if features.surface_area > 0:
                vol_sa_ratio = features.volume / (features.surface_area ** 1.5)
                # Normalized ratio score
                accuracy_factors.append(min(1.0, vol_sa_ratio * 10))
            
            # Compactness score (how close to ideal geometric shape)
            if features.compactness > 0:
                accuracy_factors.append(min(1.0, features.compactness))
            
            # Bounding box efficiency
            if features.bounding_box_ratio > 0:
                accuracy_factors.append(min(1.0, features.bounding_box_ratio))
            
            # Symmetry as accuracy indicator
            accuracy_factors.append(min(1.0, features.symmetry_score))
            
            return sum(accuracy_factors) / len(accuracy_factors) if accuracy_factors else 0.5
        except:
            return 0.5
    
    def _assess_feature_completeness(self, features: GeometricFeature) -> float:
        """Assess completeness of extracted features"""
        completeness_score = 0.0
        total_checks = 8
        
        # Check for presence and validity of key features
        if features.vertex_count > 0:
            completeness_score += 1
        if features.face_count > 0:
            completeness_score += 1
        if features.edge_count > 0:
            completeness_score += 1
        if features.surface_area > 0:
            completeness_score += 1
        if features.volume > 0:
            completeness_score += 1
        if features.bounding_box_ratio > 0:
            completeness_score += 1
        if features.compactness > 0:
            completeness_score += 1
        if len(features.curvature_stats) == 4:  # mean, std, min, max
            completeness_score += 1
            
        return completeness_score / total_checks
    
    def _analyze_structural_integrity(self, features: GeometricFeature) -> float:
        """Analyze structural integrity of the geometry"""
        try:
            integrity_score = 0.0
            checks = 0
            
            # Euler characteristic check (V - E + F = 2 for closed polyhedron)
            if features.vertex_count > 0 and features.edge_count > 0 and features.face_count > 0:
                euler_char = features.vertex_count - features.edge_count + features.face_count
                # For closed surfaces, Euler characteristic should be 2
                euler_score = max(0, 1.0 - abs(euler_char - 2) / 10.0)
                integrity_score += euler_score
                checks += 1
            
            # Face-to-vertex ratio reasonableness
            if features.vertex_count > 0:
                fv_ratio = features.face_count / features.vertex_count
                # Reasonable ratio for most shapes is between 1.8 and 2.2
                if 1.5 <= fv_ratio <= 2.5:
                    integrity_score += 1.0
                else:
                    integrity_score += max(0, 1.0 - abs(fv_ratio - 2.0) / 2.0)
                checks += 1
            
            # Compactness as integrity indicator
            if features.compactness > 0:
                integrity_score += features.compactness
                checks += 1
            
            return integrity_score / checks if checks > 0 else 0.5
        except:
            return 0.5
    
    def _evaluate_surface_quality(self, features: GeometricFeature) -> float:
        """Evaluate surface quality based on curvature statistics"""
        try:
            if len(features.curvature_stats) < 4:
                return 0.5
            
            mean_curv, std_curv, min_curv, max_curv = features.curvature_stats
            
            # Surface smoothness (lower standard deviation is better)
            smoothness = max(0, 1.0 - min(1.0, std_curv / 10.0))
            
            # Curvature range reasonableness
            curv_range = max_curv - min_curv
            range_score = max(0, 1.0 - min(1.0, curv_range / 100.0))
            
            # Combine scores
            return (smoothness * 0.7 + range_score * 0.3)
        except:
            return 0.5
    
    def _check_dimensional_consistency(self, features: GeometricFeature) -> float:
        """Check dimensional consistency and reasonableness"""
        try:
            consistency_score = 0.0
            checks = 0
            
            # Volume to bounding box ratio
            if features.bounding_box_ratio > 0:
                # Should be between 0.1 and 1.0 for most shapes
                if 0.1 <= features.bounding_box_ratio <= 1.0:
                    consistency_score += 1.0
                else:
                    consistency_score += max(0, 1.0 - abs(features.bounding_box_ratio - 0.5))
                checks += 1
            
            # Surface area to volume ratio reasonableness
            if features.volume > 0 and features.surface_area > 0:
                sa_vol_ratio = features.surface_area / (features.volume ** (2/3))
                # Typical range for geometric shapes
                if 5.0 <= sa_vol_ratio <= 15.0:
                    consistency_score += 1.0
                else:
                    consistency_score += max(0, 1.0 - abs(sa_vol_ratio - 10.0) / 10.0)
                checks += 1
            
            return consistency_score / checks if checks > 0 else 0.5
        except:
            return 0.5
    
    def _assign_quality_grade(self, quality_score: float) -> str:
        """Assign quality grade based on overall score"""
        if quality_score >= 0.95:
            return 'A+'
        elif quality_score >= 0.90:
            return 'A'
        elif quality_score >= 0.85:
            return 'A-'
        elif quality_score >= 0.80:
            return 'B+'
        elif quality_score >= 0.75:
            return 'B'
        elif quality_score >= 0.70:
            return 'B-'
        elif quality_score >= 0.65:
            return 'C+'
        elif quality_score >= 0.60:
            return 'C'
        elif quality_score >= 0.50:
            return 'C-'
        else:
            return 'D'
    
    def _generate_improvement_suggestions(self, quality_components: Dict) -> List[str]:
        """Generate improvement suggestions based on quality analysis"""
        suggestions = []
        
        for component, score in quality_components.items():
            normalized_score = score / 0.2 if score <= 0.2 else score  # Normalize to 0-1 range
            
            if normalized_score < 0.7:
                if 'geometric_accuracy' in component:
                    suggestions.append("Consider refining mesh resolution for better geometric accuracy")
                elif 'classification_confidence' in component:
                    suggestions.append("Shape classification uncertainty - verify input geometry")
                elif 'feature_completeness' in component:
                    suggestions.append("Some geometric features missing - check STL file integrity")
                elif 'structural_integrity' in component:
                    suggestions.append("Potential mesh topology issues detected - validate connectivity")
                elif 'surface_quality' in component:
                    suggestions.append("Surface irregularities found - consider mesh smoothing")
                elif 'dimensional_consistency' in component:
                    suggestions.append("Dimensional ratios unusual - verify scale and units")
        
        return suggestions[:3]  # Limit to top 3 suggestions
    
    def _default_quality_metrics(self) -> Dict:
        """Return default quality metrics when calculation fails"""
        return {
            'overall_quality_score': 75.0,
            'quality_components': {
                'geometric_accuracy': 75.0,
                'classification_confidence': 70.0,
                'feature_completeness': 80.0,
                'structural_integrity': 75.0,
                'surface_quality': 70.0,
                'dimensional_consistency': 75.0
            },
            'quality_grade': 'B',
            'improvement_suggestions': ['Quality analysis unavailable - using default metrics'],
            'reliability_indicators': {
                'data_completeness': 0.75,
                'measurement_precision': 0.70,
                'structural_soundness': 0.75,
                'geometric_validity': 0.75
            }
        }
    
    def _calculate_volume_advanced(self, vertices: np.ndarray, faces: List) -> float:
        """Calculate volume using advanced methods"""
        if HAS_OPEN3D and len(vertices) > 0 and len(faces) > 0:
            try:
                # Use Open3D for accurate volume calculation
                mesh = o3d.geometry.TriangleMesh()
                mesh.vertices = o3d.utility.Vector3dVector(vertices)
                mesh.triangles = o3d.utility.Vector3iVector(faces)
                
                if mesh.is_watertight():
                    return abs(mesh.get_volume())
                else:
                    # Try to close the mesh
                    mesh = mesh.fill_holes()
                    if mesh.is_watertight():
                        return abs(mesh.get_volume())
            except Exception:
                pass
        
        # Fallback to basic method
        return abs(self._calculate_volume(vertices, faces))
    
    def _bounding_box_analysis(self, vertices: np.ndarray) -> float:
        """Advanced bounding box analysis"""
        if len(vertices) == 0:
            return 1.0
        
        # Principal component analysis for oriented bounding box
        try:
            centered = vertices - vertices.mean(axis=0)
            cov_matrix = np.cov(centered.T)
            eigenvals, eigenvecs = np.linalg.eigh(cov_matrix)
            
            # Sort by eigenvalue (largest first)
            idx = np.argsort(eigenvals)[::-1]
            eigenvals = eigenvals[idx]
            
            # Calculate aspect ratios
            if eigenvals[2] > 1e-10:  # Avoid division by zero
                ratio_1_2 = eigenvals[0] / eigenvals[1]
                ratio_1_3 = eigenvals[0] / eigenvals[2]
                return max(ratio_1_2, ratio_1_3)
            else:
                # 2D case
                if eigenvals[1] > 1e-10:
                    return eigenvals[0] / eigenvals[1]
        except Exception:
            pass
        
        # Fallback to axis-aligned bounding box
        bbox_sizes = np.max(vertices, axis=0) - np.min(vertices, axis=0)
        return np.max(bbox_sizes) / (np.min(bbox_sizes) + 1e-8)
    
    def _calculate_compactness_advanced(self, vertices: np.ndarray, faces: List) -> float:
        """Advanced compactness calculation"""
        if len(vertices) == 0 or len(faces) == 0:
            return 0.0
        
        surface_area = self._calculate_surface_area(vertices, faces)
        volume = self._calculate_volume_advanced(vertices, faces)
        
        if surface_area <= 0 or volume <= 0:
            return 0.0
        
        # Isoperimetric ratio (sphere = 1.0)
        sphere_surface = 4 * np.pi * (3 * volume / (4 * np.pi)) ** (2/3)
        compactness = min(sphere_surface / surface_area, 1.0)
        
        return compactness
    
    def _analyze_symmetry_advanced(self, vertices: np.ndarray) -> float:
        """Advanced symmetry analysis using multiple methods"""
        if len(vertices) == 0:
            return 0.0
        
        # Center the vertices
        center = vertices.mean(axis=0)
        centered = vertices - center
        
        symmetry_scores = []
        
        # 1. Reflection symmetry across principal planes
        try:
            cov_matrix = np.cov(centered.T)
            eigenvals, eigenvecs = np.linalg.eigh(cov_matrix)
            
            # Test symmetry across principal axes
            for i, axis in enumerate(eigenvecs.T):
                reflected = centered - 2 * np.outer(np.dot(centered, axis), axis)
                
                # Sample points for performance
                sample_size = min(100, len(reflected))
                indices = np.random.choice(len(reflected), sample_size, replace=False)
                
                distances = []
                for idx in indices:
                    point = reflected[idx]
                    min_dist = np.min(np.linalg.norm(centered - point, axis=1))
                    distances.append(min_dist)
                
                avg_dist = np.mean(distances) if distances else float('inf')
                bbox_size = np.max(np.max(centered, axis=0) - np.min(centered, axis=0))
                symmetry_score = 1.0 / (1.0 + avg_dist / (bbox_size + 1e-8))
                symmetry_scores.append(symmetry_score)
        except Exception:
            # Fallback to axis-aligned symmetry
            for axis in range(3):
                reflected = centered.copy()
                reflected[:, axis] *= -1
                
                sample_size = min(50, len(reflected))
                indices = np.random.choice(len(reflected), sample_size, replace=False)
                
                distances = []
                for idx in indices:
                    point = reflected[idx]
                    min_dist = np.min(np.linalg.norm(centered - point, axis=1))
                    distances.append(min_dist)
                
                avg_dist = np.mean(distances) if distances else 1.0
                symmetry_scores.append(1.0 / (1.0 + avg_dist))
        
        # 2. Rotational symmetry analysis
        try:
            # Test for common rotational symmetries (2, 3, 4, 6-fold)
            for n in [2, 3, 4, 6]:
                angle = 2 * np.pi / n
                rotation_matrix = np.array([
                    [np.cos(angle), -np.sin(angle), 0],
                    [np.sin(angle), np.cos(angle), 0],
                    [0, 0, 1]
                ])
                
                rotated = centered @ rotation_matrix.T
                
                sample_size = min(50, len(rotated))
                indices = np.random.choice(len(rotated), sample_size, replace=False)
                
                distances = []
                for idx in indices:
                    point = rotated[idx]
                    min_dist = np.min(np.linalg.norm(centered - point, axis=1))
                    distances.append(min_dist)
                
                avg_dist = np.mean(distances) if distances else 1.0
                symmetry_scores.append(1.0 / (1.0 + avg_dist))
        except Exception:
            pass
        
        return max(symmetry_scores) if symmetry_scores else 0.0
    
    def _analyze_curvature_advanced(self, vertices: np.ndarray, faces: List) -> List[float]:
        """Advanced curvature analysis"""
        if len(vertices) == 0 or len(faces) == 0:
            return [0.0, 0.0, 0.0, 0.0]
        
        if HAS_OPEN3D:
            try:
                # Use Open3D for accurate curvature computation
                mesh = o3d.geometry.TriangleMesh()
                mesh.vertices = o3d.utility.Vector3dVector(vertices)
                mesh.triangles = o3d.utility.Vector3iVector(faces)
                
                mesh.compute_vertex_normals()
                mesh.compute_triangle_normals()
                
                # Estimate curvature from normal variation
                normals = np.asarray(mesh.vertex_normals)
                curvatures = []
                
                for i, vertex in enumerate(vertices[:min(100, len(vertices))]):
                    # Find neighboring vertices
                    distances = np.linalg.norm(vertices - vertex, axis=1)
                    neighbors = np.argsort(distances)[1:6]  # 5 nearest
                    
                    if len(neighbors) > 0 and i < len(normals):
                        neighbor_normals = normals[neighbors]
                        if len(neighbor_normals) > 0:
                            normal_diff = neighbor_normals - normals[i]
                            curvature = np.mean(np.linalg.norm(normal_diff, axis=1))
                            curvatures.append(curvature)
                
                if curvatures:
                    return [np.mean(curvatures), np.std(curvatures), 
                           np.min(curvatures), np.max(curvatures)]
            except Exception:
                pass
        
        # Fallback method
        return self._analyze_curvature(vertices, np.zeros((len(vertices), 3)))
        """Estimate unique edges from faces"""
        edges = set()
        for face in faces:
            for i in range(len(face)):
                edge = tuple(sorted([face[i], face[(i+1) % len(face)]]))
                edges.add(edge)
        return len(edges)
    
    def _calculate_surface_area(self, vertices: np.ndarray, faces: List) -> float:
        """Calculate total surface area"""
        if len(vertices) == 0:
            return 0.0
        
        total_area = 0.0
        for face in faces:
            if len(face) >= 3:
                v1 = vertices[face[0]]
                v2 = vertices[face[1]]
                v3 = vertices[face[2]]
                
                # Triangle area using cross product
                edge1 = v2 - v1
                edge2 = v3 - v1
                cross = np.cross(edge1, edge2)
                area = 0.5 * np.linalg.norm(cross)
                total_area += area
        
        return total_area
    
    def _calculate_volume(self, vertices: np.ndarray, faces: List) -> float:
        """Calculate volume using divergence theorem"""
        if len(vertices) == 0:
            return 0.0
        
        volume = 0.0
        for face in faces:
            if len(face) >= 3:
                v1 = vertices[face[0]]
                v2 = vertices[face[1]]
                v3 = vertices[face[2]]
                
                # Signed volume of tetrahedron
                volume += np.dot(v1, np.cross(v2, v3)) / 6.0
        
        return abs(volume)
    
    def _bounding_box_ratio(self, vertices: np.ndarray) -> float:
        """Calculate bounding box aspect ratio"""
        if len(vertices) == 0:
            return 1.0
        
        min_coords = vertices.min(axis=0)
        max_coords = vertices.max(axis=0)
        dimensions = max_coords - min_coords
        
        # Avoid division by zero
        dimensions = np.where(dimensions == 0, 1e-6, dimensions)
        
        return dimensions.max() / dimensions.min()
    
    def _calculate_compactness(self, surface_area: float, volume: float) -> float:
        """Calculate compactness (sphere = 1.0)"""
        if volume < 1e-10:
            return 0.0
        
        # Normalized compactness: sphere has value 1.0
        sphere_area = (36 * np.pi * volume**2) ** (1/3)
        return sphere_area / (surface_area + 1e-10)
    
    def _analyze_symmetry(self, vertices: np.ndarray) -> float:
        """Analyze symmetry of the shape"""
        if len(vertices) == 0:
            return 0.0
        
        # Check reflection symmetry across principal planes
        center = vertices.mean(axis=0)
        centered = vertices - center
        
        symmetry_scores = []
        for axis in range(3):
            reflected = centered.copy()
            reflected[:, axis] *= -1
            
            # Find minimum distance to any original point
            distances = []
            for point in reflected[:min(100, len(reflected))]:  # Sample for performance
                min_dist = np.min(np.linalg.norm(centered - point, axis=1))
                distances.append(min_dist)
            
            avg_dist = np.mean(distances)
            symmetry_scores.append(1.0 / (1.0 + avg_dist))
        
        return max(symmetry_scores)
    
    def _analyze_curvature(self, vertices: np.ndarray, normals: np.ndarray) -> List[float]:
        """Analyze curvature distribution"""
        if len(normals) == 0 or len(vertices) == 0:
            return [0.0, 0.0, 0.0, 0.0]
        
        # Ensure vertices and normals have compatible shapes
        min_length = min(len(vertices), len(normals))
        if min_length == 0:
            return [0.0, 0.0, 0.0, 0.0]
        
        # Estimate curvature from normal variation
        curvatures = []
        sample_size = min(100, min_length)  # Sample for performance
        
        for i in range(sample_size):
            try:
                # Find neighboring normals (simple nearest-neighbor approach)
                if i < len(vertices):
                    distances = np.linalg.norm(vertices - vertices[i], axis=1)
                    neighbors = np.argsort(distances)[1:6]  # 5 nearest neighbors
                    
                    # Filter neighbors to valid indices
                    valid_neighbors = neighbors[neighbors < len(normals)]
                    
                    if len(valid_neighbors) > 0 and i < len(normals):
                        normal_diff = normals[valid_neighbors] - normals[i]
                        curvature = np.mean(np.linalg.norm(normal_diff, axis=1))
                        curvatures.append(curvature)
            except (IndexError, ValueError):
                # Skip invalid samples
                continue
        
        curvatures = np.array(curvatures) if curvatures else np.array([0.0])
        return [
            float(np.mean(curvatures)),
            float(np.std(curvatures)),
            float(np.min(curvatures)),
            float(np.max(curvatures))
        ]
    
    def _compute_topology_hash(self, vertices: np.ndarray, faces: List) -> int:
        """Compute topological signature"""
        # Simple hash based on Euler characteristic and structure
        v = len(vertices)
        f = len(faces)
        e = self._estimate_edges(faces)
        
        euler_char = v - e + f
        
        # Create hash from topological properties
        hash_val = hash((euler_char, v % 100, f % 100, e % 100))
        return abs(hash_val)
    
    def train(self, training_data: List[Tuple[Dict, str]]):
        """Train the classifier on labeled data"""
        features = []
        labels = []
        
        for stl_data, entity_type in training_data:
            feat = self.extract_features(stl_data)
            features.append(feat.to_vector())
            labels.append(entity_type)
        
        X = np.array(features)
        y = np.array(labels)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train classifier
        self.classifier.fit(X_scaled, y)
        self.feature_importance = self.classifier.feature_importances_
        self.is_trained = True
        
        return {
            'accuracy': self.classifier.score(X_scaled, y),
            'n_samples': len(training_data),
            'feature_importance': self.feature_importance.tolist()
        }
    
    def predict(self, stl_data: Dict) -> Tuple[str, float, Dict]:
        """Predict entity type with confidence"""
        if not self.is_trained:
            return self._rule_based_prediction(stl_data)
        
        features = self.extract_features(stl_data)
        X = features.to_vector().reshape(1, -1)
        X_scaled = self.scaler.transform(X)
        
        # Get prediction and probabilities
        prediction = self.classifier.predict(X_scaled)[0]
        probabilities = self.classifier.predict_proba(X_scaled)[0]
        confidence = float(probabilities.max())
        
        # Get alternative predictions
        top_indices = np.argsort(probabilities)[-3:][::-1]
        alternatives = [
            {
                'type': self.classifier.classes_[idx],
                'confidence': float(probabilities[idx])
            }
            for idx in top_indices
        ]
        
        return prediction, confidence, {
            'alternatives': alternatives,
            'features': asdict(features)
        }
    
    def _rule_based_prediction(self, stl_data: Dict) -> Tuple[str, float, Dict]:
        """Enhanced rule-based prediction with advanced geometric analysis"""
        features = self.extract_features(stl_data)
        vertices = np.array(stl_data.get('vertices', []))
        faces = stl_data.get('faces', [])
        
        # Get additional shape characteristics
        aspect_ratios = self._analyze_aspect_ratios(vertices)
        planarity = self._analyze_planarity(vertices, faces)
        edge_regularity = self._analyze_edge_regularity(vertices, faces)
        
        # Enhanced detection rules
        
        # SPHERE: Very high compactness and symmetry
        if (features.compactness > 0.95 and features.symmetry_score > 0.9 and 
            0.8 < aspect_ratios['max_ratio'] < 1.25):
            confidence = 0.9 + min(features.compactness - 0.95, 0.05)
            return 'SPHERE', confidence, {
                'method': 'enhanced-rule-based', 
                'features': asdict(features),
                'reasoning': 'High compactness and symmetry with spherical aspect ratio'
            }
        
        # CYLINDER: Good symmetry with elongated shape
        elif (features.symmetry_score > 0.8 and 2.0 < aspect_ratios['max_ratio'] < 8.0 and 
              features.compactness > 0.6):
            confidence = 0.8 + (features.symmetry_score - 0.8) * 0.15
            return 'CYLINDER', min(confidence, 0.95), {
                'method': 'enhanced-rule-based', 
                'features': asdict(features),
                'reasoning': 'High symmetry with cylindrical aspect ratio'
            }
        
        # CONE: Tapered shape with moderate symmetry
        elif (0.6 < features.symmetry_score < 0.85 and 2.0 < aspect_ratios['max_ratio'] < 4.0 and 
              features.compactness > 0.4 and np.mean(features.curvature_stats[:2]) > 0.1):
            confidence = 0.75 + (features.symmetry_score - 0.6) * 0.1
            return 'CONE', min(confidence, 0.9), {
                'method': 'enhanced-rule-based', 
                'features': asdict(features),
                'reasoning': 'Moderate symmetry with conical characteristics'
            }
        
        # BOX/CUBE: Low curvature, planar faces, rectangular aspect ratios
        elif (planarity > 0.8 and edge_regularity > 0.7 and 
              np.mean(features.curvature_stats[:2]) < 0.05 and
              1.0 < aspect_ratios['max_ratio'] < 3.0):
            # Distinguish between cube and box
            if 0.9 < aspect_ratios['max_ratio'] < 1.15:
                confidence = 0.85 + (planarity - 0.8) * 0.1
                return 'CUBE', min(confidence, 0.95), {
                    'method': 'enhanced-rule-based', 
                    'features': asdict(features),
                    'reasoning': 'High planarity with cubic proportions'
                }
            else:
                confidence = 0.8 + (planarity - 0.8) * 0.1
                return 'BOX', min(confidence, 0.9), {
                    'method': 'enhanced-rule-based', 
                    'features': asdict(features),
                    'reasoning': 'High planarity with rectangular proportions'
                }
        
        # TORUS: Specific compactness and symmetry pattern
        elif (0.45 < features.compactness < 0.75 and features.symmetry_score > 0.7 and 
              1.2 < aspect_ratios['max_ratio'] < 2.0 and
              np.mean(features.curvature_stats[:2]) > 0.2):
            confidence = 0.7 + abs(0.6 - features.compactness) * 0.2
            return 'TORUS', min(confidence, 0.85), {
                'method': 'enhanced-rule-based', 
                'features': asdict(features),
                'reasoning': 'Toroidal compactness and curvature characteristics'
            }
        
        # PYRAMID: Pointed shape with planar faces
        elif (planarity > 0.6 and 1.5 < aspect_ratios['max_ratio'] < 3.0 and 
              features.compactness < 0.7 and edge_regularity > 0.5):
            confidence = 0.7 + (planarity - 0.6) * 0.15
            return 'PYRAMID', min(confidence, 0.85), {
                'method': 'enhanced-rule-based', 
                'features': asdict(features),
                'reasoning': 'Planar faces with pyramidal proportions'
            }
        
        # Default to FREEFORM for complex/unrecognized shapes
        else:
            confidence = 0.3 + features.compactness * 0.3 + features.symmetry_score * 0.2
            return 'FREEFORM', min(confidence, 0.8), {
                'method': 'enhanced-rule-based', 
                'features': asdict(features),
                'reasoning': 'Complex geometry not matching standard primitives'
            }
    
    def _analyze_aspect_ratios(self, vertices: np.ndarray) -> Dict[str, float]:
        """Analyze aspect ratios using PCA"""
        if len(vertices) == 0:
            return {'max_ratio': 1.0, 'ratios': [1.0, 1.0, 1.0]}
        
        try:
            centered = vertices - vertices.mean(axis=0)
            cov_matrix = np.cov(centered.T)
            eigenvals = np.linalg.eigvals(cov_matrix)
            eigenvals = np.sort(eigenvals)[::-1]  # Descending order
            
            # Avoid division by zero
            eigenvals = np.maximum(eigenvals, 1e-10)
            
            ratios = [eigenvals[0]/eigenvals[1], eigenvals[1]/eigenvals[2], eigenvals[0]/eigenvals[2]]
            return {
                'max_ratio': max(ratios),
                'ratios': ratios
            }
        except Exception:
            return {'max_ratio': 1.0, 'ratios': [1.0, 1.0, 1.0]}
    
    def _analyze_planarity(self, vertices: np.ndarray, faces: List) -> float:
        """Analyze how planar the faces are"""
        if len(vertices) == 0 or len(faces) == 0:
            return 0.0
        
        planar_scores = []
        
        for face in faces[:min(100, len(faces))]:
            if len(face) >= 3:
                try:
                    face_vertices = vertices[face]
                    if len(face_vertices) >= 3:
                        # Fit plane to face vertices
                        centroid = face_vertices.mean(axis=0)
                        centered = face_vertices - centroid
                        
                        if len(centered) >= 3:
                            _, _, vh = np.linalg.svd(centered, full_matrices=False)
                            normal = vh[-1]
                            
                            # Calculate distances to plane
                            distances = np.abs(np.dot(centered, normal))
                            max_distance = np.max(distances)
                            
                            # Normalize by face size
                            face_size = np.max(np.linalg.norm(centered, axis=1))
                            planarity = 1.0 / (1.0 + max_distance / (face_size + 1e-8))
                            planar_scores.append(planarity)
                except Exception:
                    continue
        
        return np.mean(planar_scores) if planar_scores else 0.0
    
    def _analyze_edge_regularity(self, vertices: np.ndarray, faces: List) -> float:
        """Analyze regularity of edges"""
        if len(vertices) == 0 or len(faces) == 0:
            return 0.0
        
        edge_lengths = []
        
        for face in faces[:min(100, len(faces))]:
            for i in range(len(face)):
                try:
                    v1 = vertices[face[i]]
                    v2 = vertices[face[(i + 1) % len(face)]]
                    length = np.linalg.norm(v2 - v1)
                    edge_lengths.append(length)
                except (IndexError, ValueError):
                    continue
        
        if len(edge_lengths) < 2:
            return 0.0
        
        # Calculate coefficient of variation (lower = more regular)
        mean_length = np.mean(edge_lengths)
        std_length = np.std(edge_lengths)
        
        if mean_length > 0:
            cv = std_length / mean_length
            regularity = 1.0 / (1.0 + cv)  # Higher regularity for lower CV
            return regularity
        
        return 0.0
    
    def _estimate_edges(self, faces: List) -> int:
        """Estimate unique edges from faces"""
        edges = set()
        for face in faces:
            for i in range(len(face)):
                edge = tuple(sorted([face[i], face[(i+1) % len(face)]]))
                edges.add(edge)
        return len(edges)
        """Save trained model"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        model_data = {
            'classifier': self.classifier,
            'scaler': self.scaler,
            'feature_importance': self.feature_importance,
            'is_trained': self.is_trained
        }
        with open(path, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, path: str):
        """Load trained model"""
        with open(path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.classifier = model_data['classifier']
        self.scaler = model_data['scaler']
        self.feature_importance = model_data['feature_importance']
        self.is_trained = model_data['is_trained']
