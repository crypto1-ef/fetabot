"""
EthioFeta — Customer form handler (step by step in Amharic)
Steps: name → age → city → photo → duration → worktype → confirm
"""

import logging
from telegram import (
    Update,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardRemove,
)
from telegram.ext import ContextTypes, ConversationHandler
from database import create_request, get_active_request, init_db
from config import ADMIN_ID
import messages as M

logger = logging.getLogger(__name__)

# Conversation states
ASK_NAME, ASK_AGE, ASK_CITY, ASK_PHOTO, ASK_DURATION, ASK_WORKTYPE, CONFIRM = range(7)

init_db()


async def start_customer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    existing = get_active_request(user.id)
    if existing:
        status_map = {
            'pending':         "⏳ ጥያቄዎ ከአስተዳዳሪው ጋር ነው። ትንሽ ይጠብቁ።",
            'awaiting_permit': "📄 እባክዎ ፈቃድዎን ይላኩ። /permit ብለው ይጀምሩ።",
            'permit_review':   "⏳ ፈቃድዎ በገምጋም ላይ ነው። ትንሽ ይጠብቁ።",
        }
        msg = status_map.get(existing['status'], "⏳ ጥያቄዎ በሂደት ላይ ነው።")
        await update.message.reply_text(msg, reply_markup=ReplyKeyboardRemove())
        return ConversationHandler.END

    await update.message.reply_text(
        M.WELCOME,
        reply_markup=ReplyKeyboardRemove(),
        parse_mode="Markdown",
    )
    await update.message.reply_text(M.ASK_NAME)
    return ASK_NAME


async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.message.text.strip()
    if len(name) < 2:
        await update.message.reply_text(M.ERR_NAME)
        return ASK_NAME
    context.user_data["name"] = name
    await update.message.reply_text(M.ASK_AGE)
    return ASK_AGE


async def get_age(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if not text.isdigit() or not (15 <= int(text) <= 100):
        await update.message.reply_text(M.ERR_AGE)
        return ASK_AGE
    context.user_data["age"] = text
    await update.message.reply_text(M.ASK_CITY)
    return ASK_CITY


async def get_city(update: Update, context: ContextTypes.DEFAULT_TYPE):
    city = update.message.text.strip()
    if len(city) < 2:
        await update.message.reply_text(M.ERR_CITY)
        return ASK_CITY
    context.user_data["city"] = city
    await update.message.reply_text(M.ASK_PHOTO)
    return ASK_PHOTO


async def get_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.photo:
        await update.message.reply_text(M.ERR_PHOTO)
        return ASK_PHOTO
    context.user_data["photo_file_id"] = update.message.photo[-1].file_id
    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton(M.BTN_SHORT, callback_data="dur_short"),
        InlineKeyboardButton(M.BTN_LONG,  callback_data="dur_long"),
    ]])
    await update.message.reply_text(M.ASK_DURATION, reply_markup=keyboard)
    return ASK_DURATION


async def get_duration(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    duration = "አጭር ጊዜ" if query.data == "dur_short" else "ረዥም ጊዜ"
    context.user_data["duration"] = duration
    await query.edit_message_text(f"⏱ ምርጫዎ: *{duration}*", parse_mode="Markdown")
    await context.bot.send_message(query.from_user.id, M.ASK_WORKTYPE)
    return ASK_WORKTYPE


async def get_worktype(update: Update, context: ContextTypes.DEFAULT_TYPE):
    worktype = update.message.text.strip()
    if len(worktype) < 2:
        await update.message.reply_text(M.ERR_WORKTYPE)
        return ASK_WORKTYPE
    context.user_data["worktype"] = worktype
    d = context.user_data
    summary = M.CONFIRM_SUMMARY.format(
        name=d["name"],
        age=d["age"],
        city=d["city"],
        duration=d["duration"],
        worktype=d["worktype"],
    )
    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton(M.BTN_CONFIRM_YES, callback_data="confirm_yes"),
        InlineKeyboardButton(M.BTN_CONFIRM_NO,  callback_data="confirm_no"),
    ]])
    # Show summary with their photo
    await context.bot.send_photo(
        chat_id=update.effective_user.id,
        photo=d["photo_file_id"],
        caption=summary,
        reply_markup=keyboard,
        parse_mode="Markdown",
    )
    return CONFIRM


async def handle_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "confirm_no":
        await query.edit_message_caption(caption="✏️ እሺ፣ እንደገና እንጀምር።")
        await context.bot.send_message(query.from_user.id, M.ASK_NAME)
        context.user_data.clear()
        return ASK_NAME

    user = query.from_user
    d = context.user_data
    request_id = create_request(
        customer_id=user.id,
        username=user.username or "",
        full_name=d["name"],
        age=d["age"],
        city=d["city"],
        location=d.get("location", d["city"]),
        duration=d["duration"],
        worktype=d["worktype"],
        photo_file_id=d.get("photo_file_id", ""),
    )

    await query.edit_message_caption(caption="✅ *ጥያቄዎ ተቀብሏል!*", parse_mode="Markdown")
    await context.bot.send_message(user.id, M.REQUEST_RECEIVED)

    # Notify admin with photo
    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton(M.ADMIN_BTN_MATCH,   callback_data=f"match_{request_id}"),
        InlineKeyboardButton(M.ADMIN_BTN_DISMISS, callback_data=f"dismiss_{request_id}"),
    ]])
    caption = M.ADMIN_NEW_REQUEST.format(
        name=d["name"],
        age=d["age"],
        city=d["city"],
        location=d.get("location", d["city"]),
        duration=d["duration"],
        worktype=d["worktype"],
        customer_id=user.id,
    )
    try:
        await context.bot.send_photo(
            chat_id=ADMIN_ID,
            photo=d["photo_file_id"],
            caption=caption,
            reply_markup=keyboard,
            parse_mode="Markdown",
        )
    except Exception as e:
        logger.error(f"Could not notify admin: {e}")
        await context.bot.send_message(
            ADMIN_ID, caption,
            reply_markup=keyboard,
            parse_mode="Markdown",
        )

    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(M.CANCELLED, reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END
