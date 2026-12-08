import json
from pathlib import Path


SETTINGS_PATH = Path(__file__).with_name("settings.json")


# при первом запуске файла с настройками ещё нет
def read_settings():
    try:
        with SETTINGS_PATH.open(encoding="utf-8") as file:
            settings = json.load(file)
    except FileNotFoundError:
        return {}

    if not isinstance(settings, dict):
        raise ValueError("Ожидался словарь настроек.")
    return settings


def get_show_review_count(user_id):
    try:
        settings = read_settings().get(str(user_id), {})
    except (OSError, ValueError):
        return False

    return isinstance(settings, dict) and settings.get("show_review_count") is True


# записывает выбор пользователя через временный файл
def save_show_review_count(user_id, enabled):
    settings = read_settings()
    user_settings = settings.setdefault(str(user_id), {})
    if not isinstance(user_settings, dict):
        raise ValueError("Ожидался словарь настроек пользователя.")
    user_settings["show_review_count"] = enabled

    temporary = SETTINGS_PATH.with_suffix(".json.tmp")
    try:
        temporary.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
        temporary.replace(SETTINGS_PATH)
    finally:
        temporary.unlink(missing_ok=True)
