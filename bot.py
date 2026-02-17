import json
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
import os

# Берём TOKEN из переменной окружения, чтобы безопасно использовать на сервере
TOKEN = os.environ.get("TELEGRAM_TOKEN")  

def load_questions():
    with open("questions.json", "r", encoding="utf-8") as f:
        return json.load(f)

questions = load_questions()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_question(update, context)

async def send_question(update, context):
    question = random.choice(questions)
    context.user_data["current_question"] = question

    keyboard = [
        [
            InlineKeyboardButton("Vero", callback_data="vero"),
            InlineKeyboardButton("Falso", callback_data="falso"),
        ]
    ]

    text = f"{question['it']}\n\n{question['ru']}"
    reply_markup = InlineKeyboardMarkup(keyboard)

    if hasattr(update, "message") and update.message:
        await update.message.reply_text(text, reply_markup=reply_markup)
    else:
        await update.callback_query.message.reply_text(text, reply_markup=reply_markup)

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    question = context.user_data.get("current_question")

    if query.data == question["correct"]:
        await query.message.reply_text("✅ Правильно!")
    else:
        await query.message.reply_text("❌ Неправильно!")

    await send_question(update, context)

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button))

app.run_polling()
