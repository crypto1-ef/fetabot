"""
EthioFeta — Admin handler
"""

import logging
import os
import sqlite3
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes, ConversationHandler
from database import (
    get_request, get_all_pending, get_all_requests,
    set_request_status, set_matched_worker,
    get_setting, set_setting,
)
from config import ADMIN_ID
import messages as M

logger = logging.getLogger(__name__)

WAIT_SHORT_PRICE, WAIT_LONG_PRICE = 200, 201


def is_admin(user_id):
    return user_id == ADMIN_ID


def _find_sra_db():
    """Search common locations for sra.db"""
    candidates = [
        # Same folder as ethiofeta bot
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sra.db"),
        # OneDrive Desktop
        os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "sra_bot", "sra.db"),
        os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "sra_bot", "sra_bot", "sra.db"),
        # Regular Desktop
        os.path.join(os.path.expanduser("~"), "Desktop", "sra_bot", "sra.db"),
        # Downloads
        os.path.join(os.path.expanduser("~"), "Downloads", "sra_bot", "sra.db"),
        os.path.join(os.path.expanduser("~"), "Downloads", "sra.db"),
    ]
    for path in candidates:
        if os.path.exists(path):
            logger.info(f"Found sra.db at: {path}")
            return path
    logger.warning(f"sra.db not found. Searched: {candidates}")
    return None


def _get_available_workers():
    """Get available workers from SRA bot database."""
    sra_path = _find_sra_db()
    if not sra_path:
        return [], None  # no workers, no path
    try:
        conn = sqlite3.connect(sra_path)
        conn.row_factory = sqlite3.Row
        workers = conn.execute(
            "SELECT * FROM workers WHERE approved=1 AND status='available'"
        ).fetchall()
        conn.close()
        return list(workers), sra_path
    except Exception as e:
        logger.error(f"Error reading SRA DB: {e}")
        return [], sra_path


def _get_worker_by_id(worker_id):
    """Get a specific worker from SRA database."""
    sra_path = _find_sra_db()
    if not sra_path:
        return None
    try:
        conn = sqlite3.connect(sra_path)
        conn.row_factory = sqlite3.Row
        worker = conn.execute(
            "SELECT * FROM workers WHERE telegram_id=?", (worker_id,)
        ).fetchone()
        conn.close()
        return worker
    except Exception as e:
        logger.error(f"Error fetching worker {worker_id}: {e}")
        return None


# ── /admin ─────────────────────────────────────────────────────────────────────

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("🚫 ይህ ትዕዛዝ ለአስተዳዳሪ ብቻ ነው።")
        return
    pending = get_all_pending()
    all_req = get_all_requests()
    completed = [r for r in all_req if r["status"] == "completed"]
    short_price = get_setting("short_price") or "500"
    long_price  = get_setting("long_price")  or "1000"
    workers, sra_path = _get_available_workers()
    db_status = f"✅ {sra_path}" if sra_path else "❌ sra.db አልተገኘም"
    await update.message.reply_text(
        f"🛠 *EthioFeta — የአስተዳዳሪ ፓነል*\n\n"
        f"⏳ ጥያቄዎች: *{len(pending)}*\n"
        f"✅ የተጠናቀቁ: *{len(completed)}*\n"
        f"👷 ነፃ ሠራተኞች: *{len(workers)}*\n\n"
        f"💰 አጭር ጊዜ: *{short_price} ብር*\n"
        f"💰 ረዥም ጊዜ: *{long_price} ብር*\n\n"
        f"🗄 SRA DB: `{db_status}`\n\n"
        "ትዕዛዞች:\n"
        "• /requests — ጥያቄዎችን ይመልከቱ\n"
        "• /workers — ሠራተኞችን ይመልከቱ\n"
        "• /setprice — ዋጋ ይቀይሩ\n"
        "• /history — ያለፉ ሥራዎች\n"
        "• /stats — ስታቲስቲክስ",
        parse_mode="Markdown",
    )


# ── /requests ──────────────────────────────────────────────────────────────────

async def list_requests(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("🚫 ይህ ትዕዛዝ ለአስተዳዳሪ ብቻ ነው።")
        return
    pending = get_all_pending()
    if not pending:
        await update.message.reply_text("✅ ምንም ያልተፈቱ ጥያቄዎች የሉም።")
        return
    await update.message.reply_text(f"⏳ *{len(pending)} ጥያቄዎች አሉ:*", parse_mode="Markdown")
    for req in pending:
        keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton(M.ADMIN_BTN_MATCH,   callback_data=f"match_{req['id']}"),
            InlineKeyboardButton(M.ADMIN_BTN_DISMISS, callback_data=f"dismiss_{req['id']}"),
        ]])
        text = M.ADMIN_NEW_REQUEST.format(
            name=req["full_name"], age=req.get("age", "—"),
            city=req["city"], location=req["location"],
            duration=req["duration"], worktype=req["worktype"],
            customer_id=req["customer_id"],
        )
        if req.get("photo_file_id"):
            await update.message.reply_photo(
                photo=req["photo_file_id"],
                caption=text,
                reply_markup=keyboard,
                parse_mode="Markdown",
            )
        else:
            await update.message.reply_text(text, reply_markup=keyboard, parse_mode="Markdown")


