from aiogram import Router, types
from aiogram.types import InlineQuery, InlineQueryResultArticle, InputTextMessageContent, InlineKeyboardMarkup
from html import escape

from aiogram.utils.web_app import parse_webapp_init_data

from database.users import get_user_language
from utils.translator import get_translation
from database.GoogleSheets import get_data_from_worksheet
from bot.buttons import inline


router = Router()


# @router.inline_query(lambda inline_query: inline_query.query.lower().startswith('#vacancies'))
# async def vacancy_inline_query(inline_query: InlineQuery):
#     vacancies = get_data_from_worksheet('Vacancies')
#     query = inline_query.query
#     user_id = str(inline_query.from_user.id)
#     user_lang = get_user_language(user_id)
#     results = []
#
#     if query == '#vacancies':
#         for vacancy in vacancies:
#             title = vacancy["TitleRu"] if user_lang == 'lang_ru' else vacancy["TitleUz"]
#             description = f"{vacancy["DescriptionRu"] if user_lang == 'lang_ru' else vacancy["DescriptionUz"]}"
#
#             results.append(
#                 InlineQueryResultArticle(
#                     id=vacancy["VacancyID"],
#                     title=title,
#                     description=description,
#                     input_message_content=InputTextMessageContent(
#                         message_text=(
#                             f"💼 {title}\n"
#                             f"📝 {description}"
#                         )
#                     )
#                 )
#             )
#     await inline_query.answer(
#         results=results,
#         cache_time=0,
#         is_personal=True,
#     )


@router.inline_query(lambda inline_query: inline_query.query.lower().startswith('#vacancies'))
async def vacancy_inline_query(inline_query: InlineQuery):

    vacancies = get_data_from_worksheet('Vacancies')

    query = inline_query.query.lower()
    search_query = query.replace('#vacancies', '').strip()

    user_id = str(inline_query.from_user.id)
    user_lang = get_user_language(user_id)

    results = []

    for vacancy in vacancies:

        # Show only active vacancies
        if str(vacancy.get("IsActive", "")).strip().lower() not in (
            "true", "yes", "1", "active"
        ):
            continue

        title = (
            vacancy["TitleRu"]
            if user_lang == 'lang_ru'
            else vacancy["TitleUz"]
        )

        description = (
            vacancy["DescriptionRu"]
            if user_lang == 'lang_ru'
            else vacancy["DescriptionUz"]
        )

        requirements = (
            vacancy["RequirementsRu"]
            if user_lang == 'lang_ru'
            else vacancy["RequirementsUz"]
        )

        salary = vacancy.get("Salary", "")
        location = vacancy.get("Location", "")
        employment = vacancy.get("EmploymentType", "")

        # Search by vacancy title
        if search_query and search_query not in title.lower():
            continue

        # Escape Google Sheets text for HTML
        title = escape(title)
        description = escape(description)
        requirements = escape(requirements)

        salary = escape(str(salary))
        location = escape(str(location))
        employment = escape(str(employment))

        results.append(
            InlineQueryResultArticle(
                id=str(vacancy["VacancyID"]),
                title=f"💼 {title}",
                description=(
                    f"📍 {location} | "
                    f"💰 {salary} | "
                    f"🕒 {employment}"
                ),
                input_message_content=InputTextMessageContent(
                    message_text=f'VacancyID_{vacancy["VacancyID"]}',
                )
            )
        )

    await inline_query.answer(
        results=results[:50],
        cache_time=0,
        is_personal=True
    )

@router.message(lambda message: message.text.startswith('VacancyID'))
async def fill_google_form(message: types.Message):
    user_id = str(message.from_user.id)
    user_lang = get_user_language(user_id)
    vacancy_id = message.text.split('_')[1]
    vacancies = get_data_from_worksheet('Vacancies')
    active_vacancies = next(filter(
        lambda v: (
            v['VacancyID'] == vacancy_id
            and v['IsActive'] == 'yes'
        ),
        vacancies
    ), None)
    title = active_vacancies['TitleRu'] if user_lang == 'lang_ru' else active_vacancies['TitleUz']
    description = active_vacancies['DescriptionRu'] if user_lang == 'lang_ru' else active_vacancies['DescriptionUz']
    requirements = active_vacancies['RequirementsRu'] if user_lang == 'lang_ru' else active_vacancies['RequirementsUz']
    salary = active_vacancies['Salary']
    location = active_vacancies['Location']
    message_text = (
        f"💼 <b>{title}</b>\n\n"
        f"📝 <b>{'Описание' if user_lang == 'lang_ru' else 'Tavsif'}:</b>\n"
        f"{description or 'Не указано' if user_lang == 'lang_ru' else description or 'Ko‘rsatilmagan'}\n\n"
        f"📌 <b>{'Требования' if user_lang == 'lang_ru' else 'Talablar'}:</b>\n"
        f"{requirements or 'Не указано' if user_lang == 'lang_ru' else requirements or 'Ko‘rsatilmagan'}\n\n"
        f"💰 <b>{'Зарплата' if user_lang == 'lang_ru' else 'Maosh'}:</b> {salary or '—'}\n"
        f"📍 <b>{'Местоположение' if user_lang == 'lang_ru' else 'Manzil'}:</b> {location or '—'}"
    )
    await message.delete()
    await message.answer(message_text, parse_mode='HTML', reply_markup=inline.googleform())
