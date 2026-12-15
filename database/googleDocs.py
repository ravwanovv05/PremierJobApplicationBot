from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

from database.googleSheets import CREDENTIALS_FILE, get_data_from_worksheet



# ============================================================
# CONFIGURATION
# ============================================================

DOCUMENT_ID = "1nXrSlnBxxUvv9wxeqFnmxuVYL-sqeZ1a7ZSev1EIFs4"

SCOPES = [
    "https://www.googleapis.com/auth/documents"
]

FONT = "Arial"


# ============================================================
# GOOGLE DOCS CONNECTION
# ============================================================

def get_docs_service():

    credentials = Credentials.from_service_account_file(
        str(CREDENTIALS_FILE),
        scopes=SCOPES
    )

    return build(
        "docs",
        "v1",
        credentials=credentials
    )


# ============================================================
# DOCUMENT HELPERS
# ============================================================

def get_document(service):

    return service.documents().get(
        documentId=DOCUMENT_ID
    ).execute()


def get_document_end_index(service):

    document = get_document(service)

    return document["body"]["content"][-1]["endIndex"]


def extract_text(elements):

    result = []

    for element in elements:

        if "paragraph" in element:

            for item in element["paragraph"]["elements"]:

                if "textRun" in item:
                    result.append(item["textRun"]["content"])

        elif "table" in element:

            for row in element["table"]["tableRows"]:

                for cell in row["tableCells"]:

                    result.append(
                        extract_text(cell.get("content", []))
                    )

    return "".join(result)


def get_all_document_text(service):

    document = get_document(service)

    return extract_text(document["body"]["content"])


# ============================================================
# CANDIDATE DATA
# ============================================================

def get_value(candidate, column):

    value = candidate.get(column, "")

    if value is None:
        return ""

    return str(value).strip()


def build_candidate_rows(candidate):

    return [

        (
            "Ф.И.Ш. (тўлиқ)",
            get_value(candidate, "Ф.И.Ш. (тўлиқ)")
        ),

        (
            "Туғилган санаси",
            get_value(candidate, "Туғилган санаси")
        ),

        (
            "Фуқаролиги",
            get_value(candidate, "Фуқаролиги")
        ),

        (
            "Шахсни тасдиқловчи ҳужжат серияси ва рақами",
            get_value(
                candidate,
                "Шахсни тасдиқловчи ҳужжат серияси ва рақами."
            )
        ),

        (
            "Яшаш манзили",
            get_value(candidate, "Яшаш манзили")
        ),

        (
            "Доимий рўйхатдан ўтган манзили",
            get_value(candidate, "Доимий рўйхатдан ўтган манзили")
        ),

        (
            "Оилавий ҳолати",
            get_value(candidate, "Оилавий ҳолати")
        ),

        (
            "Ҳарбий мажбуриятга муносабати",
            get_value(candidate, "Ҳарбий мажбуриятга муносабати")
        ),

        (
            "Мобил телефон",
            get_value(candidate, "Мобил телефон")
        ),

        (
            "E-mail",
            get_value(candidate, "E-mail")
        ),

        (
            "Сиз жиноий ёки маъмурий жавобгарликка тортилганмисиз?",
            get_value(
                candidate,
                "Сиз жиноий ёки маъмурий жавобгарликка тортилганмисиз?"
            )
        ),

        (
            "Маълумот даражаси",
            get_value(candidate, "Маълумот даражаси")
        ),

        (
            "Иш фаолияти (2025–2026)",
            (
                get_value(candidate, "Иш фаолияти (2025-2026)")
                or get_value(candidate, "Иш фаолияти (2025–2026)")
            )
        ),

        (
            "Timestamp",
            get_value(candidate, "Timestamp")
        )

    ]


# ============================================================
# INSERT CANDIDATE HEADING
# ============================================================

