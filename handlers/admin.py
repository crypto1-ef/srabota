"""
Admin handler — approve/reject registrations, view worker list with status.
"""

import logging
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
from database import (
    get_all_approved, get_all_pending,
    approve_worker, reject_worker, get_worker,
)
from config import ADMIN_ID

logger = logging.getLogger(__name__)


def _is_admin(user_id: int) -> bool:
    return user_id == ADMIN_ID


# ── /admin — main panel ────────────────────────────────────────────────────────

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_admin(update.effective_user.id):
        await update.message.reply_text("🚫 ይህ ትዕዛዝ ለአስተዳዳሪ ብቻ ነው።")
        return

    pending = get_all_pending()
    approved = get_all_approved()

    available = [w for w in approved if w["status"] == "available"]
    occupied = [w for w in approved if w["status"] == "occupied"]

    text = (
        "🛠 *SRA — የአስተዳዳሪ ፓነል*\n\n"
        f"👥 ጠቅላላ ሠራተኞች: *{len(approved)}*\n"
        f"🟢 ነፃ: *{len(available)}*\n"
        f"🔴 ተሰማርቷል: *{len(occupied)}*\n"
        f"⏳ ጥያቄዎች: *{len(pending)}*\n\n"
        "ትዕዛዞች:\n"
        "• /workers — ሁሉንም ሠራተኞች ይመልከቱ\n"
        "• /pending — ያልተፈቀዱ ጥያቄዎችን ይመልከቱ"
    )

    await update.message.reply_text(text, parse_mode="Markdown")


# ── /workers — full list ───────────────────────────────────────────────────────

async def list_workers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_admin(update.effective_user.id):
        await update.message.reply_text("🚫 ይህ ትዕዛዝ ለአስተዳዳሪ ብቻ ነው።")
        return

    workers = get_all_approved()
    if not workers:
        await update.message.reply_text("📭 ምንም ሠራተኞች እስካሁን አልተፈቀዱም።")
        return

    lines = ["👷 *SRA — የሠራተኞች ዝርዝር*\n"]
    for i, w in enumerate(workers, 1):
        emoji = "🟢" if w["status"] == "available" else "🔴"
        status_label = "ነፃ" if w["status"] == "available" else "ተሰማርቷል"
        lines.append(
            f"{i}. {emoji} *{w['full_name']}*\n"
            f"   📍 {w['location']} | 📞 {w['phone']}\n"
            f"   ሁኔታ: {status_label}\n"
        )

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


# ── /pending — pending approvals ──────────────────────────────────────────────

async def list_pending(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_admin(update.effective_user.id):
        await update.message.reply_text("🚫 ይህ ትዕዛዝ ለአስተዳዳሪ ብቻ ነው።")
        return

    pending = get_all_pending()
    if not pending:
        await update.message.reply_text("✅ ምንም ያልተፈቀዱ ጥያቄዎች የሉም።")
        return

    await update.message.reply_text(
        f"⏳ *{len(pending)} ያልተፈቀዱ ጥያቄዎች አሉ:*",
        parse_mode="Markdown",
    )

    for w in pending:
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("✅ ፍቀድ", callback_data=f"admin_approve_{w['telegram_id']}"),
                InlineKeyboardButton("❌ ውድቅ", callback_data=f"admin_reject_{w['telegram_id']}"),
            ]
        ])

        caption = (
            f"👤 *ስም:* {w['full_name']}\n"
            f"🎂 *እድሜ:* {w['age']}\n"
            f"📍 *አካባቢ:* {w['location']}\n"
            f"📞 *ስልክ:* {w['phone']}\n"
            f"🆔 *ID:* `{w['telegram_id']}`"
        )

        try:
            await update.message.reply_photo(
                photo=w["photo_file_id"],
                caption=caption,
                parse_mode="Markdown",
                reply_markup=keyboard,
            )
        except Exception:
            await update.message.reply_text(
                caption, parse_mode="Markdown", reply_markup=keyboard
            )


# ── Callback: approve / reject ─────────────────────────────────────────────────

async def handle_admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if not _is_admin(query.from_user.id):
        await query.answer("🚫 ፈቃድ የለዎትም።", show_alert=True)
        return

    parts = query.data.split("_")       # admin_approve_12345  or  admin_reject_12345
    action = parts[1]
    target_id = int(parts[2])

    worker = get_worker(target_id)
    name = worker["full_name"] if worker else str(target_id)

    if action == "approve":
        approve_worker(target_id)
        # Notify worker
        try:
            await context.bot.send_message(
                chat_id=target_id,
                text=(
                    "🎉 *እንኳን ደስ አለዎ!*\n\n"
                    "አካውንትዎ በአስተዳዳሪው ተፈቅዷል። ✅\n\n"
                    "አሁን ሁኔታዎን ማሳወቅ ይችላሉ። "
                    "/start ብለው ይጀምሩ።"
                ),
                parse_mode="Markdown",
            )
        except Exception as e:
            logger.warning(f"Could not notify worker {target_id}: {e}")

        await query.edit_message_caption(
            caption=f"✅ *{name}* ተፈቅዷል።",
            parse_mode="Markdown",
        )

    elif action == "reject":
        reject_worker(target_id)
        # Notify worker
        try:
            await context.bot.send_message(
                chat_id=target_id,
                text=(
                    "😔 *ምዝገባዎ ውድቅ ሆኗል።*\n\n"
                    "ለተጨማሪ መረጃ አስተዳዳሪውን ያነጋግሩ።\n"
                    "እንደገና ለመሞከር /start ይጻፉ።"
                ),
                parse_mode="Markdown",
            )
        except Exception as e:
            logger.warning(f"Could not notify worker {target_id}: {e}")

        await query.edit_message_caption(
            caption=f"❌ *{name}* ውድቅ ሆኗል።",
            parse_mode="Markdown",
        )
