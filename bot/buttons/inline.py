from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from utils.translator import get_translation


def choose_language(type: str = 'choose'): # noqa
    buttons = [
        [
            InlineKeyboardButton(text='🇺🇿 Özbekça', callback_data=f'{type}_lang_uz'),
            InlineKeyboardButton(text='🇷🇺 Русский', callback_data=f'{type}_lang_ru'),
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def googleform(): # noqa
    button = [
        [
            InlineKeyboardButton(
                text='GoogleForm',
                web_app=WebAppInfo(url='https://docs.google.com/forms/d/e/1FAIpQLSexNpRiX-nt4zPGmK5D0HdiM3EGGF21DdWSn89h8q6C3rJsFw/viewform?usp=header')
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=button)

def menu(language):
    my_applications = get_translation(language, 'my_applications')
    settings = get_translation(language, 'settings')
    vacancies = get_translation(language, 'vacancies')
    buttons = [
        [
            InlineKeyboardButton(text=my_applications, callback_data='my_applications'),
            InlineKeyboardButton(text=settings, callback_data='settings'),
        ],
        [
            InlineKeyboardButton(text=vacancies, switch_inline_query_current_chat='#vacancies'),
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def settings_menu(language):
    change_lang = get_translation(language, 'change_language')
    support = get_translation(language, 'support')
    buttons = [
        [
            InlineKeyboardButton(text=change_lang, callback_data='change_language'),
            InlineKeyboardButton(text=support, callback_data='support'),
        ],
        [
            InlineKeyboardButton(text='↩️', callback_data='main_menu'),
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)
