import json


file_path = 'database/users.json'

def save_user(user_id: int, language):
    # read existing data
    with open(file_path, 'r', encoding='utf-8') as file:
        users = json.load(file)

    # add or update user
    users[str(user_id)] = {
        'language': language,
    }

    # save updated data
    with open(file_path, 'w', encoding='utf-8') as file:
        json.dump(users, file, indent=4, ensure_ascii=False)

def get_user_language(user_id: str):
    with open(file_path, 'r', encoding='utf-8') as file:
        users = json.load(file)

    return users[user_id]['language']

def change_user_language(user_id: str, language: str):
    with open(file_path, 'r', encoding='utf-8') as file:
        users = json.load(file)

    users[user_id]['language'] = language
    with open(file_path, 'w', encoding='utf-8') as file:
        json.dump(users, file, indent=4, ensure_ascii=False)

