"""
Export system for mapping definitions in various formats.
"""
import json
from typing import Dict, List, Any
from datetime import datetime
import csv
from io import StringIO


class MappingExporter:
    """Export mappings in different formats"""
    
    def __init__(self, database):
        self.database = database
    
    def export_to_json(
        self,
        filter_params: Dict = None,
        include_metadata: bool = True
    ) -> str:
        """Export mappings to JSON"""
        mappings = self._get_filtered_mappings(filter_params)
        
        export_data = {
            'version': '1.0',
            'exported_at': datetime.utcnow().isoformat(),
            'total_mappings': len(mappings),
            'mappings': self._format_mappings(mappings, include_metadata)
        }
        
        return json.dumps(export_data, indent=2)
    
    def export_to_csv(self, filter_params: Dict = None) -> str:
        """Export mappings to CSV"""
        mappings = self._get_filtered_mappings(filter_params)
        
        output = StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            'STL Entity',
            'STEP Entity',
            'Confidence',
            'Success',
            'User Verified',
            'Created At'
        ])
        
        # Data
        for mapping in mappings:
            writer.writerow([
                mapping['stl_entity_type'],
                mapping['step_entity_type'],
                mapping['confidence'],
                mapping['success'],
                mapping['user_verified'],
                mapping.get('created_at', '')
            ])
        
        return output.getvalue()
    
    def export_mapping_rules(self) -> Dict[str, Any]:
        """Export as rule definitions"""
        popular_mappings = self.database.get_popular_mappings(limit=50)
        
        rules = []
        for mapping in popular_mappings:
            rule = {
                'name': f"{mapping['stl_entity']}_to_{mapping['step_entity']}",
                'source': mapping['stl_entity'],
                'target': mapping['step_entity'],
                'confidence_threshold': mapping['avg_confidence'],
                'success_rate': mapping['success_rate'],
                'priority': mapping['usage_count']
            }
            rules.append(rule)
        
        return {
            'rule_version': '1.0',
            'generated_at': datetime.utcnow().isoformat(),
            'rules': rules
        }
    
    def _get_filtered_mappings(self, filter_params: Dict) -> List[Dict]:
        """Get filtered mappings from database"""
        if not filter_params:
            filter_params = {}
        
        # Get all mappings from database
        stl_type = filter_params.get('stl_entity_type', '')
        if stl_type:
            return self.database.get_similar_mappings(stl_type, {}, limit=1000)
        else:
            # Get all successful mappings
            return json.loads(self.database.export_mappings())
    
    def _format_mappings(
        self,
        mappings: List[Dict],
        include_metadata: bool
    ) -> List[Dict]:
        """Format mappings for export"""
        formatted = []
        
        for mapping in mappings:
            item = {
                'stl_entity': mapping.get('stl_entity_type', ''),
                'step_entity': mapping.get('step_entity_type', ''),
                'confidence': mapping.get('confidence', 0),
                'success': mapping.get('success', False),
                'user_verified': mapping.get('user_verified', False)
            }
            
            if include_metadata:
                item['features'] = mapping.get('stl_features', {})
                item['schema'] = mapping.get('step_schema', {})
                item['metadata'] = mapping.get('metadata', {})
            
            formatted.append(item)
        
        return formatted
