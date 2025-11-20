# user_bot.py - FINAL CLEAN - 3 channels ₦150 each (NO CHANNEL 4)
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters
from telegram.error import BadRequest
import sqlite3, datetime, requests

TOKEN = "8325709323:AAHFGkGXQ6wNJvvW5VB3Vs3Qo3eTpM9a0Og"
ADMIN_BOT_TOKEN = "8453077610:AAHFGkGXQ6wNJvvW5VB3Vs3Qo3eTpM9a0Og"
ADMIN_ID = 8551190513

conn = sqlite3.connect("perfect.db", check_same_thread=False)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS users 
             (user_id INTEGER PRIMARY KEY, balance REAL DEFAULT 0, 
              tasks_completed TEXT DEFAULT "", last_signin TEXT, bank_details TEXT, banned INTEGER DEFAULT 0)''')
conn.commit()

# ONLY 3 CHANNELS - ₦150 each
CHANNELS = [
    "https://t.me/listoflegitupdate",
    "https://t.me/mdscryptopay",
    "https://t.me/paidupdate"
]

MENU_KEYBOARD = ReplyKeyboardMarkup([["📱 Menu"]], resize_keyboard=True)

def inline_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💰 Balance", callback_data="bal")],
        [InlineKeyboardButton("📋 Tasks ₦150 each", callback_data="tasks")],
        [InlineKeyboardButton("🤑 Daily ₦20", callback_data="daily")],
        [InlineKeyboardButton("👥 Referral ₦100", callback_data="ref")],
        [InlineKeyboardButton("💸 Withdraw ₦1000+", callback_data="wd")]
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    c.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user.id,))
    conn.commit()

    await update.message.reply_text(
        "🇳🇬 *WELCOME TO LEGIT NAIRA EARNER 2025* 🇳🇬\n\n"
        "💰 Earn real Naira daily without stress!\n\n"
        "✅ Join 3 channels = ₦450 (₦150 each)\n"
        "🤑 Daily Sign-in = ₦20\n"
        "👥 Referral = ₦100 when they finish all tasks\n"
        "💸 Minimum withdrawal = ₦1000 to any Nigerian bank\n\n"
        "Click the *Menu 📱* button below anytime!",
        parse_mode="Markdown",
        reply_markup=MENU_KEYBOARD
    )

async def menu_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📱 Main Menu", reply_markup=inline_menu())

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    u = q.from_user.id

    c.execute("SELECT banned,balance,tasks_completed,last_signin FROM users WHERE user_id=?", (u,))
    row = c.fetchone() or (0,0,"","")
    banned, bal, tasks, last = row

    if banned == 1:
        await q.edit_message_text("🚫 You have been banned permanently.")
        return

    d = q.data

    if d == "bal":
        await q.edit_message_text(f"💰 Your Balance: ₦{bal:,.2f}", reply_markup=inline_menu())

    elif d == "daily":
        today = str(datetime.date.today())
        if last == today:
            await q.edit_message_text("⏰ You already claimed ₦20 today!")
        else:
            c.execute("UPDATE users SET balance=balance+20, last_signin=? WHERE user_id=?", (today,u))
            conn.commit()
            await q.edit_message_text("🎉 Daily Sign-in Successful! +₦20")

    elif d == "tasks":
        kb = [[InlineKeyboardButton(f"Join Channel {i+1}", url=CHANNELS[i])] for i in range(3)]
        done = tasks.split(",")
        for i in range(3):
            status = "✅ Done" if str(i+1) in done else "🔴 Not Joined"
            kb.append([InlineKeyboardButton(f"{status} → Claim ₦150", callback_data=f"claim{i+1}")])
        kb.append([InlineKeyboardButton("🔙 Back to Menu", callback_data="home")])
        await q.edit_message_text("You MUST join the channel before claiming ₦150", reply_markup=InlineKeyboardMarkup(kb))

    elif d.startswith("claim"):
        task_num = d[-1]
        done = tasks.split(",")
        if task_num in done:
            await q.edit_message_text("You already claimed this task!")
            return

        channel_username = CHANNELS[int(task_num)-1].split("/")[-1]
        try:
            member = await context.bot.get_chat_member(f"@{channel_username}", u)
            if member.status in ["member", "administrator", "creator"]:
                done.append(task_num)
                new_tasks = ",".join(done)
                c.execute("UPDATE users SET tasks_completed=?, balance=balance+150 WHERE user_id=?", (new_tasks,u))  # ← ₦150
                conn.commit()
                await q.edit_message_text(f"✅ Verified! Task {task_num} claimed → +₦150")
            else:
                await q.edit_message_text("❌ Verification failed! Join the channel first.")
        except:
            await q.edit_message_text("❌ Could not verify. Make sure you joined correctly and bot is admin in channel.")

    elif d == "ref":
        link = f"https://t.me/{(await context.bot.get_me()).username}?start={u}"
        await q.edit_message_text(f"👥 Referral Link\nEarn ₦100 when they finish all tasks\n\n{link}", reply_markup=inline_menu())

    elif d == "wd":
        if bal < 1000:
            await q.edit_message_text(f"❌ Minimum withdrawal is ₦1000\nYou have ₦{bal:,.2f}")
        else:
            context.user_data["wd"] = True
            await q.edit_message_text("💸 Send your bank details:\n\nBank Name:\nAccount Name:\nAccount Number:\nPhone Number (optional)")

    elif d == "home":
        await q.edit_message_text("📱 Main Menu", reply_markup=inline_menu())

async def text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("wd"):
        details = update.message.text
        user = update.effective_user
        c.execute("UPDATE users SET bank_details=? WHERE user_id=?", (details,user.id))
        conn.commit()

        msg = f"💸 NEW WITHDRAWAL REQUEST\n\nUser: {user.full_name} (@{user.username or 'No username'})\nID: {user.id}\nBalance: ₦{c.execute('SELECT balance FROM users WHERE user_id=?',(user.id,)).fetchone()[0]:,.2f}\n\nBank Details:\n{details}"
        requests.get(f"https://api.telegram.org/bot{ADMIN_BOT_TOKEN}/sendMessage?chat_id={ADMIN_ID}&text={msg}")

        await update.message.reply_text("✅ Withdrawal request sent!\nYou will be paid within 24 hours.", reply_markup=MENU_KEYBOARD)
        context.user_data["wd"] = False

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("menu", menu_command))
app.add_handler(MessageHandler(filters.Regex("^📱 Menu$"), menu_command))
app.add_handler(CallbackQueryHandler(button))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text))

print("FINAL CLEAN BOT - 3 TASKS ₦150 EACH - LIVE!")
app.run_polling()
