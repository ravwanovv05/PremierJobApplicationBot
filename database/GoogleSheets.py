import gspread
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CREDENTIALS_FILE = BASE_DIR / 'credentials' / 'ServiceAccount.json'

gc = gspread.service_account(
    filename=str(CREDENTIALS_FILE)
)


workbookID = '1fSivwZ9mCO4uEjqDk3noKq4eGz44kDk1uuPYa62AJlw'
workbook = gc.open_by_key(workbookID)
worksheet = workbook.worksheet('Vacancies')

print('Google Sheets connected successfully!')


def get_data_from_worksheet(title: str):
    return workbook.worksheet(title).get_all_records()


