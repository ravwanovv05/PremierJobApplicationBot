import json
from aiogram import Router, types
from aiogram.filters import Command
from bot.buttons.inline import choose_language
from utils.translator import get_translation
from database.users import get_user_language
from bot.buttons.reply import menubtn
from bot.buttons.inline import menu

router = Router()

@router.message(Command('start'))
@router.message(lambda message: message.text in ("🏠 Bosh sahifa","🏠 На главную"))
async def start(message: types.Message):
    user_id = str(message.from_user.id) # noqa
    file_path = 'database/users.json'

    with open(file_path) as f:
        users = json.load(f)

    if users.get(user_id):
        language = users.get(user_id)['language']
        text = get_translation(language=language, key='home')
        await message.delete()
        await message.answer(text, reply_markup=menu(language))
    else:
        await message.answer('🇺🇿 Tilni tanlang/🇷🇺 Выберите язык', reply_markup=choose_language())

