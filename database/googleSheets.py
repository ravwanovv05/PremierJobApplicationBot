import gspread
import time

from pathlib import Path
from gspread.exceptions import APIError


BASE_DIR = Path(__file__).resolve().parent.parent

CREDENTIALS_FILE = (
    BASE_DIR / 'credentials' / 'ServiceAccount.json'
)

gc = gspread.service_account(
    filename=str(CREDENTIALS_FILE)
)

workbookID = '1iwo6-TnwDJlzXI6VhlRWkkBnfhOX1pYtcbUuiThQtwE'

print('Google Sheets client initialized!')


def get_workbook():

    max_attempts = 5

    for attempt in range(max_attempts):

        try:
            return gc.open_by_key(workbookID)

        except APIError as error:

            status_code = error.response.status_code

            if status_code not in [429, 500, 502, 503, 504]:
                raise

            if attempt == max_attempts - 1:
                raise

            wait_time = 2 ** (attempt + 1)

            print(
                f'Google Sheets unavailable. '
                f'Retrying in {wait_time} seconds...'
            )

            time.sleep(wait_time)


def get_data_from_worksheet(title: str):

    workbook = get_workbook()

    worksheet = workbook.worksheet(title)

    return worksheet.get_all_records()


def add_processed_candidate(timestamp):

    workbook = get_workbook()

    worksheet = workbook.worksheet("Processed")

    worksheet.append_row(
        [timestamp],
        value_input_option="RAW"
    )

def get_or_create_worksheet(title):

    workbook = get_workbook()

    try:
        return workbook.worksheet(title)

    except gspread.exceptions.WorksheetNotFound:

        worksheet = workbook.add_worksheet(
            title=title,
            rows=1000,
            cols=1
        )

        worksheet.update(
            range_name="A1",
            values=[["Timestamp"]]
        )

        print(f"Created worksheet: {title}")

        return worksheet