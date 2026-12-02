from aiogram import types, Bot, Router
from database.users import save_user
from utils.translator import get_translation
from bot.buttons.reply import menubtn

router = Router()

@router.callback_query(lambda callback: callback.data.startswith('choose_'))
async def mainmenuhn(callback: types.CallbackQuery, bot: Bot): # noqa
    lang = callback.data.replace('choose_', '') # noqa
    user = callback.from_user
    save_user(user.id, lang)
    await callback.message.delete() # noqa
    await bot.send_message(user.id, text=get_translation(lang, 'menu_instruction'), reply_markup=menubtn(lang))







