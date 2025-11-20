# admin_bot.py - Private Admin Bot
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = "8453077610:AAFdPmEUrnJv7rfhzZ5DwVVB7EioMFd6K7E"
ADMIN_ID = 8551190513

async def paid(update: ContextTypes.DEFAULT_TYPE, context):
    if update.effective_user.id != ADMIN_ID: return
    try:
        uid = int(context.args[0])
        await context.bot.send_message(uid, "✅ Your withdrawal has been processed! Check your bank account.")
        await update.message.reply_text(f"Paid message sent to {uid}")
    except:
        await update.message.reply_text("Error")

async def ban(update: ContextTypes.DEFAULT_TYPE, context):
    if update.effective_user.id != ADMIN_ID: return
    uid = int(context.args[0])
    await update.message.reply_text(f"Ban command for {uid} (manual ban in database if needed)")

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("paid", paid))   # /paid 123456789
app.add_handler(CommandHandler("ban", ban))     # /ban 123456789
print("Admin Bot Running - Waiting for withdrawals...")
app.run_polling()