# ── /workers ───────────────────────────────────────────────────────────────────

async def list_workers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("🚫 ይህ ትዕዛዝ ለአስተዳዳሪ ብቻ ነው።")
        return
    workers, sra_path = _get_available_workers()
    if not sra_path:
        await update.message.reply_text(
            "❌ *sra.db አልተገኘም!*\n\n"
            "sra.db ፋይልን ወደ ethiofeta_bot ፎልደር ኮፒ ያድርጉ።\n"
            f"የሚፈለገው ቦታ:\n`{os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sra.db')}`",
            parse_mode="Markdown",
        )
        return
    if not workers:
        await update.message.reply_text(M.ADMIN_NO_WORKERS)
        return
    lines = ["👷 *ነፃ ሠራተኞች:*\n"]
    for w in workers:
        lines.append(f"🟢 *{w['full_name']}* — {w['location']} | 📞 {w['phone']}")
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


# ── /history ───────────────────────────────────────────────────────────────────

async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("🚫 ይህ ትዕዛዝ ለአስተዳዳሪ ብቻ ነው።")
        return
    all_req = get_all_requests()
    if not all_req:
        await update.message.reply_text("📭 ምንም ታሪክ የለም።")
        return
    lines = ["📋 *የሥራ ታሪክ:*\n"]
    status_label = {
        "pending": "⏳", "awaiting_permit": "📄",
        "permit_review": "🔍", "completed": "✅", "dismissed": "🚫",
    }
    for r in all_req[:20]:
        emoji = status_label.get(r["status"], "❓")
        lines.append(f"{emoji} *{r['full_name']}* — {r['worktype']} ({r['duration']})")
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


# ── /stats ─────────────────────────────────────────────────────────────────────

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("🚫 ይህ ትዕዛዝ ለአስተዳዳሪ ብቻ ነው።")
        return
    all_req = get_all_requests()
    total     = len(all_req)
    completed = len([r for r in all_req if r["status"] == "completed"])
    pending   = len([r for r in all_req if r["status"] == "pending"])
    dismissed = len([r for r in all_req if r["status"] == "dismissed"])
    await update.message.reply_text(
        f"📊 *EthioFeta — ስታቲስቲክስ*\n\n"
        f"📋 ጠቅላላ ጥያቄዎች: *{total}*\n"
        f"✅ የተጠናቀቀ: *{completed}*\n"
        f"⏳ በጥበቃ: *{pending}*\n"
        f"🚫 ውድቅ: *{dismissed}*",
        parse_mode="Markdown",
    )


# ── /setprice ──────────────────────────────────────────────────────────────────

async def setprice_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("🚫 ይህ ትዕዛዝ ለአስተዳዳሪ ብቻ ነው።")
        return ConversationHandler.END
    short = get_setting("short_price") or "500"
    long  = get_setting("long_price")  or "1000"
    await update.message.reply_text(
        f"💰 *ዋጋ ማስተካከያ*\n\n"
        f"አሁናዊ ዋጋ:\n"
        f"⚡ አጭር ጊዜ: *{short} ብር*\n"
        f"📅 ረዥም ጊዜ: *{long} ብር*\n\n"
        f"አዲስ አጭር ጊዜ ዋጋ ያስገቡ (ቁጥር ብቻ):",
        parse_mode="Markdown",
    )
    return WAIT_SHORT_PRICE


