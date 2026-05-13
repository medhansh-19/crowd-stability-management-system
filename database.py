"""
CSMS Database Module
Stores metrics for historical analysis and trend prediction
"""

import sqlite3
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import os


class CSMSDatabase:
    """
    Manages metric storage and retrieval for trend analysis
    """
    
    def __init__(self, db_path: str = "csms_data.db"):
        """Initialize database connection"""
        self.db_path = db_path
        self.conn = None
        self.initialize_database()
    
    def initialize_database(self):
        """Create database and tables if they don't exist"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        cursor = self.conn.cursor()
        
        # Main metrics table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            camera_id INTEGER NOT NULL,
            camera_name TEXT,
            context_mode TEXT DEFAULT 'general',
            
            -- Core metrics
            people_count INTEGER,
            density REAL,
            movement_stability REAL,
            bottleneck_score REAL,
            behavior_score REAL,
            csi REAL,
            risk_level TEXT,
            
            -- Advanced metrics
            avg_velocity REAL,
            velocity_variance REAL,
            directional_coherence REAL,
            pressure_index REAL,
            panic_probability REAL,
            
            -- Flow metrics
            entry_rate REAL,
            exit_rate REAL,
            net_flow REAL,
            
            -- Zone metrics (3x3 grid = 9 zones)
            zone_0_density REAL,
            zone_1_density REAL,
            zone_2_density REAL,
            zone_3_density REAL,
            zone_4_density REAL,
            zone_5_density REAL,
            zone_6_density REAL,
            zone_7_density REAL,
            zone_8_density REAL
        )
        """)
        
        # Index for faster queries
        cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_timestamp 
        ON metrics(timestamp)
        """)
        
        cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_camera 
        ON metrics(camera_id)
        """)
        
        self.conn.commit()
    
    def store_metrics(self, camera_id: int, camera_name: str, 
                     metrics: Dict, context_mode: str = 'general'):
        """
        Store metrics for a frame
        
        Args:
            camera_id: Camera identifier
            camera_name: Camera name
            metrics: Dictionary of metrics
            context_mode: Context (concert, stadium, etc.)
        """
        cursor = self.conn.cursor()
        
        timestamp = datetime.now().isoformat()
        
        # Extract zone densities (convert from dict to individual values)
        zone_densities = metrics.get('zone_densities', {})
        zone_values = []
        for i in range(9):
            zone_label = f"Zone {i+1}"
            zone_values.append(zone_densities.get(zone_label, 0.0))
        
        cursor.execute("""
        INSERT INTO metrics (
            timestamp, camera_id, camera_name, context_mode,
            people_count, density, movement_stability, bottleneck_score,
            behavior_score, csi, risk_level,
            avg_velocity, velocity_variance, directional_coherence,
            pressure_index, panic_probability,
            entry_rate, exit_rate, net_flow,
            zone_0_density, zone_1_density, zone_2_density,
            zone_3_density, zone_4_density, zone_5_density,
            zone_6_density, zone_7_density, zone_8_density
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            timestamp, camera_id, camera_name, context_mode,
            metrics.get('person_count', 0),
            metrics.get('density', 0.0),
            metrics.get('movement_stability', 0.0),
            metrics.get('bottleneck_score', 0.0),
            metrics.get('behavior_score', 0.0),
            metrics.get('csi', 0.0),
            metrics.get('risk_level', 'Unknown'),
            metrics.get('avg_velocity', 0.0),
            metrics.get('velocity_variance', 0.0),
            metrics.get('directional_coherence', 0.0),
            metrics.get('pressure_index', 0.0),
            metrics.get('panic_probability', 0.0),
            metrics.get('entry_rate', 0.0),
            metrics.get('exit_rate', 0.0),
            metrics.get('net_flow', 0.0),
            *zone_values
        ))
        
        self.conn.commit()
    
    def get_recent_metrics(self, camera_id: Optional[int] = None,
                          minutes: int = 10) -> pd.DataFrame:
        """
        Get metrics from last N minutes
        
        Args:
            camera_id: Specific camera (None = all cameras)
            minutes: Time window
        
        Returns:
            DataFrame of metrics
        """
        cutoff = (datetime.now() - timedelta(minutes=minutes)).isoformat()
        
        if camera_id is not None:
            query = """
            SELECT * FROM metrics 
            WHERE timestamp > ? AND camera_id = ?
            ORDER BY timestamp DESC
            """
            return pd.read_sql_query(query, self.conn, params=(cutoff, camera_id))
        else:
            query = """
            SELECT * FROM metrics 
            WHERE timestamp > ?
            ORDER BY timestamp DESC
            """
            return pd.read_sql_query(query, self.conn, params=(cutoff,))
    
    def get_metrics_by_timerange(self, hours: int = 1, 
                                 camera_id: Optional[int] = None) -> pd.DataFrame:
        """
        Get metrics for specific time range
        
        Args:
            hours: Time window in hours
            camera_id: Specific camera
        
        Returns:
            DataFrame of metrics
        """
        cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
        
        if camera_id is not None:
            query = """
            SELECT * FROM metrics 
            WHERE timestamp > ? AND camera_id = ?
            ORDER BY timestamp ASC
            """
            return pd.read_sql_query(query, self.conn, params=(cutoff, camera_id))
        else:
            query = """
            SELECT * FROM metrics 
            WHERE timestamp > ?
            ORDER BY timestamp ASC
            """
            return pd.read_sql_query(query, self.conn, params=(cutoff,))
    
    def get_trend_analysis(self, camera_id: int, minutes: int = 10) -> Dict:
        """
        Analyze trends over time period
        
        Args:
            camera_id: Camera to analyze
            minutes: Time window
        
        Returns:
            Dictionary with trend analysis
        """
        df = self.get_recent_metrics(camera_id, minutes)
        
        if df.empty:
            return {
                'has_data': False,
                'message': 'No data available'
            }
        
        # Calculate trends
        recent_csi = df['csi'].tail(10).mean() if len(df) >= 10 else df['csi'].mean()
        older_csi = df['csi'].head(10).mean() if len(df) >= 10 else df['csi'].mean()
        
        csi_change = recent_csi - older_csi
        
        # Trend direction
        if csi_change > 5:
            trend = "Rising"
            trend_emoji = "📈"
        elif csi_change < -5:
            trend = "Falling"
            trend_emoji = "📉"
        else:
            trend = "Stable"
            trend_emoji = "➡️"
        
        # Peak detection
        max_csi = df['csi'].max()
        max_people = df['people_count'].max()
        avg_csi = df['csi'].mean()
        
        return {
            'has_data': True,
            'trend': trend,
            'trend_emoji': trend_emoji,
            'csi_change': csi_change,
            'current_csi': recent_csi,
            'avg_csi': avg_csi,
            'max_csi': max_csi,
            'max_people': max_people,
            'data_points': len(df),
            'timespan_minutes': minutes
        }
    
    def get_zone_hotspots(self, camera_id: int, minutes: int = 10) -> Dict:
        """
        Identify which zones have highest density over time
        
        Args:
            camera_id: Camera to analyze
            minutes: Time window
        
        Returns:
            Dictionary with hotspot analysis
        """
        df = self.get_recent_metrics(camera_id, minutes)
        
        if df.empty:
            return {}
        
        # Average density per zone
        zone_cols = [f'zone_{i}_density' for i in range(9)]
        zone_avgs = {}
        
        for i, col in enumerate(zone_cols):
            if col in df.columns:
                zone_avgs[f'Zone {i+1}'] = df[col].mean()
        
        # Sort by density
        sorted_zones = sorted(zone_avgs.items(), key=lambda x: x[1], reverse=True)
        
        return {
            'hotspots': sorted_zones[:3],  # Top 3
            'all_zones': zone_avgs
        }
    
    def get_statistics(self, camera_id: Optional[int] = None, 
                      hours: int = 24) -> Dict:
        """
        Get statistical summary
        
        Args:
            camera_id: Specific camera
            hours: Time window
        
        Returns:
            Statistics dictionary
        """
        df = self.get_metrics_by_timerange(hours, camera_id)
        
        if df.empty:
            return {'has_data': False}
        
        return {
            'has_data': True,
            'total_records': len(df),
            'avg_csi': df['csi'].mean(),
            'max_csi': df['csi'].max(),
            'min_csi': df['csi'].min(),
            'avg_people': df['people_count'].mean(),
            'max_people': df['people_count'].max(),
            'avg_density': df['density'].mean(),
            'avg_panic_prob': df['panic_probability'].mean(),
            'timespan_hours': hours
        }
    
    def cleanup_old_data(self, days: int = 7):
        """
        Remove data older than N days
        
        Args:
            days: Keep data from last N days
        """
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM metrics WHERE timestamp < ?", (cutoff,))
        self.conn.commit()
        
        # Vacuum to reclaim space
        cursor.execute("VACUUM")
        self.conn.commit()
    
    def get_context_comparison(self, context_mode: str, hours: int = 24) -> Dict:
        """
        Compare current context with historical data for same context
        
        Args:
            context_mode: Context type
            hours: Time window
        
        Returns:
            Comparison data
        """
        cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
        
        query = """
        SELECT AVG(csi) as avg_csi, AVG(people_count) as avg_people
        FROM metrics
        WHERE context_mode = ? AND timestamp > ?
        """
        
        cursor = self.conn.cursor()
        result = cursor.execute(query, (context_mode, cutoff)).fetchone()
        
        if result and result[0] is not None:
            return {
                'has_data': True,
                'historical_avg_csi': result[0],
                'historical_avg_people': result[1]
            }
        else:
            return {'has_data': False}
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()


# Singleton instance
_db_instance = None

def get_database() -> CSMSDatabase:
    """Get singleton database instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = CSMSDatabase()
    return _db_instance
