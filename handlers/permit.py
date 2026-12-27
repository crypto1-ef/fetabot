"""
EthioFeta — Permit upload handler
Customer uploads permit after being matched with a worker.
"""

import logging
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes, ConversationHandler
from database import get_active_request, set_permit, get_request
from config import ADMIN_ID
import messages as M

logger = logging.getLogger(__name__)

WAIT_PERMIT = 100  # conversation state


async def start_permit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    req = get_active_request(user.id)

    if not req:
        await update.message.reply_text("⚠️ ንቁ ጥያቄ አልተገኘም። /start ብለው ይጀምሩ።")
        return ConversationHandler.END

    if req["status"] != "awaiting_permit":
        status_map = {
            "pending":       "⏳ ጥያቄዎ ገና በጥበቃ ላይ ነው። አስተዳዳሪው ሲመርጥ ፈቃድ ይጠይቃሉ።",
            "permit_review": "⏳ ፈቃድዎ አስቀድሞ ተልኳል። አስተዳዳሪው እየገመገሙ ነው።",
        }
        msg = status_map.get(req["status"], "⚠️ ፈቃድ አሁን ማስገባት አይቻልም።")
        await update.message.reply_text(msg)
        return ConversationHandler.END

    await update.message.reply_text(M.ASK_PERMIT)
    return WAIT_PERMIT


async def receive_permit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    req = get_active_request(user.id)

    if not req:
        await update.message.reply_text("⚠️ ንቁ ጥያቄ አልተገኘም።")
        return ConversationHandler.END

    # Accept photo or document
    file_id = None
    if update.message.photo:
        file_id = update.message.photo[-1].file_id
    elif update.message.document:
        file_id = update.message.document.file_id
    else:
        await update.message.reply_text(M.PERMIT_INVALID_FILE)
        return WAIT_PERMIT

    set_permit(req["id"], file_id)
    await update.message.reply_text(M.PERMIT_WAITING)

    # Notify admin with approve/reject buttons
    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton(M.ADMIN_BTN_APPROVE_PERMIT, callback_data=f"permit_approve_{req['id']}"),
        InlineKeyboardButton(M.ADMIN_BTN_REJECT_PERMIT,  callback_data=f"permit_reject_{req['id']}"),
    ]])

    caption = M.ADMIN_PERMIT_RECEIVED.format(
        name=req["full_name"],
        worktype=req["worktype"],
        location=req["location"],
    )

    try:
        if update.message.photo:
            await context.bot.send_photo(
                ADMIN_ID, photo=file_id, caption=caption,
                reply_markup=keyboard, parse_mode="Markdown",
            )
        else:
            await context.bot.send_document(
                ADMIN_ID, document=file_id, caption=caption,
                reply_markup=keyboard, parse_mode="Markdown",
            )
    except Exception as e:
        logger.error(f"Could not notify admin about permit: {e}")

    return ConversationHandler.END


async def cancel_permit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(M.CANCELLED)
    return ConversationHandler.END
