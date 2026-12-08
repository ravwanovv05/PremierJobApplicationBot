from aiogram import types, Router
from aiogram.filters import Command
from bot.buttons import inline

router = Router()

@router.message(Command(commands='form'))
async def googleformhn(message: types.Message): # noqa
    await message.answer('Please fill form', reply_markup=inline.googleform())