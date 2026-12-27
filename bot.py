"""
EthioFeta Bot — Main entry point
Customer management system in Amharic
"""

import logging
import sys
import asyncio
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    filters,
)
from config import BOT_TOKEN
from handlers import customer, permit, admin

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # ── Customer registration conversation ────────────────────────────────────
    customer_conv = ConversationHandler(
        entry_points=[CommandHandler("start", customer.start_customer)],
        states={
            customer.ASK_NAME:     [MessageHandler(filters.TEXT & ~filters.COMMAND, customer.get_name)],
            customer.ASK_AGE:      [MessageHandler(filters.TEXT & ~filters.COMMAND, customer.get_age)],
            customer.ASK_CITY:     [MessageHandler(filters.TEXT & ~filters.COMMAND, customer.get_city)],
            customer.ASK_PHOTO:    [MessageHandler(filters.PHOTO, customer.get_photo)],
            customer.ASK_DURATION: [CallbackQueryHandler(customer.get_duration, pattern="^dur_")],
            customer.ASK_WORKTYPE: [MessageHandler(filters.TEXT & ~filters.COMMAND, customer.get_worktype)],
            customer.CONFIRM:      [CallbackQueryHandler(customer.handle_confirm, pattern="^confirm_")],
        },
        fallbacks=[CommandHandler("cancel", customer.cancel)],
    )

    # ── Permit upload conversation ────────────────────────────────────────────
    permit_conv = ConversationHandler(
        entry_points=[CommandHandler("permit", permit.start_permit)],
        states={
            permit.WAIT_PERMIT: [
                MessageHandler(filters.PHOTO, permit.receive_permit),
                MessageHandler(filters.Document.ALL, permit.receive_permit),
            ],
        },
        fallbacks=[CommandHandler("cancel", permit.cancel_permit)],
    )

    # ── Set price conversation ────────────────────────────────────────────────
    setprice_conv = ConversationHandler(
        entry_points=[CommandHandler("setprice", admin.setprice_start)],
        states={
            admin.WAIT_SHORT_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin.setprice_short)],
            admin.WAIT_LONG_PRICE:  [MessageHandler(filters.TEXT & ~filters.COMMAND, admin.setprice_long)],
        },
        fallbacks=[CommandHandler("cancel", admin.setprice_cancel)],
    )

    # ── Register all handlers ─────────────────────────────────────────────────
    app.add_handler(customer_conv)
    app.add_handler(permit_conv)
    app.add_handler(setprice_conv)

    app.add_handler(CommandHandler("admin",    admin.admin_panel))
    app.add_handler(CommandHandler("requests", admin.list_requests))
    app.add_handler(CommandHandler("workers",  admin.list_workers))
    app.add_handler(CommandHandler("history",  admin.history))
    app.add_handler(CommandHandler("stats",    admin.stats))

    app.add_handler(CallbackQueryHandler(
        admin.handle_admin_callback,
        pattern="^(match|pick|dismiss|permit_approve|permit_reject)_"
    ))

    logger.info("EthioFeta Bot started...")

    async with app:
        await app.initialize()
        await app.start()
        await app.updater.start_polling(drop_pending_updates=True)
        logger.info("Bot is running. Press Ctrl+C to stop.")
        await asyncio.Event().wait()


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
