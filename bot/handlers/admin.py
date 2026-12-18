import os
import asyncio
import logging
from aiogram import Router, types
from aiogram.filters import Command
from database.googleDocs import generate_questionnaires
from dotenv import load_dotenv

load_dotenv()

router = Router()

@router.message(Command('generate'))
async def generateQuestionnaires(message: types.Message): # noqa
    user_id = message.from_user.id
    admins = list(map(int, os.getenv("ADMINS").split(",")))
    if user_id in admins:
        status_message = await message.answer(
            "⏳ Generating candidate questionnaires...\n"
            "Please wait."
        )

        try:

            # Run synchronous Google API function
            # without blocking the Telegram event loop
            document_url = await asyncio.to_thread(
                generate_questionnaires
            )

            if document_url:

                await status_message.edit_text(
                    "✅ <b>Questionnaires generated successfully!</b>\n\n"
                    f'📄 <a href="{document_url}">Open Google Docs</a>',
                    parse_mode="HTML"
                )

            else:

                await status_message.edit_text(
                    "ℹ️ No candidates found in Google Sheets."
                )

        except Exception:

            logging.exception(
                "Error generating candidate questionnaires"
            )

            await status_message.edit_text(
                "❌ An error occurred while generating questionnaires.\n"
                "Check the bot logs for details."
            )

