import os
import random
import time
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

BOT_TOKEN = os.getenv("8452531348:AAHACgiquz2BEGs1zQBl4iV1a1t2Ife2VAk")

otp_store = {}
daily_limit = {}
MAX_DAILY = 100
OTP_EXPIRY = 300  # 5 minutes

def today():
    return time.strftime("%Y-%m-%d")

def can_send(chat_id):
    d = today()
    if chat_id not in daily_limit or daily_limit[chat_id]["date"] != d:
        daily_limit[chat_id] = {"date": d, "count": 0}

    if daily_limit[chat_id]["count"] >= MAX_DAILY:
        return False

    daily_limit[chat_id]["count"] += 1
    return True

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "✅ OTP BOT ACTIVE\n\n"
        "/otp <user_id>\n"
        "Daily limit: 100 OTP"
    )

async def otp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    if not can_send(chat_id):
        await update.message.reply_text("❌ Daily 100 OTP limit reached")
        return

    if len(context.args) != 1:
        await update.message.reply_text("Usage: /otp user_id")
        return

    user_id = context.args[0]
    code = random.randint(100000, 999999)

    otp_store[user_id] = {
        "otp": str(code),
        "time": time.time()
    }

    await update.message.reply_text(
        f"🔐 OTP GENERATED\n\n"
        f"User ID: {user_id}\n"
        f"OTP: {code}\n"
        f"Valid: 5 minutes"
    )

async def verify(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) != 2:
        await update.message.reply_text("Usage: /verify user_id otp")
        return

    user_id, otp = context.args

    if user_id not in otp_store:
        await update.message.reply_text("❌ No OTP found")
        return

    data = otp_store[user_id]

    if time.time() - data["time"] > OTP_EXPIRY:
        del otp_store[user_id]
        await update.message.reply_text("❌ OTP expired")
        return

    if otp == data["otp"]:
        del otp_store[user_id]
        await update.message.reply_text("✅ OTP VERIFIED")
    else:
        await update.message.reply_text("❌ Wrong OTP")

if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("otp", otp))
    app.add_handler(CommandHandler("verify", verify))

    print("🤖 OTP BOT RUNNING")
    app.run_polling()
