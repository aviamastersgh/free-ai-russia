<!-- page: title=Telegram-бот с нейросетью на Python: бесплатно, готовый код | desc=Как сделать Telegram-бота с нейросетью на Python через бесплатный GigaChat API: ключи, готовый файл bot.py, запуск и частые ошибки. | short=Telegram-бот | group=Для разработчиков | n=15 | date=2027-01-01 -->
# Telegram-бот с нейросетью на Python: бесплатно через GigaChat API

Соберём бота, который отвечает на сообщения с помощью нейросети. Понадобятся Python 3.11 или новее и полчаса времени. VPN для запросов к GigaChat не нужен.

## 1. Получите два ключа

1. **Ключ Telegram.** Откройте [@BotFather](https://t.me/BotFather), отправьте `/newbot`, придумайте имя и скопируйте токен.
2. **Ключ GigaChat.** Инструкция здесь: [GigaChat API: ключ и сертификат](gigachat-api.md).

Оба ключа – это пароли. Не вставляйте их в код и не показывайте на снимках экрана.

## 2. Поставьте библиотеки

```bash
pip install aiogram gigachat
```

## 3. Сохраните файл `bot.py`

```python
import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from gigachat import GigaChat

dp = Dispatcher()
one_at_a_time = asyncio.Lock()  # на бесплатном тарифе запросы идут по одному


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer("Привет! Напишите вопрос.")


@dp.message(F.text)
async def answer(message: Message, giga: GigaChat):
    await message.bot.send_chat_action(message.chat.id, "typing")
    try:
        async with one_at_a_time:
            reply = await giga.achat.create(message.text)
        text = reply.messages[0].content[0].text
    except Exception as error:
        print("Ошибка GigaChat:", error)
        text = "Не получилось ответить. Попробуйте через минуту."
    await message.answer(text[:4096])  # предел Telegram для одного сообщения


async def main():
    async with GigaChat(
        credentials=os.environ["GIGACHAT_CREDENTIALS"],
        model="GigaChat-2",
        ca_bundle_file="Russian_Trusted_Root_CA.cer",
    ) as giga:
        await dp.start_polling(Bot(os.environ["BOT_TOKEN"]), giga=giga)


asyncio.run(main())
```

## 4. Запустите

Linux и macOS:

```bash
export BOT_TOKEN="токен от BotFather"
export GIGACHAT_CREDENTIALS="ключ GigaChat"
python3 bot.py
```

Windows, PowerShell:

```powershell
$env:BOT_TOKEN = "токен от BotFather"
$env:GIGACHAT_CREDENTIALS = "ключ GigaChat"
python bot.py
```

Бот работает, пока открыта программа. Чтобы он отвечал круглосуточно, запустите его на сервере.

## Если бот молчит

| Что видно | Что сделать |
|---|---|
| `TelegramUnauthorizedError` | Токен Telegram скопирован не целиком |
| `TelegramNetworkError` | С этого компьютера не открывается Telegram API: проверьте сеть |
| `TelegramConflictError` | Бот уже запущен в другом окне или на сервере |
| «Ошибка GigaChat» и `401` | Проверьте ключ GigaChat |
| «Ошибка GigaChat» и `CERTIFICATE_VERIFY_FAILED` | Сертификат лежит не рядом с `bot.py` |

## Что добавить дальше

- **Роль.** Поставьте перед вопросом указание: «Ты помощник магазина цветов. Отвечай коротко».
- **Память.** Сейчас бот видит только последнее сообщение. Для разговора храните несколько прошлых реплик и отправляйте их вместе.
- **Лимит на человека.** Если бот открыт всем, ограничьте число вопросов в день: бесплатные токены общие.

<p><a href="../README.md"><strong>← Все нейросети</strong></a></p>
