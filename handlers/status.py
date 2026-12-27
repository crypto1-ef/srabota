"""
Status handler — shows Available / Occupied buttons and handles status changes.
"""

import logging
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
from database import worker_exists, get_worker, set_status

logger = logging.getLogger(__name__)


def _status_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🟢 ነፃ ነኝ", callback_data="status_available"),
            InlineKeyboardButton("🔴 ተሰማርቻለሁ", callback_data="status_occupied"),
        ]
    ])


async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    tid = user.id

    if not worker_exists(tid):
        await update.message.reply_text(
            "👋 *SRA ቦት*\n\nእስካሁን አልተመዘገቡም። /start ብለው ምዝገባ ያድርጉ።",
            parse_mode="Markdown",
        )
        return

    worker = get_worker(tid)
    if not worker["approved"]:
        await update.message.reply_text(
            "⏳ አካውንትዎ ገና አልተፈቀደም። እባክዎ አስተዳዳሪው ሲፈቅዱ ይጠብቁ።",
            parse_mode="Markdown",
        )
        return

    current = worker["status"]
    emoji = "🟢" if current == "available" else "🔴"
    label = "ነፃ ነኝ" if current == "available" else "ተሰማርቻለሁ"

    await update.message.reply_text(
        f"👷 *{worker['full_name']}*\n\n"
        f"📍 {worker['location']}\n"
        f"አሁናዊ ሁኔታ: {emoji} *{label}*\n\n"
        "ሁኔታዎን ለመቀየር ከዚህ ይምረጡ:",
        parse_mode="Markdown",
        reply_markup=_status_keyboard(),
    )


async def handle_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    tid = query.from_user.id
    if not worker_exists(tid):
        await query.edit_message_text("❌ አካውንት አልተገኘም። /start ብለው ምዝገባ ያድርጉ።")
        return

    worker = get_worker(tid)
    if not worker["approved"]:
        await query.answer("⏳ አካውንትዎ ገና አልተፈቀደም።", show_alert=True)
        return

    action = query.data.split("_")[1]  # "available" or "occupied"
    set_status(tid, action)

    if action == "available":
        emoji, label = "🟢", "ነፃ ነኝ"
        msg = "✅ ሁኔታዎ ወደ *ነፃ* ተቀይሯል።"
    else:
        emoji, label = "🔴", "ተሰማርቻለሁ"
        msg = "🔴 ሁኔታዎ ወደ *ተሰማርቷል* ተቀይሯል።"

    await query.edit_message_text(
        f"👷 *{worker['full_name']}*\n\n"
        f"📍 {worker['location']}\n"
        f"አሁናዊ ሁኔታ: {emoji} *{label}*\n\n"
        f"{msg}\n\n"
        "ሁኔታዎን ለመቀየር ከዚህ ይምረጡ:",
        parse_mode="Markdown",
        reply_markup=_status_keyboard(),
    )