def insert_candidate_heading(service, candidate, number):

    full_name = (
        get_value(candidate, "Ф.И.Ш. (тўлиқ)")
        or f"Candidate {number}"
    )

    timestamp = get_value(candidate, "Timestamp")

    heading = (
        f"PREMIER | CANDIDATE QUESTIONNAIRE №{number}\n"
        f"{full_name}\n"
        f"ID: {timestamp}\n"
    )

    document = get_document(service)

    end_index = document["body"]["content"][-1]["endIndex"] - 1

    title_length = len(
        f"PREMIER | CANDIDATE QUESTIONNAIRE №{number}"
    )

    name_start = end_index + title_length + 1
    name_end = name_start + len(full_name)

    requests = [

        {
            "insertText": {
                "location": {
                    "index": end_index
                },
                "text": heading
            }
        },

        {
            "updateParagraphStyle": {
                "range": {
                    "startIndex": end_index,
                    "endIndex": end_index + title_length
                },
                "paragraphStyle": {
                    "pageBreakBefore": True,
                    "spaceAbove": {
                        "magnitude": 12,
                        "unit": "PT"
                    },
                    "spaceBelow": {
                        "magnitude": 8,
                        "unit": "PT"
                    }
                },
                "fields": "pageBreakBefore,spaceAbove,spaceBelow"
            }
        },

        {
            "updateTextStyle": {
                "range": {
                    "startIndex": end_index,
                    "endIndex": end_index + title_length
                },
                "textStyle": {
                    "bold": True,
                    "fontSize": {
                        "magnitude": 16,
                        "unit": "PT"
                    },
                    "weightedFontFamily": {
                        "fontFamily": FONT
                    }
                },
                "fields": "bold,fontSize,weightedFontFamily"
            }
        },

        {
            "updateTextStyle": {
                "range": {
                    "startIndex": name_start,
                    "endIndex": name_end
                },
                "textStyle": {
                    "bold": True,
                    "fontSize": {
                        "magnitude": 12,
                        "unit": "PT"
                    },
                    "weightedFontFamily": {
                        "fontFamily": FONT
                    }
                },
                "fields": "bold,fontSize,weightedFontFamily"
            }
        }

    ]

    service.documents().batchUpdate(
        documentId=DOCUMENT_ID,
        body={"requests": requests}
    ).execute()


# ============================================================
# INSERT CANDIDATE TABLE
# ============================================================

def insert_candidate_table(service, candidate):

    rows = build_candidate_rows(candidate)

    number_of_rows = len(rows)

    # Insert an empty table at the end of the document
    end_index = get_document_end_index(service) - 1

    service.documents().batchUpdate(
        documentId=DOCUMENT_ID,
        body={
            "requests": [
                {
                    "insertTable": {
                        "rows": number_of_rows,
                        "columns": 2,
                        "location": {
                            "index": end_index
                        }
                    }
                }
            ]
        }
    ).execute()

    # Get the updated document
    document = get_document(service)

    # Find the newly inserted table
    table_element = None

    for element in reversed(document["body"]["content"]):

        if "table" in element:
            table_element = element
            break

    if table_element is None:
        raise RuntimeError("The candidate table was not found.")

    table = table_element["table"]

    # Prepare all text insertions
    insertions = []

    for row_index, (label, value) in enumerate(rows):

        cells = table["tableRows"][row_index]["tableCells"]

        label_cell = cells[0]
        value_cell = cells[1]

        label_paragraph = next(
            item for item in label_cell["content"]
            if "paragraph" in item
        )

        value_paragraph = next(
            item for item in value_cell["content"]
            if "paragraph" in item
        )

        # IMPORTANT:
        # Use paragraph.startIndex, NOT startIndex + 1.
        # The paragraph's final index is occupied by its newline.

        label_index = label_paragraph["startIndex"]
        value_index = value_paragraph["startIndex"]

        insertions.append((label_index, label))
        insertions.append((value_index, value or "—"))

    # Insert from highest index to lowest index.
    # This prevents earlier insertions from shifting later positions.

    insertions.sort(
        key=lambda item: item[0],
        reverse=True
    )

    requests = []

    for index, text in insertions:

        requests.append({
            "insertText": {
                "location": {
                    "index": index
                },
                "text": text
            }
        })

    service.documents().batchUpdate(
        documentId=DOCUMENT_ID,
        body={
            "requests": requests
        }
    ).execute()

    # Format the newly inserted table
    format_candidate_table(service, table_element["startIndex"])


# ============================================================
# FORMAT CANDIDATE TABLE
# ============================================================

