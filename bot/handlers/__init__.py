from aiogram import Router
from bot.handlers import start
from bot.handlers.menu import settings, vacancies, main_menu

router = Router()

router.include_routers(
    start.router,
    settings.router,
    vacancies.router,
    main_menu.router
)