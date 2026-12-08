from datetime import date
from html import escape
import json
from pathlib import Path
import re


# загружает игры и привязывает каждую к постоянному идентификатору
def load_games():
    path = Path(__file__).with_name("games.json")
    with path.open(encoding="utf-8") as file:
        games = json.load(file)

    catalog = {}
    for game in games:
        steam_id = game["steam_app_id"]
        game_id = str(steam_id) if steam_id is not None else game["local_id"]
        if game_id in catalog:
            raise ValueError("Повторяющийся идентификатор игры.")
        catalog[game_id] = game
    return catalog


# убирает различия в регистре, пробелах и знаках
def normalize_title(text):
    text = text.casefold().replace("ё", "е").replace("'", "").replace("’", "")
    text = re.sub(r"[\W_]+", " ", text)
    text = re.sub(r"(\d+)", r" \1 ", text)
    return " ".join(text.split())


# ищет по словам целиком, а при их отсутствии предлагает неполные совпадения
def search_games(catalog, text):
    query = normalize_title(text)
    if not query:
        return []

    exact_matches = []
    word_matches = []
    partial_matches = []
    for game_id, game in catalog.items():
        names = [game["title"], *game.get("aliases", [])]
        names = [normalize_title(name) for name in names]
        match = (game_id, game)

        if query in names:
            exact_matches.append(match)
        elif any(f" {query} " in f" {name} " for name in names):
            word_matches.append(match)
        elif any(f" {query}" in f" {name}" for name in names):
            partial_matches.append(match)

    return (exact_matches + word_matches) or partial_matches


# форматирует дату, год или сообщение для ещё не вышедшей игры
def format_release_date(game):
    release = game["release_date"]
    upcoming = game.get("upcoming", False)
    if release is None:
        return "Пока не объявлена" if upcoming else "Нет данных"

    if len(release) == 4 and release.isdecimal():
        date_text = f"{release} год"
    else:
        try:
            date_text = date.fromisoformat(release).strftime("%d.%m.%Y")
        except ValueError:
            return "Нет данных"

    return f"Запланирована на {date_text}" if upcoming else date_text


def format_game_card(game, reviews=None, show_reviews=True):
    title = f"<b>{escape(game['title'])}</b>"
    genre = escape(game["genre"])
    release = format_release_date(game)
    description = escape(game["description"])

    if show_reviews:
        if reviews is None:
            title += "\nОтзывы: нет данных"
        else:
            positive, total = reviews
            percent = round(positive * 100 / total)
            count = f"{total:,}".replace(",", " ")
            title += f" · {percent}% положительных отзывов в Steam ({count} всего)"

    return f"{title}\nЖанр: {genre}\nДата выхода: {release}\n\n{description}"
