import os
from pathlib import Path

from dotenv import load_dotenv
from telegram.error import InvalidToken, NetworkError
from telegram.ext import Application, CommandHandler


# отвечает на команду начала работы
async def start(update, _context):
    if update.effective_message is not None:
        await update.effective_message.reply_text(
            "Привет! Я бот с каталогом компьютерных игр."
        )


async def show_bot_name(application):
    print(f"бот подключён: @{application.bot.username}", flush=True)


# показывает вид ошибки без текста ответа telegram
async def show_error(_update, context):
    print(f"ошибка telegram: {type(context.error).__name__}", flush=True)


def create_application(token):
    application = Application.builder().token(token).post_init(show_bot_name).build()
    application.add_handler(CommandHandler("start", start))
    application.add_error_handler(show_error)
    return application


def main():
    load_dotenv(Path(__file__).with_name(".env"))
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        print("укажи TELEGRAM_BOT_TOKEN в файле .env")
        return 1

    try:
        create_application(token).run_polling()
    except InvalidToken:
        print("telegram не принял токен из .env")
        return 1
    except NetworkError:
        print("не удалось подключиться к telegram")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
