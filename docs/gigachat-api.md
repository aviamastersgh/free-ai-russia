# GigaChat API бесплатно: ключ и первый запрос на Python

Физлицу дают **365 млн токенов на 12 месяцев**: хватит на бота, учебный проект и долгие опыты. Карта для этого не нужна, но запросы идут по одному, в один поток.

| Модель | Бесплатно на год | Имя в запросе |
|---|---|---|
| Lite | 250 млн токенов | `GigaChat-2` |
| Ultra | 50 млн | `GigaChat-3-Ultra` |
| Pro | 40 млн | `GigaChat-2-Pro` |
| Max | 25 млн | `GigaChat-2-Max` |

Источник: [тарифы Сбера для физлиц](https://developers.sber.ru/docs/ru/gigachat/tariffs/individual-tariffs), проверено 1 января 2027 года. Оплату для новых клиентов Сбер перевёл на платформу cloud.ru, поэтому условия посмотрите при регистрации.

## 1. Получите ключ

1. Войдите в [личный кабинет](https://developers.sber.ru/studio/) по Сбер ID.
2. Создайте проект GigaChat API для физлица.
3. Внутри проекта откройте «Настройки API».
4. Нажмите «Получить ключ» и сразу сохраните его в надёжном месте.

Ключ – это пароль. Не вставляйте его в код, который выкладываете в интернет.

## 2. Поставьте сертификат и библиотеку

Сервер GigaChat использует сертификат Минцифры. Скачайте корневой сертификат с [Госуслуг](https://www.gosuslugi.ru/crt) (Russian Trusted Root CA) и положите рядом с программой. Библиотека нужна версии 0.2 или новее.

```bash
pip install gigachat
```

## 3. Сделайте запрос

```python
import os
from gigachat import GigaChat

with GigaChat(
    credentials=os.environ["GIGACHAT_CREDENTIALS"],
    model="GigaChat-2",
    ca_bundle_file="Russian_Trusted_Root_CA.cer",
) as giga:
    answer = giga.chat.create("Придумай три названия для кофейни")
    print(answer.messages[0].content[0].text)
```

## 4. Показывайте ответ по мере готовности

Длинный ответ удобнее выводить сразу, а не ждать целиком. Замените две последние строки:

```python
    for part in giga.chat.stream("Расскажи, как выбрать велосипед"):
        if part.messages and part.messages[0].content:
            print(part.messages[0].content[0].text or "", end="", flush=True)
```

Полный список моделей, доступных вашему ключу, покажет `giga.get_models()`.

Готовый пример с этим ключом: [Telegram-бот с нейросетью](telegram-bot.md).

## Если не работает

| Ошибка | Что сделать |
|---|---|
| `CERTIFICATE_VERIFY_FAILED` | Проверьте путь к сертификату в `ca_bundle_file` |
| `401` | Ключ скопирован не целиком или создан в другом проекте |
| `402` | Закончились бесплатные токены этой модели: возьмите другую |
| `429` | Второй запрос ушёл раньше, чем закончился первый: шлите по одному |

<p><a href="../README.md"><strong>← Все нейросети</strong></a></p>
