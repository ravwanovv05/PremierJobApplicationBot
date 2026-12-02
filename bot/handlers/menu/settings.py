import asyncio
from aiogram import types, Router
from aiogram.filters import Command
from bot.buttons import reply, inline
from database import users
from utils.translator import get_translation

router = Router()

@router.callback_query(lambda callback: callback.data.startswith('settings'))
async def settings_menu(callback: types.CallbackQuery):
    user_id = str(callback.from_user.id) # noqa
    lang = users.get_user_language(user_id)
    text = get_translation(lang, 'settings_menu')
    await callback.message.edit_text(text=text, reply_markup=inline.settings_menu(lang))

@router.callback_query(lambda callback: callback.data.startswith(('change_language', 'main_menu')))
async def change_user_language(callback: types.CallbackQuery):
    user_id = str(callback.from_user.id)
    language = users.get_user_language(user_id)
    if callback.data == 'change_language':
        await callback.message.edit_text(text='🇺🇿 Tilni tanlang/🇷🇺 Выберите язык', reply_markup=inline.choose_language('change'))
    else:
        await callback.message.edit_text(get_translation(language, 'home'), reply_markup=inline.menu(language))

@router.callback_query(lambda callback: callback.data.startswith('change_'))
async def confirm_language_hn(callback: types.CallbackQuery):
    user_id = str(callback.from_user.id)
    language = callback.data.replace('change_', '') # noqa
    users.change_user_language(user_id, language)
    inform_changing_lang_text = get_translation(language, 'inform_changing_lang')
    text = get_translation(language,'home')

    for _ in range(4):
        await callback.message.edit_text('⌛')
        await asyncio.sleep(0.5)

        await callback.message.edit_text('⏳')
        await asyncio.sleep(0.5)

    await callback.message.edit_text(inform_changing_lang_text)
    await asyncio.sleep(1)
    await callback.message.edit_text(text, reply_markup=inline.menu(language)) # noqa
