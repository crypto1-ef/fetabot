"""
EthioFeta — All Amharic messages in one file.
Edit any string here to change what the bot says.
{placeholders} are filled automatically by the bot.
"""

# ── Welcome & form ──────────────────────────────────────────────────────────────

WELCOME = (
    "🌟 እንኳን ደህና መጡ EthioFeta!\n\n"
    "ሠራተኛ ለማግኘት ጥቂት ጥያቄዎችን ይመልሱ።\n"
    "ለመሰረዝ /cancel ይጻፉ።"
)

ASK_NAME     = "👤 ሙሉ ስምዎን ያስገቡ:"
ASK_AGE      = "🎂 እድሜዎን ያስገቡ (ቁጥር):"
ASK_CITY     = "🏙 ከተማዎን ያስገቡ (ለምሳሌ: አዲስ አበባ):"
ASK_PHOTO    = "📸 የፕሮፋይል ፎቶዎን ይላኩ:"
ASK_DURATION = (
    "⏱ ሥራው ምን ያህል ጊዜ ይፈጃል?\n\n"
    "ከዚህ በታች ያለውን ይምረጡ:"
)
BTN_SHORT    = "⚡ አጭር ጊዜ (ቀናት ወይም ሳምንታት)"
BTN_LONG     = "📅 ረዥም ጊዜ (ወራት ወይም ዓመታት)"
ASK_WORKTYPE = "🔧 ምን ዓይነት ሥራ ይፈልጋሉ? (ለምሳሌ: ግንባታ፣ ጽዳት፣ ጥበቃ፣ ሹፌር):"

CONFIRM_SUMMARY = (
    "📋 መረጃዎን ያረጋግጡ:\n\n"
    "👤 ስም: {name}\n"
    "🎂 እድሜ: {age}\n"
    "🏙 ከተማ: {city}\n"
    "⏱ ጊዜ: {duration}\n"
    "🔧 ሥራ: {worktype}\n\n"
    "ትክክል ነው?"
)

BTN_CONFIRM_YES = "✅ አዎ፣ ትክክል ነው"
BTN_CONFIRM_NO  = "✏️ አርም — እንደገና ሞክር"

REQUEST_RECEIVED = (
    "✅ ጥያቄዎ ተቀብሏል!\n\n"
    "አስተዳዳሪው ሠራተኛ ሲመርጥልዎ ማሳወቂያ ይደርስዎታል። ትንሽ ይጠብቁ። 🙏"
)

# ── Permit ──────────────────────────────────────────────────────────────────────

ASK_PERMIT = (
    "📄 ሠራተኛ የቀጠረበት ፈቃድ ያስፈልጋል።\n\n"
    "እባክዎ ፈቃድዎን (permit) ፎቶ ወይም ሰነድ አድርገው ይላኩ:"
)

PERMIT_WAITING = (
    "✅ ፈቃድዎ ተቀብሏል!\n\n"
    "አስተዳዳሪው እየገመገሙ ነው። ትንሽ ይጠብቁ። 🙏"
)

PERMIT_APPROVED = (
    "✅ ፈቃድዎ ተቀባይነት አግኝቷል!\n\n"
    "👷 ሠራተኛ: {worker_name}\n"
    "📞 ስልክ: {phone}\n\n"
    "ሠራተኛውን ይደውሉና ሥራውን ይጀምሩ። 💪"
)

PERMIT_REJECTED = (
    "❌ ፈቃድዎ ተቀባይነት አላገኘም።\n\n"
    "ትክክለኛ ፈቃድ ይዘው እንደገና ይላኩ ወይም አስተዳዳሪውን ያነጋግሩ።"
)

PERMIT_INVALID_FILE = "⚠️ እባክዎ ፈቃዱን እንደ ፎቶ ወይም ፋይል (PDF) ይላኩ።"

# ── Errors & cancel ─────────────────────────────────────────────────────────────

ERR_NAME     = "⚠️ እባክዎ ትክክለኛ ሙሉ ስም ያስገቡ።"
ERR_AGE      = "⚠️ እባክዎ ትክክለኛ እድሜ ያስገቡ (ለምሳሌ: 30)።"
ERR_CITY     = "⚠️ እባክዎ ትክክለኛ ከተማ ያስገቡ።"
ERR_PHOTO    = "⚠️ እባክዎ ፎቶ ይላኩ።"
ERR_WORKTYPE = "⚠️ እባክዎ የሥራ ዓይነት ያስገቡ (ለምሳሌ: ጽዳት፣ ግንባታ)።"

CANCELLED = "❌ ተሰርዟል። እንደገና ለመጀመር /start ይጻፉ።"

# ── Admin messages ───────────────────────────────────────────────────────────────

ADMIN_NEW_REQUEST = (
    "🔔 አዲስ የሥራ ጥያቄ — EthioFeta\n\n"
    "👤 ስም: {name}\n"
    "🎂 እድሜ: {age}\n"
    "🏙 ከተማ: {city}\n"
    "📍 አካባቢ: {location}\n"
    "⏱ ጊዜ: {duration}\n"
    "🔧 ሥራ: {worktype}\n"
    "🆔 ID: {customer_id}"
)

ADMIN_BTN_MATCH    = "👷 ሠራተኛ ምረጥ"
ADMIN_BTN_DISMISS  = "🚫 ጥያቄ ውድቅ"

ADMIN_PERMIT_RECEIVED = (
    "📄 አዲስ ፈቃድ ተልኳል — EthioFeta\n\n"
    "👤 ደንበኛ: {name}\n"
    "🔧 ሥራ: {worktype}\n"
    "📍 አካባቢ: {location}\n\n"
    "ፈቃዱን ይገምግሙ:"
)

ADMIN_BTN_APPROVE_PERMIT = "✅ ፈቃድ ፍቀድ"
ADMIN_BTN_REJECT_PERMIT  = "❌ ፈቃድ ውድቅ አድርግ"

ADMIN_NO_WORKERS        = "⚠️ በአሁኑ ጊዜ ነፃ ሠራተኛ የለም።"
ADMIN_PICK_WORKER       = "👷 ለዚህ ደንበኛ ሠራተኛ ይምረጡ:"
ADMIN_MATCHED           = "✅ ሠራተኛ ተመርጧል። ደንበኛው ፈቃዱን እንዲልክ ተነግሯል።"
ADMIN_REQUEST_DISMISSED = "🚫 ጥያቄው ውድቅ ሆኗል።"

CUSTOMER_DISMISSED = (
    "😔 ጥያቄዎ በአስተዳዳሪው ውድቅ ሆኗል።\n\n"
    "ለተጨማሪ መረጃ አስተዳዳሪውን ያነጋግሩ።\n"
    "እንደገና ለመሞከር /start ይጻፉ።"
)
