"""
Mapping database with learning capability.
Stores and learns from historical mappings.
"""
import sqlite3
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
import numpy as np
import os


class MappingDatabase:
    """Database for storing and learning from mappings"""
    
    def __init__(self, db_path: str = "mappings.db"):
        self.db_path = db_path
        self.conn = None
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize database schema"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        cursor = self.conn.cursor()
        
        # Mappings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mappings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stl_entity_type TEXT NOT NULL,
                step_entity_type TEXT NOT NULL,
                stl_features TEXT NOT NULL,
                step_schema TEXT NOT NULL,
                confidence REAL NOT NULL,
                success BOOLEAN NOT NULL,
                user_verified BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metadata TEXT
            )
        ''')
        
        # Feedback table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mapping_id INTEGER NOT NULL,
                correct_step_type TEXT NOT NULL,
                user_id TEXT,
                feedback_type TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (mapping_id) REFERENCES mappings(id)
            )
        ''')
        
        # Conversion history
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                input_file TEXT NOT NULL,
                output_file TEXT NOT NULL,
                mappings_used TEXT NOT NULL,
                validation_results TEXT,
                success BOOLEAN NOT NULL,
                duration_seconds REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Performance metrics
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                metric_name TEXT NOT NULL,
                metric_value REAL NOT NULL,
                context TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.conn.commit()
    
    def add_mapping(
        self,
        stl_entity_type: str,
        step_entity_type: str,
        stl_features: Dict,
        step_schema: Dict,
        confidence: float,
        success: bool,
        user_verified: bool = False,
        metadata: Dict = None
    ) -> int:
        """Add a new mapping to database"""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            INSERT INTO mappings (
                stl_entity_type, step_entity_type, stl_features,
                step_schema, confidence, success, user_verified, metadata
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            stl_entity_type,
            step_entity_type,
            json.dumps(stl_features),
            json.dumps(step_schema),
            confidence,
            success,
            user_verified,
            json.dumps(metadata or {})
        ))
        
        self.conn.commit()
        return cursor.lastrowid
    
    def add_feedback(
        self,
        mapping_id: int,
        correct_step_type: str,
        user_id: Optional[str] = None,
        feedback_type: str = 'correction'
    ):
        """Add user feedback for a mapping"""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            INSERT INTO feedback (
                mapping_id, correct_step_type, user_id, feedback_type
            ) VALUES (?, ?, ?, ?)
        ''', (mapping_id, correct_step_type, user_id, feedback_type))
        
        self.conn.commit()
    
    def get_similar_mappings(
        self,
        stl_entity_type: str,
        features: Dict,
        limit: int = 10
    ) -> List[Dict]:
        """Get similar successful mappings"""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            SELECT * FROM mappings
            WHERE stl_entity_type = ?
            AND success = TRUE
            ORDER BY confidence DESC, created_at DESC
            LIMIT ?
        ''', (stl_entity_type, limit))
        
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        
        results = []
        for row in rows:
            mapping = dict(zip(columns, row))
            mapping['stl_features'] = json.loads(mapping['stl_features'])
            mapping['step_schema'] = json.loads(mapping['step_schema'])
            mapping['metadata'] = json.loads(mapping.get('metadata', '{}'))
            results.append(mapping)
        
        return results
    
    def get_training_data(
        self,
        verified_only: bool = True,
        min_confidence: float = 0.7
    ) -> List[Dict]:
        """Get training data for ML models"""
        cursor = self.conn.cursor()
        
        query = '''
            SELECT * FROM mappings
            WHERE confidence >= ?
            AND success = TRUE
        '''
        params = [min_confidence]
        
        if verified_only:
            query += ' AND user_verified = TRUE'
        
        cursor.execute(query, params)
        
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        
        training_data = []
        for row in rows:
            mapping = dict(zip(columns, row))
            training_data.append({
                'stl_features': json.loads(mapping['stl_features']),
                'step_schema': json.loads(mapping['step_schema']),
                'correspondence': f"{mapping['stl_entity_type']}->{mapping['step_entity_type']}",
                'user_verified': mapping['user_verified']
            })
        
        return training_data
    
    def add_conversion(
        self,
        input_file: str,
        output_file: str,
        mappings_used: List[Dict],
        validation_results: Dict,
        success: bool,
        duration_seconds: float
    ) -> int:
        """Record a conversion"""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            INSERT INTO conversions (
                input_file, output_file, mappings_used,
                validation_results, success, duration_seconds
            ) VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            input_file,
            output_file,
            json.dumps(mappings_used),
            json.dumps(validation_results),
            success,
            duration_seconds
        ))
        
        self.conn.commit()
        return cursor.lastrowid
    
    def add_metric(
        self,
        metric_name: str,
        metric_value: float,
        context: Dict = None
    ):
        """Add a performance metric"""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            INSERT INTO metrics (metric_name, metric_value, context)
            VALUES (?, ?, ?)
        ''', (metric_name, metric_value, json.dumps(context or {})))
        
        self.conn.commit()
    
    def get_success_rate(
        self,
        stl_entity_type: Optional[str] = None,
        days: int = 30
    ) -> Dict[str, float]:
        """Calculate success rate"""
        cursor = self.conn.cursor()
        
        query = '''
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN success = TRUE THEN 1 ELSE 0 END) as successful
            FROM mappings
            WHERE created_at >= datetime('now', '-' || ? || ' days')
        '''
        params = [days]
        
        if stl_entity_type:
            query += ' AND stl_entity_type = ?'
            params.append(stl_entity_type)
        
        cursor.execute(query, params)
        row = cursor.fetchone()
        
        total, successful = row
        
        return {
            'total': total,
            'successful': successful,
            'success_rate': successful / total if total > 0 else 0.0
        }
    
    def get_popular_mappings(self, limit: int = 10) -> List[Dict]:
        """Get most frequently used mappings"""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            SELECT 
                stl_entity_type,
                step_entity_type,
                COUNT(*) as usage_count,
                AVG(confidence) as avg_confidence,
                SUM(CASE WHEN success = TRUE THEN 1 ELSE 0 END) * 1.0 / COUNT(*) as success_rate
            FROM mappings
            GROUP BY stl_entity_type, step_entity_type
            ORDER BY usage_count DESC
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        
        return [
            {
                'stl_entity': row[0],
                'step_entity': row[1],
                'usage_count': row[2],
                'avg_confidence': row[3],
                'success_rate': row[4]
            }
            for row in rows
        ]
    
    def export_mappings(self, format: str = 'json') -> str:
        """Export all mappings"""
        cursor = self.conn.cursor()
        
        cursor.execute('SELECT * FROM mappings WHERE success = TRUE')
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        
        mappings = []
        for row in rows:
            mapping = dict(zip(columns, row))
            mapping['stl_features'] = json.loads(mapping['stl_features'])
            mapping['step_schema'] = json.loads(mapping['step_schema'])
            mapping['metadata'] = json.loads(mapping.get('metadata', '{}'))
            mappings.append(mapping)
        
        if format == 'json':
            return json.dumps(mappings, indent=2)
        
        return str(mappings)
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
