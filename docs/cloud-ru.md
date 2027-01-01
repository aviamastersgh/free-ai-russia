<!-- page: title=Cloud.ru Foundation Models: API открытых моделей за рубли | desc=Как подключить открытые модели через Cloud.ru: ключ, адрес API, пример на Python и чем сервис отличается от GigaChat и Yandex AI Studio. | short=Cloud.ru | group=Для разработчиков | n=25 | date=2027-01-01 -->
# Cloud.ru Foundation Models: открытые модели через один API

Сервис даёт доступ к открытым моделям в российском облаке. Оплата в рублях, формат запросов – как у OpenAI, поэтому код от другого сервиса подойдёт после замены адреса, ключа и имени модели.

## 1. Получите ключ

1. Зарегистрируйтесь на [cloud.ru](https://cloud.ru/products/evolution-foundation-models).
2. Откройте Evolution → AI Factory → Foundation Models.
3. Создайте сервисный аккаунт и API-ключ для него. Сохраните ключ сразу.
4. Выберите модель и скопируйте её точное имя.

## 2. Сделайте запрос

```bash
pip install openai
export CLOUDRU_API_KEY="ваш ключ"
export CLOUDRU_MODEL="имя модели из каталога"
```

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["CLOUDRU_API_KEY"],
    base_url="https://foundation-models.api.cloud.ru/v1",
)
answer = client.chat.completions.create(
    model=os.environ["CLOUDRU_MODEL"],
    messages=[{"role": "user", "content": "Придумай три названия для кофейни"}],
    max_tokens=300,
)
print(answer.choices[0].message.content)
```

Список моделей из программы: `for m in client.models.list(): print(m.id)`.

## Где хранятся данные

В каталоге есть два вида моделей: развёрнутые у самого Cloud.ru и внешние, от других компаний. Если важны персональные данные, выбирайте первые и проверьте отметку в карточке модели.

## Что выбрать

| Нужно | Возьмите |
|---|---|
| Бесплатно для учёбы и бота | [GigaChat API](gigachat-api.md) |
| Модели Яндекса и открытые | [Yandex AI Studio](yandex-ai-studio.md) |
| Большой выбор открытых моделей | Cloud.ru |
| Данные не должны уходить | [Свой компьютер](local.md) |

## Вопросы и ответы

**Есть ли бесплатный тариф?** Постоянного бесплатного объёма мы не нашли. Бывают акции, смотрите страницу сервиса.

**Подойдёт ли для Cline и других помощников?** Да, выберите OpenAI Compatible и вставьте адрес, ключ и имя модели. [Настройка VS Code](vs-code.md).

**Как не потратить лишнего?** Ставьте `max_tokens`, проверяйте код на одном запросе и включите уведомления о расходах.

<p><a href="../README.md"><strong>← Все нейросети</strong></a></p>
