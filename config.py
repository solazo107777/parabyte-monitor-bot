"""
ملف التكوين لبوت مراقبة متجر Parabyte
"""

# معلومات البوت (يمكنك تغيير التوكن هنا)
TELEGRAM_BOT_TOKEN = "8092096240:AAH3A6R6e_RSHbuu2CabPqVGkZenq8DZuKs"
TELEGRAM_CHAT_ID = "8485358925"

# معلومات المتجر المراقب
WEBSITE_URL = "https://t.me/parabyte_bot"
WEBSITE_NAME = "Parabyte Store"

# إعدادات المراقبة
MONITOR_INTERVAL = 300  # الفترة بين الفحوصات بالثواني (5 دقائق)
TIMEOUT = 15  # مهلة الانتظار للطلبات بالثواني
MAX_RESPONSE_TIME = 10  # الحد الأقصى لزمن الاستجابة المقبول بالثواني

# الصفحات المراقبة
MONITORED_PAGES = [
    {"url": "https://t.me/parabyte_bot", "name": "بوت المتجر"},
    {"url": "https://t.me/s/parabyt777eStore", "name": "قناة التحديثات"},
]

# إعدادات قاعدة البيانات
DB_FILE = "monitoring_data.db"

# إعدادات السجلات
LOG_FILE = "bot.log"
LOG_LEVEL = "INFO"
