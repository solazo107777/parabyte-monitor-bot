"""
وحدة المراقبة لموقع SAWA5CARD
"""

import requests
import time
from datetime import datetime
from bs4 import BeautifulSoup
import logging
from typing import Dict, Optional, List

logger = logging.getLogger(__name__)


class WebsiteMonitor:
    """فئة لمراقبة الموقع"""
    
    def __init__(self, url: str, timeout: int = 10):
        self.url = url
        self.timeout = timeout
        self.last_status = None
        self.last_check_time = None
        
    def check_status(self) -> Dict:
        """فحص حالة الموقع"""
        result = {
            'timestamp': datetime.now().isoformat(),
            'url': self.url,
            'status': 'unknown',
            'response_time': None,
            'status_code': None,
            'error': None,
            'is_available': False
        }
        
        try:
            start_time = time.time()
            response = requests.get(self.url, timeout=self.timeout, allow_redirects=True)
            response_time = time.time() - start_time
            
            result['response_time'] = round(response_time, 2)
            result['status_code'] = response.status_code
            result['is_available'] = response.status_code == 200
            result['status'] = 'online' if response.status_code == 200 else 'error'
            
            if response.status_code != 200:
                result['error'] = f"HTTP {response.status_code}"
                
            logger.info(f"تم فحص {self.url}: {result['status']} - {response_time:.2f}s")
            
        except requests.exceptions.Timeout:
            result['status'] = 'timeout'
            result['error'] = 'انتهت مهلة الاتصال'
            logger.warning(f"انتهت مهلة الاتصال بـ {self.url}")
            
        except requests.exceptions.ConnectionError:
            result['status'] = 'connection_error'
            result['error'] = 'فشل الاتصال بالموقع'
            logger.error(f"فشل الاتصال بـ {self.url}")
            
        except Exception as e:
            result['status'] = 'error'
            result['error'] = str(e)
            logger.error(f"خطأ في فحص {self.url}: {e}")
        
        self.last_status = result
        self.last_check_time = datetime.now()
        return result
    
    def get_page_content(self) -> Optional[str]:
        """الحصول على محتوى الصفحة"""
        try:
            response = requests.get(self.url, timeout=self.timeout)
            if response.status_code == 200:
                return response.text
        except Exception as e:
            logger.error(f"خطأ في الحصول على محتوى {self.url}: {e}")
        return None
    
    def extract_title(self) -> Optional[str]:
        """استخراج عنوان الصفحة"""
        content = self.get_page_content()
        if content:
            try:
                soup = BeautifulSoup(content, 'html.parser')
                title = soup.find('title')
                return title.text if title else None
            except Exception as e:
                logger.error(f"خطأ في استخراج العنوان: {e}")
        return None


class MonitoringSystem:
    """نظام المراقبة الشامل"""
    
    def __init__(self, pages: List[Dict]):
        self.monitors = {}
        for page in pages:
            self.monitors[page['name']] = WebsiteMonitor(page['url'])
        self.monitoring_enabled = False
        
    def check_all(self) -> List[Dict]:
        """فحص جميع الصفحات"""
        results = []
        for name, monitor in self.monitors.items():
            result = monitor.check_status()
            result['page_name'] = name
            results.append(result)
        return results
    
    def get_summary(self) -> Dict:
        """الحصول على ملخص الحالة"""
        results = self.check_all()
        
        total = len(results)
        online = sum(1 for r in results if r['is_available'])
        offline = total - online
        avg_response_time = sum(r['response_time'] for r in results if r['response_time']) / total if total > 0 else 0
        
        return {
            'total_pages': total,
            'online': online,
            'offline': offline,
            'avg_response_time': round(avg_response_time, 2),
            'results': results,
            'timestamp': datetime.now().isoformat()
        }
    
    def enable_monitoring(self):
        """تفعيل المراقبة"""
        self.monitoring_enabled = True
        logger.info("تم تفعيل المراقبة")
    
    def disable_monitoring(self):
        """تعطيل المراقبة"""
        self.monitoring_enabled = False
        logger.info("تم تعطيل المراقبة")
