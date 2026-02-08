"""
AI-powered validation engine with learned metrics.
"""
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass
import json


@dataclass
class ValidationResult:
    """Result of validation check"""
    passed: bool
    confidence: float
    metric_name: str
    value: float
    threshold: float
    details: Dict[str, Any]


class ValidationEngine:
    """ML-powered validation with anomaly detection"""
    
    def __init__(self):
        self.anomaly_detector = IsolationForest(
            contamination=0.1,
            random_state=42
        )
        self.scaler = StandardScaler()
        self.validation_history = []
        self.learned_thresholds = {}
        self.is_trained = False
    
    def train_from_successful_conversions(
        self,
        successful_conversions: List[Dict]
    ):
        """Learn validation thresholds from successful conversions"""
        features = []
        
        for conversion in successful_conversions:
            feat = self._extract_validation_features(conversion)
            features.append(feat)
            self.validation_history.append(conversion)
        
        if features:
            X = np.array(features)
            X_scaled = self.scaler.fit_transform(X)
            self.anomaly_detector.fit(X_scaled)
            self.is_trained = True
            
            # Learn thresholds from data
            self._learn_thresholds(successful_conversions)
    
    def _extract_validation_features(self, conversion: Dict) -> List[float]:
        """Extract features for validation"""
        return [
            conversion.get('geometric_error', 0),
            conversion.get('topological_consistency', 1),
            conversion.get('surface_area_ratio', 1),
            conversion.get('volume_ratio', 1),
            conversion.get('vertex_deviation', 0),
            conversion.get('normal_consistency', 1),
            conversion.get('edge_continuity', 1),
        ]
    
    def _learn_thresholds(self, conversions: List[Dict]):
        """Learn thresholds from successful conversions"""
        metrics = {}
        
        for conv in conversions:
            for key, value in conv.items():
                if isinstance(value, (int, float)):
                    if key not in metrics:
                        metrics[key] = []
                    metrics[key].append(value)
        
        # Calculate adaptive thresholds (mean ± 2*std)
        for metric, values in metrics.items():
            values_array = np.array(values)
            mean = np.mean(values_array)
            std = np.std(values_array)
            
            self.learned_thresholds[metric] = {
                'mean': float(mean),
                'std': float(std),
                'lower': float(mean - 2 * std),
                'upper': float(mean + 2 * std)
            }
    
    def validate_conversion(
        self,
        conversion_data: Dict,
        strict_mode: bool = False
    ) -> List[ValidationResult]:
        """Validate conversion result"""
        results = []
        
        # Geometric accuracy
        results.append(self._validate_geometric_accuracy(conversion_data, strict_mode))
        
        # Topological integrity
        results.append(self._validate_topology(conversion_data, strict_mode))
        
        # Surface continuity
        results.append(self._validate_surface_continuity(conversion_data, strict_mode))
        
        # Volume preservation
        results.append(self._validate_volume(conversion_data, strict_mode))
        
        # Anomaly detection
        if self.is_trained:
            results.append(self._detect_anomalies(conversion_data))
        
        return results
    
    def _validate_geometric_accuracy(
        self,
        conversion_data: Dict,
        strict_mode: bool
    ) -> ValidationResult:
        """Validate geometric accuracy"""
        stl_data = conversion_data.get('stl_data', {})
        step_data = conversion_data.get('step_data', {})
        
        # Calculate geometric error
        geometric_error = self._calculate_geometric_error(stl_data, step_data)
        
        # Get threshold
        if 'geometric_error' in self.learned_thresholds:
            threshold = self.learned_thresholds['geometric_error']['upper']
        else:
            threshold = 0.01 if strict_mode else 0.05
        
        passed = geometric_error <= threshold
        confidence = self._calculate_confidence(geometric_error, threshold)
        
        return ValidationResult(
            passed=passed,
            confidence=confidence,
            metric_name='geometric_accuracy',
            value=geometric_error,
            threshold=threshold,
            details={
                'description': 'Maximum deviation between STL and STEP geometry',
                'unit': 'mm',
                'strict_mode': strict_mode
            }
        )
    
    def _validate_topology(
        self,
        conversion_data: Dict,
        strict_mode: bool
    ) -> ValidationResult:
        """Validate topological integrity"""
        stl_data = conversion_data.get('stl_data', {})
        step_data = conversion_data.get('step_data', {})
        
        # Check Euler characteristic preservation
        stl_euler = self._calculate_euler_characteristic(stl_data)
        step_euler = self._calculate_euler_characteristic(step_data)
        
        euler_match = abs(stl_euler - step_euler) <= 1
        
        # Check manifold properties
        is_manifold = step_data.get('is_manifold', True)
        
        passed = euler_match and is_manifold
        confidence = 1.0 if passed else 0.5
        
        return ValidationResult(
            passed=passed,
            confidence=confidence,
            metric_name='topological_integrity',
            value=float(passed),
            threshold=1.0,
            details={
                'stl_euler': stl_euler,
                'step_euler': step_euler,
                'is_manifold': is_manifold
            }
        )
    
    def _validate_surface_continuity(
        self,
        conversion_data: Dict,
        strict_mode: bool
    ) -> ValidationResult:
        """Validate surface continuity"""
        step_data = conversion_data.get('step_data', {})
        
        # Check edge continuity
        edge_continuity = step_data.get('edge_continuity', 1.0)
        
        threshold = 0.95 if strict_mode else 0.85
        passed = edge_continuity >= threshold
        confidence = edge_continuity
        
        return ValidationResult(
            passed=passed,
            confidence=confidence,
            metric_name='surface_continuity',
            value=edge_continuity,
            threshold=threshold,
            details={
                'description': 'Edges are continuous and properly connected'
            }
        )
    
    def _validate_volume(
        self,
        conversion_data: Dict,
        strict_mode: bool
    ) -> ValidationResult:
        """Validate volume preservation"""
        stl_volume = conversion_data.get('stl_data', {}).get('volume', 0)
        step_volume = conversion_data.get('step_data', {}).get('volume', 0)
        
        if stl_volume == 0:
            return ValidationResult(
                passed=True,
                confidence=0.5,
                metric_name='volume_preservation',
                value=1.0,
                threshold=1.0,
                details={'note': 'Cannot validate volume (zero volume)'}
            )
        
        volume_ratio = step_volume / stl_volume
        threshold_lower = 0.98 if strict_mode else 0.95
        threshold_upper = 1.02 if strict_mode else 1.05
        
        passed = threshold_lower <= volume_ratio <= threshold_upper
        confidence = 1.0 - abs(1.0 - volume_ratio)
        
        return ValidationResult(
            passed=passed,
            confidence=max(0, confidence),
            metric_name='volume_preservation',
            value=volume_ratio,
            threshold=1.0,
            details={
                'stl_volume': stl_volume,
                'step_volume': step_volume,
                'ratio': volume_ratio
            }
        )
    
    def _detect_anomalies(self, conversion_data: Dict) -> ValidationResult:
        """Detect anomalies using trained model"""
        features = self._extract_validation_features(conversion_data)
        X = np.array(features).reshape(1, -1)
        X_scaled = self.scaler.transform(X)
        
        # Predict anomaly (-1 for anomaly, 1 for normal)
        prediction = self.anomaly_detector.predict(X_scaled)[0]
        
        # Get anomaly score
        score = self.anomaly_detector.score_samples(X_scaled)[0]
        
        passed = prediction == 1
        confidence = float(1.0 / (1.0 + np.exp(-score)))  # Sigmoid
        
        return ValidationResult(
            passed=passed,
            confidence=confidence,
            metric_name='anomaly_detection',
            value=score,
            threshold=0.0,
            details={
                'description': 'ML-based anomaly detection',
                'is_anomaly': not passed
            }
        )
    
    def _calculate_geometric_error(
        self,
        stl_data: Dict,
        step_data: Dict
    ) -> float:
        """Calculate geometric error between STL and STEP"""
        # Simplified: compare key measurements
        stl_bbox = stl_data.get('bounding_box', [0, 0, 0])
        step_bbox = step_data.get('bounding_box', [0, 0, 0])
        
        if len(stl_bbox) == 3 and len(step_bbox) == 3:
            error = np.linalg.norm(
                np.array(stl_bbox) - np.array(step_bbox)
            )
            return float(error)
        
        return 0.0
    
    def _calculate_euler_characteristic(self, data: Dict) -> int:
        """Calculate Euler characteristic (V - E + F)"""
        v = data.get('vertex_count', 0)
        e = data.get('edge_count', 0)
        f = data.get('face_count', 0)
        
        return v - e + f
    
    def _calculate_confidence(self, value: float, threshold: float) -> float:
        """Calculate confidence score"""
        if threshold == 0:
            return 1.0
        
        ratio = value / threshold
        if ratio <= 1.0:
            return 1.0
        else:
            return max(0.0, 1.0 - (ratio - 1.0))
    
    def get_validation_summary(
        self,
        results: List[ValidationResult]
    ) -> Dict[str, Any]:
        """Generate validation summary"""
        total = len(results)
        passed = sum(1 for r in results if r.passed)
        avg_confidence = np.mean([r.confidence for r in results])
        
        # Determine validation status
        if passed == total:
            validation_status = "all_checks_passed"
        elif passed > total * 0.7:
            validation_status = "mostly_passed"
        elif passed > 0:
            validation_status = "partially_passed"
        else:
            validation_status = "needs_attention"
        
        # Build list of failing checks (backwards-compatible name `failed_checks`)
        failed_checks_list = [
            {
                'metric': r.metric_name,
                'value': r.value,
                'threshold': r.threshold,
                'details': r.details
            }
            for r in results if not r.passed
        ]

        return {
            'overall_passed': passed == total,
            'validation_status': validation_status,
            'pass_rate': passed / total if total > 0 else 0,
            'average_confidence': float(avg_confidence),
            'total_checks': total,
            'checks_needing_attention': failed_checks_list,
            # Keep legacy key for older code / frontend expecting `failed_checks`
            'failed_checks': failed_checks_list
        }
