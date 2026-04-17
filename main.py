import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
import logging
from datetime import datetime

# Logging sozlamalari
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# ================== MA'LUMOTLAR ==================
YOUR_USERNAME = "vsxnz"
SOCIAL_MEDIA = {
    "📸 Instagram": "https://instagram.com/shakhvsn",
    "🎵 TikTok": "https://www.tiktok.com/@vsxnzz",
    "💬 Telegram": "https://t.me/vsxnz",
}

CHANNEL_ID = "@eslatmacontact" 
TOKEN = "YOUR_TOKEN_HERE"

user_questions = {}
# =================================================

async def send_to_channel(context, text):
    """Kanalga xabar yuborish funksiyasi"""
    try:
        await context.bot.send_message(chat_id=CHANNEL_ID, text=text, parse_mode="HTML")
    except Exception as e:
        logging.error(f"Kanalga yuborishda xatolik: {e}")

async def log_user_action(context, user, action, details=""):
    """Foydalanuvchi amallarini kanalga log qilish"""
    text = f"""📝 <b>Foydalanuvchi amali</b>

👤 <b>Foydalanuvchi:</b> {user.full_name}
🆔 <b>ID:</b> <code>{user.id}</code>
⚡ <b>Amal:</b> {action}
📄 <b>Ma'lumot:</b> {details}
⏰ <b>Vaqt:</b> {datetime.now().strftime('%H:%M:%S | %d.%m.%Y')}
"""
    await send_to_channel(context, text)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await log_user_action(context, user, "/start bosdi", "Botni ishga tushirdi")
    
    keyboard = [
        [InlineKeyboardButton("💬 Vsxnz bilan bog'lanish", url=f"https://t.me/{YOUR_USERNAME}")],
        [InlineKeyboardButton("🌐 Ijtimoiy tarmoqlar", callback_data="showsocial")],
        [InlineKeyboardButton("❓ Maxsus savollar", callback_data="special_questions")]
    ]
    
    await update.message.reply_text(
        f"👋 Salom, {user.first_name}!\nNima yordam bera olaman?",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def special_questions_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    keyboard = [
        [InlineKeyboardButton("💕 @vsxnz sevgan qizi", callback_data="q_girl")],
        [InlineKeyboardButton("🔐 Instagram paroli", callback_data="q_instagram")],
        [InlineKeyboardButton("👥 Eng yaqin do'sti", callback_data="q_friend")],
        [InlineKeyboardButton("🔙 Orqaga", callback_data="backto_main")]
    ]
    
    await query.edit_message_text(
        text="❓ Maxsus savollar bo'limi:\n\nBirini tanlang:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def handle_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()
    
    if query.data == "q_girl":
        user_questions[user_id] = {"type": "food", "attempts": 0}
        msg = await query.edit_message_text("🍽️ Savol: Uning eng yaxshi ko'rgan taomi?")
        user_questions[user_id]["message_id"] = msg.message_id
        
    elif query.data == "q_instagram":
        user_questions[user_id] = {"type": "birthdate", "attempts": 0}
        msg = await query.edit_message_text("📅 Tug'ilgan kuni (Format: DD.MM.YYYY):")
        user_questions[user_id]["message_id"] = msg.message_id
        
    elif query.data == "q_friend":
        await query.edit_message_text(
            "👥 Bu sirni faqat @vsxnz o'zi biladi.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Orqaga", callback_data="special_questions")]])
        )

async def check_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    if user_id not in user_questions: return

    answer = update.message.text.strip().lower()
    data = user_questions[user_id]
    
    # Oldingi bot xabarini o'chirishga urinish
    try: await context.bot.delete_message(user_id, data["message_id"])
    except: pass

    if data["type"] == "food":
        if answer in ["manti", "monti"]:
            res = await update.message.reply_text("💖 Mohina 💖")
            await log_user_action(context, user, "To'g'ri javob", f"Taom: {answer}")
            del user_questions[user_id]
            await asyncio.sleep(5)
            await res.delete()
        else:
            data["attempts"] += 1
            if data["attempts"] >= 2:
                await update.message.reply_text("❌ Imkoniyat tugadi.")
                del user_questions[user_id]
            else:
                new_msg = await update.message.reply_text("❌ Noto'g'ri. Yana bir bor urinib ko'ring:")
                data["message_id"] = new_msg.message_id

    # Tug'ilgan kun tekshiruvi ham shu mantiqda davom etadi...

async def show_social(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keyboard = [[InlineKeyboardButton(n, url=u)] for n, u in SOCIAL_MEDIA.items()]
    keyboard.append([InlineKeyboardButton("🔙 Orqaga", callback_data="backto_main")])
    await query.edit_message_text("🌐 Ijtimoiy tarmoqlarim:", reply_markup=InlineKeyboardMarkup(keyboard))

async def back_to_main(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keyboard = [
        [InlineKeyboardButton("💬 Vsxnz bilan bog'lanish", url=f"https://t.me/{YOUR_USERNAME}")],
        [InlineKeyboardButton("🌐 Ijtimoiy tarmoqlar", callback_data="showsocial")],
        [InlineKeyboardButton("❓ Maxsus savollar", callback_data="special_questions")]
    ]
    await query.edit_message_text("👋 Asosiy menyu:", reply_markup=InlineKeyboardMarkup(keyboard))

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(show_social, pattern="^showsocial$"))
    app.add_handler(CallbackQueryHandler(back_to_main, pattern="^backto_main$"))
    app.add_handler(CallbackQueryHandler(special_questions_menu, pattern="^special_questions$"))
    app.add_handler(CallbackQueryHandler(handle_question, pattern="^q_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_answer))
    
    print("🤖 Bot ishlamoqda...")
    app.run_polling()

if __name__ == '__main__':
    main()
  
