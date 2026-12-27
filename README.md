# EthioFeta Bot — Customer Management System

A Telegram bot for matching customers with workers in Amharic.

---

## File Structure
```
ethiofeta/
├── bot.py              → Entry point
├── config.py           → Token, Admin ID, default prices
├── database.py         → SQLite database
├── messages.py         → ALL Amharic messages (edit here)
├── requirements.txt
├── START_BOT.bat       → Windows one-click start
└── handlers/
    ├── __init__.py
    ├── customer.py     → Customer form (step by step)
    ├── permit.py       → Permit upload
    └── admin.py        → Admin panel, matching, permit review
```

---

## Setup

### 1. Create bot via @BotFather → get token
### 2. Get your Telegram ID via @userinfobot
### 3. Edit config.py:
```python
BOT_TOKEN = "your_token_here"
ADMIN_ID  = 123456789
```

### 4. IMPORTANT — SRA bot database
This bot reads workers from the SRA bot database (`sra.db`).
Place `sra.db` (from your SRA bot folder) in the **same folder** as this bot,
OR run both bots from the same folder.

### 5. Run:
Double-click `START_BOT.bat`

---

## Full Customer Flow
1. Customer sends `/start` → fills form step by step (name, city, location, duration, work type)
2. Confirms summary
3. Admin receives notification with ✅ Match / 🚫 Dismiss buttons
4. Admin taps **Match** → sees available workers from SRA bot → picks one
5. Customer gets notified to upload their permit → sends `/permit`
6. Customer uploads permit photo or PDF
7. Admin reviews permit → taps ✅ Approve or ❌ Reject
8. If approved → customer receives worker's phone number
9. Customer calls worker, they agree, meet, and work is done
10. Next job → customer fills form again from scratch (no account)

---

## Admin Commands
| Command | Description |
|---------|-------------|
| `/admin` | Dashboard — totals and prices |
| `/requests` | View all pending requests |
| `/workers` | View available workers (from SRA bot) |
| `/setprice` | Edit short/long term prices |
| `/history` | Past 20 jobs |
| `/stats` | Numbers summary |

---

## Editing Amharic Messages
Open `messages.py` in Notepad and change any text.
The `{placeholders}` like `{name}`, `{phone}` are filled automatically — keep them.

---

## Running Both Bots Together
Put both `sra_bot` and `ethiofeta` folders on the same computer.
Run each in its own terminal window:
- Terminal 1: inside `sra_bot` → `python bot.py`
- Terminal 2: inside `ethiofeta` → `python bot.py`

For the worker matching to work, make sure `sra.db` is accessible.
The easiest way: copy `sra.db` from the sra_bot folder into the ethiofeta folder,
or set the `SRA_DB` path in `handlers/admin.py` to the full path of your sra.db file.
