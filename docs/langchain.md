<!-- page: title=LangChain и GigaChat: первый агент с инструментами на Python | desc=Как подключить GigaChat к LangChain: установка langchain-gigachat, простой запрос, инструмент со своей функцией и частые ошибки. | short=LangChain | group=Для разработчиков | n=18 | date=2027-01-01 -->
# LangChain и GigaChat: запрос и свой инструмент

LangChain нужен, когда программа сложнее одного вопроса: модель сама решает, вызвать ли вашу функцию, и использует результат. Для простого бота хватит [библиотеки gigachat](gigachat-api.md).

## Установка

```bash
pip install -U langchain-gigachat
export GIGACHAT_CREDENTIALS="ваш ключ"
export GIGACHAT_MODEL="GigaChat-2"
export GIGACHAT_CA_BUNDLE_FILE="Russian_Trusted_Root_CA.cer"
```

Нужен Python 3.10 или новее. В Windows PowerShell пишите `$env:ИМЯ = "..."`.

## Первый запрос

```python
from langchain_gigachat import GigaChat

llm = GigaChat()
print(llm.invoke("Назови три причины высыпаться").content)
```

## Дайте модели инструмент

```python
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_gigachat import GigaChat


@tool
def order_status(number: str) -> str:
    """Возвращает статус заказа по его номеру."""
    return {"1024": "в пути, приедет завтра"}.get(number, "заказ не найден")


llm = GigaChat().bind_tools([order_status])
messages = [HumanMessage("Где мой заказ 1024?")]
reply = llm.invoke(messages)
messages.append(reply)
for call in reply.tool_calls:
    messages.append(order_status.invoke(call))
print(llm.invoke(messages).content if reply.tool_calls else reply.content)
```

Модель не запускает функцию сама: она называет имя и параметры, а выполняет ваш код. Поэтому проверяйте параметры, как данные от незнакомого человека.

## Частые ошибки

| Что видно | Что проверить |
|---|---|
| Модель не вызывает инструмент | Описание в тройных кавычках: что делает и когда нужен |
| `ModelNotSpecifiedError` | Переменная `GIGACHAT_MODEL` |
| Ошибка сертификата | Путь в `GIGACHAT_CA_BUNDLE_FILE` |
| `429` | У физлиц один поток: не запускайте запросы одновременно |

## Вопросы и ответы

**LangChain или LangGraph?** Для цепочки из нескольких шагов хватит LangChain. LangGraph берут, когда есть ветвления, повторы и нужно сохранять состояние.

**Это бесплатно?** Библиотека открытая. Токены считаются по тарифу GigaChat, каждый вызов инструмента – это ещё один запрос.

**Можно ли дать модели доступ к файлам и почте?** Технически да, но начните с чтения. Любое удаление или отправку подтверждайте вручную.

<p><a href="../README.md"><strong>← Все нейросети</strong></a></p>
