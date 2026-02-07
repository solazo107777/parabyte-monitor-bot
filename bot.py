"""
بوت تيليجرام لمراقبة والتحكم في موقع SAWA5CARD
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import asyncio
from datetime import datetime

from config import *
from monitor import MonitoringSystem
from database import Database

# إعداد السجلات
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=getattr(logging, LOG_LEVEL),
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# تهيئة النظام
db = Database(DB_FILE)
monitoring_system = MonitoringSystem(MONITORED_PAGES)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج أمر /start"""
    user_id = str(update.effective_user.id)
    
    # التحقق من صلاحية المستخدم
    if user_id != TELEGRAM_CHAT_ID:
        await update.message.reply_text("⛔ عذراً، ليس لديك صلاحية استخدام هذا البوت.")
        return
    
    keyboard = [
        [InlineKeyboardButton("📊 حالة الموقع", callback_data='status')],
        [InlineKeyboardButton("🔍 فحص فوري", callback_data='check')],
        [InlineKeyboardButton("📈 تقرير شامل", callback_data='report')],
        [InlineKeyboardButton("⚙️ الإعدادات", callback_data='settings')],
        [InlineKeyboardButton("❓ المساعدة", callback_data='help')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_message = f"""
🤖 **مرحباً بك في بوت مراقبة {WEBSITE_NAME}**

أنا هنا لمساعدتك في مراقبة والتحكم في الموقع.

📋 **الوظائف الرئيسية:**
• مراقبة حالة الموقع بشكل دوري
• إرسال تنبيهات فورية عند حدوث مشاكل
• توفير تقارير وإحصائيات مفصلة
• التحكم في إعدادات المراقبة

اختر من القائمة أدناه أو استخدم الأوامر المتاحة.
    """
    
    await update.message.reply_text(welcome_message, reply_markup=reply_markup, parse_mode='Markdown')
    logger.info(f"المستخدم {user_id} بدأ البوت")


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج أمر /status"""
    query = update.callback_query
    if query:
        await query.answer()
        message = query.message
    else:
        message = update.message
    
    await message.reply_text("⏳ جارٍ فحص حالة الموقع...")
    
    summary = monitoring_system.get_summary()
    
    status_text = f"""
📊 **حالة الموقع - {WEBSITE_NAME}**
⏰ الوقت: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📈 **الإحصائيات:**
• إجمالي الصفحات: {summary['total_pages']}
• متاح: {summary['online']} ✅
• غير متاح: {summary['offline']} ❌
• متوسط زمن الاستجابة: {summary['avg_response_time']}s

📄 **تفاصيل الصفحات:**
"""
    
    for result in summary['results']:
        status_icon = "✅" if result['is_available'] else "❌"
        response_time = f"{result['response_time']}s" if result['response_time'] else "N/A"
        status_text += f"\n{status_icon} **{result['page_name']}**\n"
        status_text += f"   └ الحالة: {result['status']}\n"
        status_text += f"   └ زمن الاستجابة: {response_time}\n"
        if result['error']:
            status_text += f"   └ الخطأ: {result['error']}\n"
    
    await message.reply_text(status_text, parse_mode='Markdown')
    
    # حفظ النتائج في قاعدة البيانات
    for result in summary['results']:
        db.save_check_result(result)


async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج أمر /check"""
    await status(update, context)


async def report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج أمر /report"""
    query = update.callback_query
    if query:
        await query.answer()
        message = query.message
    else:
        message = update.message
    
    await message.reply_text("📊 جارٍ إنشاء التقرير...")
    
    # الحصول على الإحصائيات
    stats_24h = db.get_statistics(24)
    stats_7d = db.get_statistics(168)  # 7 أيام
    
    report_text = f"""
📈 **تقرير شامل - {WEBSITE_NAME}**
⏰ تاريخ التقرير: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

━━━━━━━━━━━━━━━━━━━━
📊 **إحصائيات آخر 24 ساعة:**
• إجمالي الفحوصات: {stats_24h['total_checks']}
• فحوصات ناجحة: {stats_24h['successful_checks']} ✅
• فحوصات فاشلة: {stats_24h['failed_checks']} ❌
• نسبة التوفر: {stats_24h['uptime_percentage']}%
• متوسط زمن الاستجابة: {stats_24h['avg_response_time']}s
• أقل زمن استجابة: {stats_24h['min_response_time']}s
• أعلى زمن استجابة: {stats_24h['max_response_time']}s

━━━━━━━━━━━━━━━━━━━━
📊 **إحصائيات آخر 7 أيام:**
• إجمالي الفحوصات: {stats_7d['total_checks']}
• فحوصات ناجحة: {stats_7d['successful_checks']} ✅
• فحوصات فاشلة: {stats_7d['failed_checks']} ❌
• نسبة التوفر: {stats_7d['uptime_percentage']}%
• متوسط زمن الاستجابة: {stats_7d['avg_response_time']}s

━━━━━━━━━━━━━━━━━━━━
🔍 **الحالة الحالية:**
"""
    
    # إضافة الحالة الحالية
    summary = monitoring_system.get_summary()
    for result in summary['results']:
        status_icon = "✅" if result['is_available'] else "❌"
        report_text += f"\n{status_icon} {result['page_name']}: {result['status']}"
    
    await message.reply_text(report_text, parse_mode='Markdown')


async def monitor_on(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """تفعيل المراقبة التلقائية"""
    monitoring_system.enable_monitoring()
    db.save_setting('monitoring_enabled', 'true')
    
    message = update.message if update.message else update.callback_query.message
    await message.reply_text("✅ تم تفعيل المراقبة التلقائية")
    logger.info("تم تفعيل المراقبة التلقائية")


async def monitor_off(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """تعطيل المراقبة التلقائية"""
    monitoring_system.disable_monitoring()
    db.save_setting('monitoring_enabled', 'false')
    
    message = update.message if update.message else update.callback_query.message
    await message.reply_text("⏸️ تم تعطيل المراقبة التلقائية")
    logger.info("تم تعطيل المراقبة التلقائية")


async def settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج أمر /settings"""
    query = update.callback_query
    if query:
        await query.answer()
        message = query.message
    else:
        message = update.message
    
    monitoring_status = "مفعلة ✅" if monitoring_system.monitoring_enabled else "معطلة ⏸️"
    
    keyboard = [
        [InlineKeyboardButton("🟢 تفعيل المراقبة", callback_data='monitor_on'),
         InlineKeyboardButton("🔴 تعطيل المراقبة", callback_data='monitor_off')],
        [InlineKeyboardButton("🔙 رجوع", callback_data='back_to_main')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    settings_text = f"""
⚙️ **الإعدادات**

📊 **حالة المراقبة:** {monitoring_status}
⏱️ **فترة المراقبة:** {MONITOR_INTERVAL} ثانية
🌐 **الموقع المراقب:** {WEBSITE_URL}
📄 **عدد الصفحات:** {len(MONITORED_PAGES)}
⏳ **مهلة الانتظار:** {TIMEOUT} ثانية
    """
    
    await message.reply_text(settings_text, reply_markup=reply_markup, parse_mode='Markdown')


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج أمر /help"""
    query = update.callback_query
    if query:
        await query.answer()
        message = query.message
    else:
        message = update.message
    
    help_text = """
❓ **المساعدة - قائمة الأوامر**

📋 **الأوامر المتاحة:**

/start - بدء البوت وعرض القائمة الرئيسية
/status - عرض حالة الموقع الحالية
/check - فحص فوري للموقع
/report - الحصول على تقرير شامل
/monitor_on - تفعيل المراقبة التلقائية
/monitor_off - تعطيل المراقبة التلقائية
/settings - عرض وتعديل الإعدادات
/help - عرض هذه المساعدة

━━━━━━━━━━━━━━━━━━━━
📊 **الوظائف:**

🔍 **المراقبة التلقائية:**
عند تفعيلها، سيقوم البوت بفحص الموقع كل 5 دقائق وإرسال تنبيهات عند حدوث مشاكل.

📈 **التقارير:**
يمكنك الحصول على تقارير مفصلة عن أداء الموقع خلال فترات زمنية مختلفة.

⚙️ **الإعدادات:**
يمكنك تخصيص إعدادات المراقبة حسب احتياجاتك.

━━━━━━━━━━━━━━━━━━━━
💡 **نصائح:**

• استخدم /status للحصول على معلومات سريعة
• فعّل المراقبة التلقائية للحصول على تنبيهات فورية
• راجع التقارير بانتظام لمتابعة أداء الموقع
    """
    
    keyboard = [[InlineKeyboardButton("🔙 رجوع للقائمة الرئيسية", callback_data='back_to_main')]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await message.reply_text(help_text, reply_markup=reply_markup, parse_mode='Markdown')


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج أزرار الكيبورد"""
    query = update.callback_query
    await query.answer()
    
    if query.data == 'status':
        await status(update, context)
    elif query.data == 'check':
        await check(update, context)
    elif query.data == 'report':
        await report(update, context)
    elif query.data == 'settings':
        await settings(update, context)
    elif query.data == 'help':
        await help_command(update, context)
    elif query.data == 'monitor_on':
        await monitor_on(update, context)
    elif query.data == 'monitor_off':
        await monitor_off(update, context)
    elif query.data == 'back_to_main':
        # إعادة إرسال رسالة البداية
        await query.message.delete()
        update.message = query.message
        await start(update, context)


async def periodic_monitoring(context: ContextTypes.DEFAULT_TYPE):
    """المراقبة الدورية"""
    if not monitoring_system.monitoring_enabled:
        return
    
    logger.info("بدء الفحص الدوري")
    summary = monitoring_system.get_summary()
    
    # حفظ النتائج
    for result in summary['results']:
        db.save_check_result(result)
    
    # إرسال تنبيه إذا كان هناك مشاكل
    if summary['offline'] > 0:
        alert_text = f"""
⚠️ **تنبيه - مشكلة في الموقع!**
⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

❌ عدد الصفحات غير المتاحة: {summary['offline']}

📄 **التفاصيل:**
"""
        for result in summary['results']:
            if not result['is_available']:
                alert_text += f"\n❌ {result['page_name']}\n"
                alert_text += f"   └ الحالة: {result['status']}\n"
                if result['error']:
                    alert_text += f"   └ الخطأ: {result['error']}\n"
        
        await context.bot.send_message(
            chat_id=TELEGRAM_CHAT_ID,
            text=alert_text,
            parse_mode='Markdown'
        )


def main():
    """الدالة الرئيسية"""
    logger.info("بدء تشغيل البوت...")
    
    # إنشاء التطبيق
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # إضافة معالجات الأوامر
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("status", status))
    application.add_handler(CommandHandler("check", check))
    application.add_handler(CommandHandler("report", report))
    application.add_handler(CommandHandler("monitor_on", monitor_on))
    application.add_handler(CommandHandler("monitor_off", monitor_off))
    application.add_handler(CommandHandler("settings", settings))
    application.add_handler(CommandHandler("help", help_command))
    
    # إضافة معالج الأزرار
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # إضافة المراقبة الدورية
    job_queue = application.job_queue
    job_queue.run_repeating(periodic_monitoring, interval=MONITOR_INTERVAL, first=10)
    
    logger.info("البوت جاهز للعمل!")
    
    # بدء البوت
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
