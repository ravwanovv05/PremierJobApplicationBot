from aiogram import Router, types, F
from aiogram.enums import passport_element_error_type
from aiogram.types import InlineQuery, InlineQueryResultArticle, InputTextMessageContent
from bot.buttons.inline import view_vacancies_bt
from database.users import get_user_language
from database.GoogleSheets import get_data_from_worksheet

router = Router()

vacancies = get_data_from_worksheet('Vacancies')


@router.inline_query(lambda inline_query: inline_query.query.lower().startswith('#vacancies'))
async def vacancy_inline_query(inline_query: InlineQuery):
    query = inline_query.query
    user_id = str(inline_query.from_user.id)
    user_lang = get_user_language(user_id)
    results = []
    print(user_lang)

    if query == '#vacancies':
        for vacancy in vacancies:
            title = vacancy["TitleRu"] if user_lang == 'lang_ru' else vacancy["TitleUz"]
            description = vacancy["DescriptionRu"] if user_lang == 'lang_ru' else vacancy["DescriptionUz"]

            results.append(
                InlineQueryResultArticle(
                    id=vacancy["VacancyID"],
                    title=title,
                    description=description,
                    input_message_content=InputTextMessageContent(
                        message_text=(
                            f"💼 {title}\n"
                            f"📝 {description}"
                        )
                    )
                )
            )
    await inline_query.answer(
        results=results,
        cache_time=0,
        is_personal=True,
    )

@router.message(lambda message: message.text in ('📋 Vakansiyalar', '📋 Вакансии'))
async def vacancy_list(message: types.Message):
    await message.delete()
    await message.answer('Click button', reply_markup=view_vacancies_bt())