def format_candidate_table(service, table_start_index):

    document = get_document(service)

    table_element = None

    for element in document["body"]["content"]:

        if (
            "table" in element
            and element["startIndex"] == table_start_index
        ):
            table_element = element
            break

    if table_element is None:
        raise RuntimeError("Could not locate the candidate table for formatting.")

    table = table_element["table"]

    number_of_rows = len(table["tableRows"])

    requests = []

    # General cell padding
    requests.append({

        "updateTableCellStyle": {

            "tableRange": {
                "tableCellLocation": {
                    "tableStartLocation": {
                        "index": table_start_index
                    },
                    "rowIndex": 0,
                    "columnIndex": 0
                },
                "rowSpan": number_of_rows,
                "columnSpan": 2
            },

            "tableCellStyle": {

                "paddingTop": {
                    "magnitude": 6,
                    "unit": "PT"
                },

                "paddingBottom": {
                    "magnitude": 6,
                    "unit": "PT"
                },

                "paddingLeft": {
                    "magnitude": 8,
                    "unit": "PT"
                },

                "paddingRight": {
                    "magnitude": 8,
                    "unit": "PT"
                }

            },

            "fields": (
                "paddingTop,paddingBottom,"
                "paddingLeft,paddingRight"
            )

        }

    })

    # Style each row
    for row_index, row in enumerate(table["tableRows"]):

        label_cell = row["tableCells"][0]

        # Light grey label background
        requests.append({

            "updateTableCellStyle": {

                "tableRange": {
                    "tableCellLocation": {
                        "tableStartLocation": {
                            "index": table_start_index
                        },
                        "rowIndex": row_index,
                        "columnIndex": 0
                    },
                    "rowSpan": 1,
                    "columnSpan": 1
                },

                "tableCellStyle": {

                    "backgroundColor": {
                        "color": {
                            "rgbColor": {
                                "red": 0.93,
                                "green": 0.94,
                                "blue": 0.95
                            }
                        }
                    }

                },

                "fields": "backgroundColor"

            }

        })

        # Label text
        for content in label_cell.get("content", []):

            if "paragraph" not in content:
                continue

            start = content["startIndex"]
            end = content["endIndex"] - 1

            if end > start:

                requests.append({

                    "updateTextStyle": {

                        "range": {
                            "startIndex": start,
                            "endIndex": end
                        },

                        "textStyle": {
                            "bold": True,
                            "fontSize": {
                                "magnitude": 9,
                                "unit": "PT"
                            },
                            "weightedFontFamily": {
                                "fontFamily": FONT
                            }
                        },

                        "fields": (
                            "bold,fontSize,weightedFontFamily"
                        )

                    }

                })

        # Candidate answer text
        value_cell = row["tableCells"][1]

        for content in value_cell.get("content", []):

            if "paragraph" not in content:
                continue

            start = content["startIndex"]
            end = content["endIndex"] - 1

            if end > start:

                requests.append({

                    "updateTextStyle": {

                        "range": {
                            "startIndex": start,
                            "endIndex": end
                        },

                        "textStyle": {
                            "fontSize": {
                                "magnitude": 9,
                                "unit": "PT"
                            },
                            "weightedFontFamily": {
                                "fontFamily": FONT
                            }
                        },

                        "fields": (
                            "fontSize,weightedFontFamily"
                        )

                    }

                })

    if requests:

        service.documents().batchUpdate(
            documentId=DOCUMENT_ID,
            body={
                "requests": requests
            }
        ).execute()


# ============================================================
# GENERATE QUESTIONNAIRES
# ============================================================

def generate_questionnaires():

    service = get_docs_service()

    print("Google Docs connected successfully!")

    # Get candidates from Google Sheets
    candidates = get_data_from_worksheet("Responses")

    if not candidates:

        print("No candidates found.")

        return None

    # Read existing Google Docs content
    existing_text = get_all_document_text(service)

    # Find new candidates
    new_candidates = []

    for candidate in candidates:

        timestamp = get_value(candidate, "Timestamp")

        if not timestamp:

            print("Skipping candidate with missing Timestamp.")

            continue

        if timestamp not in existing_text:

            new_candidates.append(candidate)

    if not new_candidates:

        print("No new candidates to add.")

        return (
            f"https://docs.google.com/document/d/{DOCUMENT_ID}/edit"
        )

    print(f"Found {len(new_candidates)} new candidate(s).")

    # Determine the next candidate number
    existing_count = existing_text.count(
        "PREMIER | CANDIDATE QUESTIONNAIRE №"
    )

    next_number = existing_count + 1

    # Add new candidates
    for candidate in new_candidates:

        print(f"Adding candidate {next_number}...")

        # Heading first
        insert_candidate_heading(
            service,
            candidate,
            next_number
        )

        # Table immediately after heading
        insert_candidate_table(
            service,
            candidate
        )

        print(f"Candidate {next_number} added successfully.")

        next_number += 1

    print("All questionnaires added successfully!")

    return (
        f"https://docs.google.com/document/d/{DOCUMENT_ID}/edit"
    )
