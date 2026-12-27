"""
Registration conversation handler (Amharic)
Steps: name → age → location → phone → photo
"""

import logging
from telegram import (
    Update,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from telegram.ext import ContextTypes, ConversationHandler
from database import worker_exists, get_worker, create_worker, init_db
from config import ADMIN_ID

logger = logging.getLogger(__name__)

# Conversation states
ASK_NAME, ASK_AGE, ASK_LOCATION, ASK_PHONE, ASK_PHOTO = range(5)

init_db()


async def start_registration(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    tid = user.id

    # Already registered & approved
    if worker_exists(tid):
        worker = get_worker(tid)
        if worker["approved"]:
            await update.message.reply_text(
                "✅ *እንኳን ደህና መጡ!*\n\nእርስዎ አስቀድሞ ተመዝግበዋል። "
                "ከዚህ በታች ያለውን የሁኔታ ቁልፍ ይጠቀሙ።",
                parse_mode="Markdown",
            )
            from handlers.status import show_main_menu
            await show_main_menu(update, context)
        else:
            await update.message.reply_text(
                "⏳ *ምዝገባዎ በግምገማ ላይ ነው።*\n\n"
                "አስተዳዳሪው አካውንትዎን ሲያረጋግጡ ማሳወቂያ ይደርስዎታል።",
                parse_mode="Markdown",
            )
        return ConversationHandler.END

    await update.message.reply_text(
        "🌟 *እንኳን ደህና መጡ SRA ቦት!*\n\n"
        "ይህ ቦት ሠራተኞች ሁኔታቸውን (ተሰማርቷል / ነፃ ነው) "
        "እንዲያሳውቁ ያስችላቸዋል።\n\n"
        "ለመጀመር ምዝገባ ያስፈልጋል። እስቲ እንጀምር! 👇\n\n"
        "❌ ለመሰረዝ /cancel ይጻፉ\n\n"
        "*ሙሉ ስምዎን ያስገቡ:*",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove(),
    )
    return ASK_NAME


async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.message.text.strip()
    if len(name) < 2:
        await update.message.reply_text("⚠️ እባክዎ ትክክለኛ ሙሉ ስም ያስገቡ።")
        return ASK_NAME

    context.user_data["full_name"] = name
    await update.message.reply_text(
        f"👍 *{name}* — ጥሩ!\n\n*እድሜዎን ያስገቡ (ቁጥር):*",
        parse_mode="Markdown",
    )
    return ASK_AGE


async def get_age(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if not text.isdigit() or not (15 <= int(text) <= 80):
        await update.message.reply_text("⚠️ እባክዎ ትክክለኛ እድሜ ያስገቡ (ለምሳሌ: 25)።")
        return ASK_AGE

    context.user_data["age"] = int(text)
    await update.message.reply_text(
        "📍 *አካባቢዎን ያስገቡ:*\n_(ለምሳሌ: አዲስ አበባ፣ ቦሌ)_",
        parse_mode="Markdown",
    )
    return ASK_LOCATION


async def get_location(update: Update, context: ContextTypes.DEFAULT_TYPE):
    location = update.message.text.strip()
    if len(location) < 2:
        await update.message.reply_text("⚠️ እባክዎ ትክክለኛ አካባቢ ያስገቡ።")
        return ASK_LOCATION

    context.user_data["location"] = location

    phone_btn = KeyboardButton("📱 ስልክ ቁጥሬን አጋራ", request_contact=True)
    markup = ReplyKeyboardMarkup([[phone_btn]], resize_keyboard=True, one_time_keyboard=True)

    await update.message.reply_text(
        "📞 *ስልክ ቁጥርዎን ያስገቡ:*\n"
        "_(ወይም ከዚህ በታች ያለውን ቁልፍ ይጫኑ)_",
        parse_mode="Markdown",
        reply_markup=markup,
    )
    return ASK_PHONE


async def get_phone_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    contact = update.message.contact
    context.user_data["phone"] = contact.phone_number
    await update.message.reply_text(
        "✅ ስልክ ቁጥር ተቀብሏል!\n\n"
        "📸 *የፕሮፋይል ፎቶዎን ይላኩ:*",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove(),
    )
    return ASK_PHOTO


async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    phone = update.message.text.strip()
    # Accept Ethiopian or international formats
    if not (phone.startswith("+") or phone.startswith("09") or phone.startswith("07")) or len(phone) < 9:
        await update.message.reply_text(
            "⚠️ እባክዎ ትክክለኛ ስልክ ቁጥር ያስገቡ (ለምሳሌ: +251911223344 ወይም 0911223344)።"
        )
        return ASK_PHONE

    context.user_data["phone"] = phone
    await update.message.reply_text(
        "✅ ስልክ ቁጥር ተቀብሏል!\n\n"
        "📸 *የፕሮፋይል ፎቶዎን ይላኩ:*",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove(),
    )
    return ASK_PHOTO


async def get_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    photo = update.message.photo[-1]  # highest resolution
    file_id = photo.file_id

    data = context.user_data
    create_worker(
        telegram_id=user.id,
        username=user.username or "",
        full_name=data["full_name"],
        age=data["age"],
        location=data["location"],
        phone=data["phone"],
        photo_file_id=file_id,
    )

    await update.message.reply_text(
        "🎉 *ምዝገባ ተጠናቋል!*\n\n"
        "⏳ አካውንትዎ በአስተዳዳሪው ዘንድ ለማረጋገጫ ተልኳል።\n"
        "ሲፈቀድ ማሳወቂያ ይደርስዎታል።\n\n"
        "ስለ SRA ቦት አመሰግናለሁ! 🙏",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove(),
    )

    # Notify admin
    await _notify_admin(context, user, data, file_id)

    context.user_data.clear()
    return ConversationHandler.END


async def _notify_admin(context, user, data, file_id):
    username_str = f"@{user.username}" if user.username else "—"
    caption = (
        "🆕 *አዲስ ምዝገባ ጥያቄ — SRA*\n\n"
        f"👤 *ስም:* {data['full_name']}\n"
        f"🎂 *እድሜ:* {data['age']}\n"
        f"📍 *አካባቢ:* {data['location']}\n"
        f"📞 *ስልክ:* {data['phone']}\n"
        f"🔗 *Username:* {username_str}\n"
        f"🆔 *ID:* `{user.id}`"
    )

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ ፍቀድ", callback_data=f"admin_approve_{user.id}"),
            InlineKeyboardButton("❌ ውድቅ", callback_data=f"admin_reject_{user.id}"),
        ]
    ])

    try:
        await context.bot.send_photo(
            chat_id=ADMIN_ID,
            photo=file_id,
            caption=caption,
            parse_mode="Markdown",
            reply_markup=keyboard,
        )
    except Exception as e:
        logger.error(f"Could not notify admin: {e}")


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "❌ *ምዝገባ ተሰርዟል።*\n/start ብለው እንደገና ይሞክሩ።",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove(),
    )
    return ConversationHandler.END
