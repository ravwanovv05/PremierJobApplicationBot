import json
from bot.locales.messages import messages

def get_translation(language: str, key: str):
    file_path = f'bot/locales/translations.json'

    with open(file_path, 'r', encoding='utf-8') as file:
        translation = json.load(file)

    return translation.get(key)[language]


