import requests

import requests

PORTAL = "https://b24.mospolytech.ru"
ACCESS_TOKEN = "ваш_oauth_access_token"
HANDLER_URL = "http://89.169.164.25:8003/bot"

def register_bot():
    data = {
        "CODE": "my_python_bot",
        "TYPE": "B",
        "EVENT_MESSAGE_ADD": f"{HANDLER_URL}/message",
        "EVENT_WELCOME_MESSAGE": f"{HANDLER_URL}/welcome",
        "EVENT_BOT_DELETE": f"{HANDLER_URL}/delete",
        "PROPERTIES": {
            "NAME": "Python Бот",
            "COLOR": "AZURE",
            "EMAIL": "bot@mospolytech.ru",
        },
        "auth": ACCESS_TOKEN,
    }
    r = requests.post(
        f"{PORTAL}/rest/imbot.register",
        json=data
    )
    print(r.json())

register_bot()
