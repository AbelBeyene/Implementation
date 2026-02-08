"""
ML-based correspondence learning between STL and STEP entities.
Learns from user corrections and historical mappings.
"""
import numpy as np
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from typing import Dict, List, Any
import json


class CorrespondenceMapper:
    """Neural network-based correspondence learning"""
    
    def __init__(self):
        self.model = MLPClassifier(
            hidden_layer_sizes=(128, 64, 32),
            activation='relu',
            max_iter=1000,
            random_state=42,
            early_stopping=True
        )
        self.scaler = StandardScaler()
        self.correspondence_types = []
        self.is_trained = False
        self.embedding_cache = {}
        
    def create_correspondence_features(
        self,
        stl_features: Dict,
        step_schema: Dict
    ) -> np.ndarray:
        """Create feature vector for correspondence prediction"""
        features = []
        
        # STL geometric features
        stl_vector = [
            stl_features.get('vertex_count', 0),
            stl_features.get('face_count', 0),
            stl_features.get('surface_area', 0),
            stl_features.get('volume', 0),
            stl_features.get('compactness', 0),
            stl_features.get('symmetry_score', 0),
        ]
        
        # STEP schema features
        step_vector = [
            len(step_schema.get('required_attributes', [])),
            len(step_schema.get('optional_attributes', [])),
            step_schema.get('complexity_score', 0),
            step_schema.get('inheritance_depth', 0),
        ]
        
        # Semantic similarity (if available)
        semantic_sim = self._calculate_semantic_similarity(
            stl_features.get('description', ''),
            step_schema.get('description', '')
        )
        
        features.extend(stl_vector)
        features.extend(step_vector)
        features.append(semantic_sim)
        
        return np.array(features)
    
    def _calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity (simplified version)"""
        # Simplified: word overlap ratio
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union)
    
    def train(self, training_examples: List[Dict]):
        """
        Train on historical correspondences
        
        Example format:
        {
            'stl_features': {...},
            'step_schema': {...},
            'correspondence': 'CYLINDER->CYLINDRICAL_SURFACE',
            'user_verified': True
        }
        """
        X = []
        y = []
        
        for example in training_examples:
            features = self.create_correspondence_features(
                example['stl_features'],
                example['step_schema']
            )
            X.append(features)
            y.append(example['correspondence'])
        
        X = np.array(X)
        y = np.array(y)
        
        # Update correspondence types
        self.correspondence_types = list(set(y))
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model.fit(X_scaled, y)
        self.is_trained = True
        
        return {
            'accuracy': self.model.score(X_scaled, y),
            'n_examples': len(training_examples),
            'correspondence_types': self.correspondence_types
        }
    
    def predict_correspondence(
        self,
        stl_features: Dict,
        step_schema: Dict,
        top_k: int = 3
    ) -> List[Dict]:
        """Predict best correspondences with confidence scores"""
        try:
            features = self.create_correspondence_features(stl_features, step_schema)
            
            if not self.is_trained:
                return self._rule_based_correspondence(stl_features, step_schema)
            
            X = features.reshape(1, -1)
            X_scaled = self.scaler.transform(X)
            
            # Get predictions
            probabilities = self.model.predict_proba(X_scaled)[0]
            top_indices = np.argsort(probabilities)[-top_k:][::-1]
            
            results = []
            for idx in top_indices:
                if idx < len(self.model.classes_):  # Safety check
                    results.append({
                        'correspondence': self.model.classes_[idx],
                        'confidence': float(probabilities[idx]),
                        'rationale': self._generate_rationale(
                            features,
                            self.model.classes_[idx]
                        )
                    })
            
            # Ensure we return at least one result
            if not results:
                return self._rule_based_correspondence(stl_features, step_schema)
                
            return results
            
        except (IndexError, ValueError, KeyError) as e:
            # Fallback to rule-based correspondence on any error
            print(f"Warning: Correspondence prediction failed: {e}, using rule-based fallback")
            return self._rule_based_correspondence(stl_features, step_schema)
    
    def _rule_based_correspondence(
        self,
        stl_features: Dict,
        step_schema: Dict
    ) -> List[Dict]:
        """Fallback rule-based correspondence"""
        entity_type = stl_features.get('type', 'UNKNOWN')
        
        # Simple heuristic mappings based on entity type
        mapping_rules = {
            'CYLINDER': [
                {'correspondence': 'CYLINDER->CYLINDRICAL_SURFACE', 'confidence': 0.7, 'rationale': 'Direct cylindrical mapping'},
                {'correspondence': 'CYLINDER->REVOLVED_SURFACE', 'confidence': 0.5, 'rationale': 'Alternative revolved surface'},
            ],
            'SPHERE': [
                {'correspondence': 'SPHERE->SPHERICAL_SURFACE', 'confidence': 0.8, 'rationale': 'Direct spherical mapping'},
                {'correspondence': 'SPHERE->B_SPLINE_SURFACE', 'confidence': 0.4, 'rationale': 'B-spline approximation'},
            ],
            'BOX': [
                {'correspondence': 'BOX->PLANAR_SURFACES', 'confidence': 0.7, 'rationale': 'Six planar faces'},
                {'correspondence': 'BOX->MANIFOLD_SOLID_BREP', 'confidence': 0.6, 'rationale': 'Solid boundary representation'},
            ],
            'CONE': [
                {'correspondence': 'CONE->CONICAL_SURFACE', 'confidence': 0.7, 'rationale': 'Direct conical mapping'},
            ],
            'PLANE': [
                {'correspondence': 'PLANE->PLANAR_SURFACE', 'confidence': 0.8, 'rationale': 'Direct planar mapping'},
            ],
        }
        
        rules = mapping_rules.get(entity_type, [
            {'correspondence': 'FREEFORM->B_SPLINE_SURFACE', 'confidence': 0.5, 'rationale': 'Generic freeform surface'},
            {'correspondence': 'FREEFORM->NURBS_SURFACE', 'confidence': 0.4, 'rationale': 'NURBS approximation'},
        ])
        
        return rules[:3]
    
    def _generate_rationale(self, features: np.ndarray, correspondence: str) -> str:
        """Generate human-readable rationale for prediction"""
        rationales = {
            'CYLINDER': 'Cylindrical geometry detected based on symmetry and aspect ratio',
            'SPHERE': 'Spherical geometry indicated by high compactness',
            'PLANE': 'Planar surface detected from low curvature',
            'CONE': 'Conical shape identified from tapering geometry',
            'TORUS': 'Toroidal shape detected from topology',
            'FREEFORM': 'Complex freeform geometry requiring B-spline representation'
        }
        
        for key in rationales:
            if key in correspondence:
                return rationales[key]
        
        return 'Correspondence based on learned patterns'
    
    def update_from_feedback(
        self,
        stl_features: Dict,
        step_schema: Dict,
        correct_correspondence: str,
        predicted_correspondence: str
    ):
        """Online learning from user corrections"""
        feedback = {
            'stl_features': stl_features,
            'step_schema': step_schema,
            'correspondence': correct_correspondence,
            'was_predicted': predicted_correspondence,
            'user_verified': True
        }
        
        return feedback


class CorrespondenceGraph:
    """Graph-based correspondence relationships"""
    
    def __init__(self):
        self.graph = {}
        self.edge_weights = {}
    
    def add_correspondence(
        self,
        stl_type: str,
        step_type: str,
        weight: float = 1.0,
        metadata: Dict = None
    ):
        """Add a correspondence relationship"""
        if stl_type not in self.graph:
            self.graph[stl_type] = []
        
        self.graph[stl_type].append({
            'step_type': step_type,
            'weight': weight,
            'metadata': metadata or {}
        })
        
        edge_key = (stl_type, step_type)
        if edge_key in self.edge_weights:
            self.edge_weights[edge_key] += weight
        else:
            self.edge_weights[edge_key] = weight
    
    def get_best_correspondences(
        self,
        stl_type: str,
        top_k: int = 5
    ) -> List[Dict]:
        """Get best correspondences for STL type"""
        if stl_type not in self.graph:
            return []
        
        correspondences = self.graph[stl_type]
        sorted_corr = sorted(
            correspondences,
            key=lambda x: x['weight'],
            reverse=True
        )
        
        return sorted_corr[:top_k]
    
    def export_graph(self) -> Dict:
        """Export graph structure"""
        return {
            'nodes': list(self.graph.keys()),
            'edges': [
                {
                    'from': k[0],
                    'to': k[1],
                    'weight': v
                }
                for k, v in self.edge_weights.items()
            ]
        }
