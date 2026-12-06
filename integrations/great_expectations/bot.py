import os
import asyncio
from quality_checks import run_quality_checks
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to Urban Analytics Data Quality Bot!"
    )

def main():
    if not TOKEN:
        raise ValueError("Telegram token is missing")

    application = Application.builder().token(TOKEN).build()

    application.add_handler(
        CommandHandler("start", start)
    )

    application.add_handler(
        CommandHandler("check_quality", check_quality)
    )

    print("Bot is running...")

    application.run_polling()

async def check_quality(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.message.reply_text(
        "🔄 Running data quality checks..."
    )

    try:
        report = await asyncio.to_thread(run_quality_checks)

        await update.message.reply_text(report)

    except Exception as error:
        print(f"Validation error: {error}")

        await update.message.reply_text(
            "❌ Data quality validation failed."
        )

if __name__ == "__main__":
    main()