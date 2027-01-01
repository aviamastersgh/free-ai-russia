<!-- page: title=Чат по своим документам: RAG на Python и GigaChat API | desc=Как сделать бота, который отвечает по вашим файлам: эмбеддинги GigaChat, поиск нужных кусков и готовый код RAG на Python без базы данных. | short=Ответы по документам | group=Для разработчиков | n=16 | date=2027-01-01 -->
# Чат по своим документам: RAG на Python за один файл

RAG – это поиск плюс нейросеть. Программа находит в ваших файлах подходящие куски и отдаёт их модели вместе с вопросом. Поэтому ответ опирается на документ, а не на догадки.

## Как это устроено

1. Документ делится на куски.
2. Каждый кусок превращается в набор чисел – эмбеддинг.
3. Вопрос превращается в такие же числа.
4. Три самых близких куска уходят в запрос к модели.

## Код

Понадобится [ключ и сертификат GigaChat](gigachat-api.md). Положите текст в `docs.txt`, сохраните код как `rag.py`.

```python
import math
import os
from pathlib import Path

from gigachat import GigaChat


def pieces(text, size=900):
    out, part = [], ""
    for paragraph in text.split("\n\n"):
        if part and len(part) + len(paragraph) > size:
            out.append(part)
            part = ""
        part += paragraph.strip() + "\n"
    return out + [part] if part.strip() else out


def close(a, b):
    length = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / length


with GigaChat(
    credentials=os.environ["GIGACHAT_CREDENTIALS"],
    model="GigaChat-2",
    ca_bundle_file="Russian_Trusted_Root_CA.cer",
) as giga:
    parts = pieces(Path("docs.txt").read_text(encoding="utf-8"))
    vectors = [giga.embeddings([p]).data[0].embedding for p in parts]
    while question := input("Вопрос (Enter – выход): ").strip():
        wanted = giga.embeddings([question]).data[0].embedding
        best = sorted(zip(parts, vectors), key=lambda x: -close(x[1], wanted))[:3]
        context = "\n---\n".join(p for p, _ in best)
        answer = giga.chat.create(
            "Ответь только по тексту ниже. Если ответа в нём нет, так и скажи.\n\n"
            f"Текст:\n{context}\n\nВопрос: {question}"
        )
        print(answer.messages[0].content[0].text, "\n")
```

```bash
python rag.py
```

## Как улучшить ответы

| Проблема | Решение |
|---|---|
| Находит не тот кусок | Делите по заголовкам, а не по длине |
| Ответ обрывается на полуслове | Уменьшите `size` или возьмите четыре куска |
| Каждый запуск заново считает числа | Сохраните `vectors` в файл и загружайте |
| Документов тысячи | Возьмите векторную базу: Qdrant или pgvector |

Эмбеддинги тарифицируются отдельно от ответов. Сколько их бесплатно, смотрите в [тарифах для физлиц](https://developers.sber.ru/docs/ru/gigachat/tariffs/individual-tariffs).

## Вопросы и ответы

**Чем RAG лучше, чем вставить весь документ в чат?** Дешевле и точнее на больших текстах: модель получает три подходящих куска вместо сотни страниц.

**Можно ли читать PDF?** Да, сначала достаньте текст, например библиотекой `pypdf`. Скан нужно распознать.

**Можно ли сделать так же без облака?** Да. В Ollama есть модели для эмбеддингов, остальной код почти не изменится. Начните с [установки Ollama](local.md).

<p><a href="../README.md"><strong>← Все нейросети</strong></a></p>
