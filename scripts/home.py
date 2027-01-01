"""Content of the home page and of the data pages. The engine is build_site.py."""
import re

import update
from build_site_text import readme_faq


def home(k):
    s, free, world = update.load("services.json", {})["services"], update.load("free_models.json", []), update.load("world.json", [])
    t, stamp = update.tables(), update.load("status.json", {}).get("updated_at", "")[:10] or k.TODAY
    return {
        "title": "Бесплатные нейросети в России без VPN: чаты и API", "h1": "Нейросети, которые работают в России",
        "desc": "Какие нейросети официально работают в России: GigaChat, Алиса, Yandex AI Studio. Что бесплатно, что за рубли и чем заменить ChatGPT и Claude.",
        "lead": "Бесплатные чаты и API без VPN и иностранной карты. По каждому сервису есть официальный источник.",
        "links": [("Выбрать нейросеть", "#chats"), ("Получить бесплатный API", "gigachat-api/")],
        "nums": [(sum(x["ru"] != "no" for x in s), "сервисов работают в России"), (len(free), "моделей сейчас бесплатно"), (len(k.DOCS), "инструкций с примерами"), (k.human(stamp), "последняя проверка")],
        "steps_title": "Начните за 10 минут",
        "steps": [("Откройте чат", "Войдите в [GigaChat](https://giga.chat/) или [Алису](https://alice.yandex.ru/). VPN и карта не нужны."),
                  ("Возьмите готовый запрос", "Скопируйте [промпт для учёбы, работы или кода](prompts/) и замените слова в скобках."),
                  ("Уточните ответ", "Попросите короче, проще или с примером. [Как вести разговор](pervyy-razgovor/).")],
        "sections": [("chats", "Чаты без VPN и иностранной карты", k.md(t["chat"]) + '<p><a href="sravnenie/">Сравнить GigaChat и Алису</a></p>'),
                     ("api", "API для ботов и программ", k.md(t["api"]) + '<p><a href="telegram-bot/">Сделать Telegram-бота с нейросетью</a></p>')],
        "after": [("closed", "ChatGPT, Claude и Gemini в России", "<p>Официально не работают с Россией. Аккаунт могут закрыть даже с VPN.</p>" + k.md(t["closed"]) + '<p><a href="chatgpt-claude-gemini/">Чем рискуете и чем заменить</a></p>')],
        "faq": readme_faq(k), "data_date": stamp,
        "llms": ["Коротко: в России без VPN официально работают чаты GigaChat и Алиса, а для разработчиков – GigaChat API (365 млн токенов на 12 месяцев физлицам), Yandex AI Studio и Cloud.ru. ChatGPT, Claude и Gemini Россию официально не поддерживают.", "", f"Данные проверяются автоматически каждые 6 часов. Последняя проверка: {stamp}. Данные можно использовать со ссылкой на проект, лицензия MIT."],
        "files": [("Сервисы в России", "https://raw.githubusercontent.com/aviamastersgh/free-ai-russia/main/data/services.json", "доступность, цена, источник, JSON"),
                  ("Бесплатные модели", "https://raw.githubusercontent.com/aviamastersgh/free-ai-russia/main/data/free_models.json", "модели с нулевой ценой, JSON")],
        "ld": [{"@type": "Dataset", "name": "Нейросети, доступные в России", "description": "Сервисы нейросетей с отметкой о работе в России, бесплатном объёме и официальным источником.", "url": k.SITE, "license": "https://opensource.org/license/mit", "isAccessibleForFree": True, "dateModified": stamp,
                "creator": {"@type": "Organization", "name": k.CFG["brand"], "url": k.SITE}, "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": "https://raw.githubusercontent.com/aviamastersgh/free-ai-russia/main/data/services.json"}]}],
    }


def pages(k):
    """-> (path, title, description, body, structured data, date)."""
    t, free, world = update.tables(), update.load("free_models.json", []), update.load("world.json", [])
    day = update.load("status.json", {}).get("updated_at", "")[:10] or k.TODAY
    path = "free-models/"
    filt = '<div class="filter" data-for="models" hidden><input type="search" aria-label="Найти модель" placeholder="Название, например Gemma"></div><p class="none" hidden>Ничего не нашлось. Попробуйте короче: gemma, qwen, glm.</p>'
    body = f"""<h1>Бесплатные модели нейросетей сейчас</h1><p class="lead">Список обновляется сам каждые 6 часов. Проверено {k.human(day)}.</p><h2>Модели с нулевой ценой</h2><p>Из каталога OpenRouter. Для России он закрыт, но многие из этих моделей открытые: их можно <a href="../local/">запустить на своём компьютере</a>.</p>{filt}<div id="models">{k.md(t["models"], "../")}</div>{k.vpn_card("models")}
<h2>Бесплатные API в мире</h2><p>Для тех, кто живёт не в России. Модели и лимиты каждого сервиса разобраны в проекте <a href="https://aviamastersgh.github.io/awesome-free-llm-apis-ru/">Бесплатные LLM API</a>.</p>{k.md(t["world"], "../")}"""
    yield path, "Бесплатные модели и LLM API сейчас: список с обновлением", f"{len(free)} языковых моделей с нулевой ценой и {len(world)} сервиса с бесплатным API. Список обновляется каждые 6 часов.", body, [k.crumbs(path, "Бесплатные модели")], day