async def setprice_short(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if not text.isdigit():
        await update.message.reply_text("⚠️ ቁጥር ብቻ ያስገቡ (ለምሳሌ: 500)።")
        return WAIT_SHORT_PRICE
    context.user_data["new_short"] = text
    await update.message.reply_text(
        f"✅ አጭር ጊዜ: *{text} ብር*\n\nአሁን አዲስ ረዥም ጊዜ ዋጋ ያስገቡ:",
        parse_mode="Markdown"
    )
    return WAIT_LONG_PRICE


async def setprice_long(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if not text.isdigit():
        await update.message.reply_text("⚠️ ቁጥር ብቻ ያስገቡ (ለምሳሌ: 1000)።")
        return WAIT_LONG_PRICE
    short = context.user_data.get("new_short", "500")
    set_setting("short_price", short)
    set_setting("long_price", text)
    await update.message.reply_text(
        f"✅ *ዋጋ ተቀይሯል!*\n\n⚡ አጭር ጊዜ: *{short} ብር*\n📅 ረዥም ጊዜ: *{text} ብር*",
        parse_mode="Markdown",
    )
    context.user_data.clear()
    return ConversationHandler.END


async def setprice_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ ተሰርዟል።")
    return ConversationHandler.END


# ── Callbacks ──────────────────────────────────────────────────────────────────

async def handle_admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if not is_admin(query.from_user.id):
        await query.answer("🚫 ፈቃድ የለዎትም።", show_alert=True)
        return

    data = query.data

    # ── MATCH: show worker list ──────────────────────────────────────────────
    if data.startswith("match_"):
        request_id = int(data.split("_")[1])
        req = get_request(request_id)
        if not req:
            await query.answer("⚠️ ጥያቄ አልተገኘም።", show_alert=True)
            return

        workers, sra_path = _get_available_workers()

        if not sra_path:
            await query.answer(
                "❌ sra.db አልተገኘም!\n"
                "sra.db ፋይልን ethiofeta_bot ፎልደር ውስጥ ኮፒ ያድርጉ።",
                show_alert=True
            )
            return

        if not workers:
            await query.answer("⚠️ በአሁኑ ጊዜ ነፃ ሠራተኛ የለም።", show_alert=True)
            return

        buttons = [
            [InlineKeyboardButton(
                f"👷 {w['full_name']} — {w['location']}",
                callback_data=f"pick_{request_id}_{w['telegram_id']}"
            )]
            for w in workers
        ]
        try:
            await query.edit_message_caption(
                caption=M.ADMIN_PICK_WORKER,
                reply_markup=InlineKeyboardMarkup(buttons),
            )
        except Exception:
            await query.edit_message_text(
                M.ADMIN_PICK_WORKER,
                reply_markup=InlineKeyboardMarkup(buttons),
            )

    # ── PICK worker ──────────────────────────────────────────────────────────
    elif data.startswith("pick_"):
        parts = data.split("_")
        request_id = int(parts[1])
        worker_id  = int(parts[2])
        req = get_request(request_id)
        if not req:
            await query.answer("⚠️ ጥያቄ አልተገኘም።", show_alert=True)
            return

        worker = _get_worker_by_id(worker_id)
        if not worker:
            await query.answer("⚠️ ሠራተኛ አልተገኘም።", show_alert=True)
            return

        set_matched_worker(request_id, worker_id)

        try:
            await query.edit_message_caption(caption=M.ADMIN_MATCHED)
        except Exception:
            await query.edit_message_text(M.ADMIN_MATCHED)

        await context.bot.send_message(
            req["customer_id"],
            "✅ ሠራተኛ ተመርጦልዎታል!\n\n"
            "📄 ቀጣዩ እርምጃ: ፈቃድዎን ይላኩ።\n"
            "/permit ብለው ፈቃዱን ይላኩ።",
        )

    # ── DISMISS ──────────────────────────────────────────────────────────────
    elif data.startswith("dismiss_"):
        request_id = int(data.split("_")[1])
        req = get_request(request_id)
        if not req:
            await query.answer("⚠️ ጥያቄ አልተገኘም።", show_alert=True)
            return
        set_request_status(request_id, "dismissed")
        try:
            await query.edit_message_caption(caption=M.ADMIN_REQUEST_DISMISSED)
        except Exception:
            await query.edit_message_text(M.ADMIN_REQUEST_DISMISSED)
        try:
            await context.bot.send_message(req["customer_id"], M.CUSTOMER_DISMISSED)
        except Exception as e:
            logger.warning(f"Could not notify customer: {e}")

    # ── PERMIT APPROVE ───────────────────────────────────────────────────────
    elif data.startswith("permit_approve_"):
        request_id = int(data.split("_")[2])
        req = get_request(request_id)
        if not req:
            await query.answer("⚠️ ጥያቄ አልተገኘም።", show_alert=True)
            return

        worker = _get_worker_by_id(req["matched_worker"]) if req["matched_worker"] else None
        set_request_status(request_id, "completed")

        if worker:
            msg = M.PERMIT_APPROVED.format(
                worker_name=worker["full_name"],
                phone=worker["phone"],
            )
        else:
            msg = "✅ ፈቃድዎ ተቀባይነት አግኝቷል! አስተዳዳሪው ሠራተኛ ያነጋግርዎታል።"

        try:
            await context.bot.send_message(req["customer_id"], msg, parse_mode="Markdown")
        except Exception as e:
            logger.warning(f"Could not notify customer: {e}")

        try:
            await query.edit_message_caption(caption="✅ ፈቃድ ፀድቋል። ደንበኛው ተነግሯቸዋል።")
        except Exception:
            await query.edit_message_text("✅ ፈቃድ ፀድቋል። ደንበኛው ተነግሯቸዋል።")

    # ── PERMIT REJECT ────────────────────────────────────────────────────────
    elif data.startswith("permit_reject_"):
        request_id = int(data.split("_")[2])
        req = get_request(request_id)
        if not req:
            await query.answer("⚠️ ጥያቄ አልተገኘም።", show_alert=True)
            return
        set_request_status(request_id, "awaiting_permit")
        try:
            await context.bot.send_message(req["customer_id"], M.PERMIT_REJECTED)
        except Exception as e:
            logger.warning(f"Could not notify customer: {e}")
        try:
            await query.edit_message_caption(caption="❌ ፈቃዱ ውድቅ ሆኗል። ደንበኛው ተነግሯቸዋል።")
        except Exception:
            await query.edit_message_text("❌ ፈቃዱ ውድቅ ሆኗል። ደንበኛው ተነግሯቸዋል።")
