"""
وحدة قاعدة البيانات لتخزين سجلات المراقبة
"""

import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class Database:
    """فئة لإدارة قاعدة البيانات"""
    
    def __init__(self, db_file: str):
        self.db_file = db_file
        self.init_database()
    
    def get_connection(self):
        """الحصول على اتصال بقاعدة البيانات"""
        return sqlite3.connect(self.db_file)
    
    def init_database(self):
        """إنشاء جداول قاعدة البيانات"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # جدول سجلات المراقبة
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS monitoring_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                page_name TEXT NOT NULL,
                url TEXT NOT NULL,
                status TEXT NOT NULL,
                status_code INTEGER,
                response_time REAL,
                error TEXT,
                is_available INTEGER
            )
        ''')
        
        # جدول الإعدادات
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("تم تهيئة قاعدة البيانات")
    
    def save_check_result(self, result: Dict):
        """حفظ نتيجة فحص"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO monitoring_logs 
            (timestamp, page_name, url, status, status_code, response_time, error, is_available)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            result['timestamp'],
            result.get('page_name', ''),
            result['url'],
            result['status'],
            result['status_code'],
            result['response_time'],
            result['error'],
            1 if result['is_available'] else 0
        ))
        
        conn.commit()
        conn.close()
    
    def get_recent_logs(self, limit: int = 10) -> List[Dict]:
        """الحصول على السجلات الأخيرة"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT timestamp, page_name, url, status, status_code, response_time, error, is_available
            FROM monitoring_logs
            ORDER BY id DESC
            LIMIT ?
        ''', (limit,))
        
        logs = []
        for row in cursor.fetchall():
            logs.append({
                'timestamp': row[0],
                'page_name': row[1],
                'url': row[2],
                'status': row[3],
                'status_code': row[4],
                'response_time': row[5],
                'error': row[6],
                'is_available': bool(row[7])
            })
        
        conn.close()
        return logs
    
    def get_statistics(self, hours: int = 24) -> Dict:
        """الحصول على إحصائيات"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # حساب الإحصائيات
        cursor.execute('''
            SELECT 
                COUNT(*) as total_checks,
                SUM(is_available) as successful_checks,
                AVG(response_time) as avg_response_time,
                MIN(response_time) as min_response_time,
                MAX(response_time) as max_response_time
            FROM monitoring_logs
            WHERE datetime(timestamp) >= datetime('now', '-' || ? || ' hours')
        ''', (hours,))
        
        row = cursor.fetchone()
        
        stats = {
            'total_checks': row[0] or 0,
            'successful_checks': row[1] or 0,
            'failed_checks': (row[0] or 0) - (row[1] or 0),
            'avg_response_time': round(row[2], 2) if row[2] else 0,
            'min_response_time': round(row[3], 2) if row[3] else 0,
            'max_response_time': round(row[4], 2) if row[4] else 0,
            'uptime_percentage': round((row[1] or 0) / (row[0] or 1) * 100, 2) if row[0] else 0,
            'period_hours': hours
        }
        
        conn.close()
        return stats
    
    def save_setting(self, key: str, value: str):
        """حفظ إعداد"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO settings (key, value, updated_at)
            VALUES (?, ?, ?)
        ''', (key, value, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
    
    def get_setting(self, key: str) -> Optional[str]:
        """الحصول على إعداد"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT value FROM settings WHERE key = ?', (key,))
        row = cursor.fetchone()
        
        conn.close()
        return row[0] if row else None
