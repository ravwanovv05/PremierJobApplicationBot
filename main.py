import sys
import asyncio
import logging
from dispatcher import dp, bot
from bot.handlers import router

async def main():
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    dp.include_router(router)

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close() 


if __name__ == '__main__':
    asyncio.run(main())
