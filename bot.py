"""
SRA Bot - የሥራ አቅም አስተዳደር ቦት
"""

import logging
import asyncio
import sys
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    filters,
)
from config import BOT_TOKEN
from handlers import registration, admin, status

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def main():
    app = Application.builder().token(BOT_TOKEN).build()

    reg_conv = ConversationHandler(
        entry_points=[CommandHandler("start", registration.start_registration)],
        states={
            registration.ASK_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, registration.get_name)
            ],
            registration.ASK_AGE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, registration.get_age)
            ],
            registration.ASK_LOCATION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, registration.get_location)
            ],
            registration.ASK_PHONE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, registration.get_phone),
                MessageHandler(filters.CONTACT, registration.get_phone_contact),
            ],
            registration.ASK_PHOTO: [
                MessageHandler(filters.PHOTO, registration.get_photo)
            ],
        },
        fallbacks=[CommandHandler("cancel", registration.cancel)],
    )

    app.add_handler(reg_conv)
    app.add_handler(CallbackQueryHandler(status.handle_status, pattern="^status_"))
    app.add_handler(CallbackQueryHandler(admin.handle_admin_callback, pattern="^admin_"))
    app.add_handler(CommandHandler("admin", admin.admin_panel))
    app.add_handler(CommandHandler("workers", admin.list_workers))
    app.add_handler(CommandHandler("pending", admin.list_pending))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, status.show_main_menu))

    logger.info("SRA Bot started...")

    async with app:
        await app.initialize()
        await app.start()
        await app.updater.start_polling(drop_pending_updates=True)
        logger.info("Bot is running. Press Ctrl+C to stop.")
        await asyncio.Event().wait()  # run forever


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
