from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from utils.translator import get_translation


def menubtn(language): # noqa
    vacancies = get_translation(language, 'vacancies')
    settings = get_translation(language, 'settings')
    keyboard = [
        [
            KeyboardButton(text=vacancies),
            KeyboardButton(text=settings)
        ]
    ]

    markup = ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True, one_time_keyboard=True) # noqa
    return markup


def settings_menu(language):
    change_lang = get_translation(language, 'change_language')
    home = get_translation(language, 'home')
    keyboard = [
        [
            KeyboardButton(text=change_lang),
            KeyboardButton(text=home)
        ]
    ]

    markup = ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True, one_time_keyboard=True)
    return markup
