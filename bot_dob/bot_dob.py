import requests

WEBHOOK = "https://ваш-портал.bitrix24.ru/rest/1/ВАШ_КОД/"
HANDLER_URL = "https://ваш-сервер.ru/bot"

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
            "EMAIL": "bot@example.com",
        },
    }
    r = requests.post(WEBHOOK + "imbot.register", json=data)
    print(r.json())

register_bot()
