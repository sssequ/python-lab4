import os
from pathlib import Path

from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode
from telegram.error import InvalidToken, NetworkError
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, MessageHandler, filters

from catalog import format_game_card, load_games, search_games
from steam_reviews import get_reviews


SEARCH_LIMIT = 8
GAME_PREFIX = "game:"


# отвечает на команду начала работы
async def start(update, _context):
    if update.effective_message is not None:
        await update.effective_message.reply_text(
            "Привет! Напишите название игры, и я найду её в каталоге."
        )


# показывает найденные игры кнопками под сообщением
async def show_search_results(update, context):
    message = update.effective_message
    if message is None or message.text is None:
        return

    games = context.bot_data["games"]
    matches = search_games(games, message.text)
    if not matches:
        await message.reply_text("Игра не найдена. Попробуйте другое название.")
        return

    buttons = [
        [InlineKeyboardButton(game["title"], callback_data=f"{GAME_PREFIX}{game_id}")]
        for game_id, game in matches[:SEARCH_LIMIT]
    ]
    text = "Выберите игру."
    if len(matches) > SEARCH_LIMIT:
        text = f"Показаны первые {SEARCH_LIMIT} вариантов. При необходимости уточните название."

    await message.reply_text(text, reply_markup=InlineKeyboardMarkup(buttons))


# заменяет список вариантов карточкой выбранной игры
async def show_game(update, context):
    query = update.callback_query
    await query.answer()
    game_id = query.data.removeprefix(GAME_PREFIX)
    game = context.bot_data["games"].get(game_id)
    if game is None:
        await query.edit_message_text("Этой игры больше нет в каталоге. Введите название заново.")
        return

    reviews = await get_reviews(game["steam_app_id"])
    await query.edit_message_text(format_game_card(game, reviews), parse_mode=ParseMode.HTML)


async def show_bot_name(application):
    print(f"бот подключён: @{application.bot.username}", flush=True)


# показывает вид ошибки без текста ответа telegram
async def show_error(_update, context):
    print(f"ошибка telegram: {type(context.error).__name__}", flush=True)


def create_application(token, games):
    application = Application.builder().token(token).post_init(show_bot_name).build()
    application.bot_data["games"] = games
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, show_search_results))
    application.add_handler(CallbackQueryHandler(show_game, pattern=f"^{GAME_PREFIX}"))
    application.add_error_handler(show_error)
    return application


def main():
    load_dotenv(Path(__file__).with_name(".env"))
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        print("укажи TELEGRAM_BOT_TOKEN в файле .env")
        return 1

    try:
        games = load_games()
    except (OSError, KeyError, TypeError, ValueError):
        print("Не удалось прочитать каталог игр.")
        return 1

    try:
        create_application(token, games).run_polling()
    except InvalidToken:
        print("telegram не принял токен из .env")
        return 1
    except NetworkError:
        print("не удалось подключиться к telegram")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
