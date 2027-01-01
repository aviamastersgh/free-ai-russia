#!/usr/bin/env python3
"""Builds the small site (_site/) from README data and docs/: pip install markdown==3.7 && python3 scripts/build_site.py"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import update  # noqa: E402

OUT, SITE = ROOT / "_site", "https://aviamastersgh.github.io/free-ai-russia/"
GH, VPN = "https://github.com/aviamastersgh/free-ai-russia", "https://aviamastersgh.github.io/vpn-free-russia/go/ai-site/"
E = html.escape
MARK = (ROOT / "assets" / "logo" / "mark.svg").read_text(encoding="utf-8").strip()
# path, source, title, description, menu name
DOCS = [
    ("gigachat-api/", "gigachat-api.md", "GigaChat API бесплатно: как получить ключ и сделать запрос на Python", "Как бесплатно подключить GigaChat API: 365 млн токенов на год для физлиц, где взять ключ и сертификат, пример на Python и что делать с ошибками.", "GigaChat API"),
    ("chatgpt-claude-gemini/", "chatgpt-claude-gemini.md", "ChatGPT, Claude и Gemini в России: работают ли и чем заменить", "Можно ли пользоваться ChatGPT, Claude и Gemini из России, чем рискует аккаунт с VPN и какие нейросети работают официально.", "ChatGPT и Claude"),
    ("telegram-bot/", "telegram-bot.md", "Telegram-бот с нейросетью на Python: бесплатно, готовый код", "Как сделать Telegram-бота с нейросетью на Python через бесплатный GigaChat API: ключи, готовый файл bot.py, запуск и частые ошибки.", ""),
    ("yandex-ai-studio/", "yandex-ai-studio.md", "Yandex AI Studio: ключ API и запрос на Python", "Как получить API-ключ Yandex AI Studio и отправить первый запрос на Python через библиотеку OpenAI. Оплата в рублях.", ""),
    ("vs-code/", "vs-code.md", "Нейросеть в VS Code бесплатно: Cline, Ollama и Yandex AI Studio", "Как подключить нейросеть к VS Code: бесплатная модель на своём компьютере через Cline и Ollama или большие модели за рубли.", ""),
    ("prompts/", "prompts.md", "Промпты на русском: готовые запросы для учёбы, работы и кода", "Готовые промпты для нейросети на русском языке: учёба, письма, встречи, код. Шаблоны для копирования и что делать со слабым ответом.", "Промпты"),
    ("slovar/", "slovar.md", "Словарь нейросетей: что такое токен, контекст, промпт и API", "Токен, контекст, промпт, API, температура, квантование и другие слова про нейросети. Простые объяснения в одной таблице.", ""),
    ("local/", "local.md", "Нейросеть на своём компьютере: бесплатно и без интернета", "Как запустить нейросеть на своём компьютере через LM Studio или Ollama: сколько нужно памяти и какую модель выбрать.", "Свой компьютер"),
]
CSS = """@font-face{font-family:O;font-weight:400;src:url(FONTonest-cyrillic-400-normal.woff2);unicode-range:U+0400-04FF;font-display:swap}@font-face{font-family:O;font-weight:400;src:url(FONTonest-latin-400-normal.woff2);unicode-range:U+0000-00FF,U+2000-20CF;font-display:swap}
@font-face{font-family:O;font-weight:800;src:url(FONTonest-cyrillic-800-normal.woff2);unicode-range:U+0400-04FF;font-display:swap}@font-face{font-family:O;font-weight:800;src:url(FONTonest-latin-800-normal.woff2);unicode-range:U+0000-00FF,U+2000-20CF;font-display:swap}
:root{--bg:#fff;--soft:#f1f7f4;--text:#10241d;--mut:#52655d;--line:#d6e2dc;--acc:#0a7d58;--inv:#fff;color-scheme:light}@media(prefers-color-scheme:dark){:root{--bg:#0d1512;--soft:#15211c;--text:#e6f0eb;--mut:#9bb0a6;--line:#27372f;--acc:#4cd3a4;--inv:#06130d;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:400 17px/1.6 O,system-ui,sans-serif}a{color:var(--acc);text-underline-offset:3px}a:focus-visible,summary:focus-visible{outline:3px solid var(--acc);outline-offset:3px;border-radius:4px}
.w{max-width:960px;margin:0 auto;padding:0 20px}header .w{display:flex;gap:8px 26px;flex-wrap:wrap;align-items:center;padding-top:16px;padding-bottom:16px}header{border-bottom:1px solid var(--line)}header a{color:var(--text);text-decoration:none;font-size:16px}header a:hover{color:var(--acc)}.logo{display:flex;gap:10px;align-items:center;font-weight:800;margin-right:auto}.logo svg{width:32px;height:32px}
h1{font-weight:800;font-size:clamp(33px,5.6vw,56px);line-height:1.06;letter-spacing:-.025em;margin:52px 0 16px;max-width:17em;text-wrap:balance}h2{font-weight:800;font-size:clamp(25px,3.4vw,33px);line-height:1.2;letter-spacing:-.015em;margin:56px 0 14px}h3{font-weight:800;font-size:20px;margin:30px 0 8px}
.lead{font-size:20px;color:var(--mut);max-width:38em;margin:0 0 26px}.go{display:flex;flex-wrap:wrap;gap:10px 34px;margin:0 0 10px;padding:0;list-style:none}.go a{font-weight:800;font-size:21px}
.nums{display:flex;flex-wrap:wrap;gap:12px 40px;margin:34px 0 0;color:var(--mut);font-size:15px}.nums b{display:block;color:var(--text);font-size:27px;line-height:1.2}
.t{overflow-x:auto;margin:0 0 18px}table{border-collapse:collapse;width:100%;font-size:16px}th{text-align:left;color:var(--mut);font-weight:400;font-size:14.500px}td,th{padding:12px 16px 12px 0;border-bottom:1px solid var(--line);vertical-align:top}td:first-child{font-weight:800;min-width:9em}td code{font-size:13.500px;word-break:break-all}
code{overflow-wrap:anywhere;background:var(--soft);border-radius:6px;padding:2px 6px;font-size:.88em}pre{background:var(--soft);border-radius:12px;padding:18px;overflow-x:auto;line-height:1.5}pre code{overflow-wrap:normal;background:none;padding:0;font-size:14.500px}
.list{padding-left:20px}.list li{margin:8px 0}article h3 a{font-size:21px}article{max-width:44em}article .t{max-width:none}
details{border-bottom:1px solid var(--line)}summary{cursor:pointer;font-weight:800;padding:16px 0;font-size:18px}details p{margin:0 0 18px;max-width:42em}footer{border-top:1px solid var(--line);margin-top:72px;color:var(--mut);font-size:15px}footer .w{padding-top:26px;padding-bottom:40px;display:flex;flex-wrap:wrap;gap:8px 24px}@media(max-width:600px){header .w{flex-wrap:nowrap;overflow-x:auto;white-space:nowrap;gap:22px}h1{margin-top:34px}.lead{font-size:18px}}"""


def md(text, up):
    text = re.sub(r'<p><a href="\.\./README\.md">.*?</p>', "", text)
    for path, src, *_ in DOCS:
        text = text.replace(f"(docs/{src})", f"({up}{path})").replace(f"({src})", f"({up}{path})")
    out = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    return out.replace("<table>", '<div class="t"><table>').replace("</table>", "</table></div>").replace("vpn-free-russia/go/ai-doc/", "vpn-free-russia/go/ai-site/")


def page(path, title, desc, body, ld):
    up = "../" * path.count("/")
    menu = "".join(f'<a href="{up}{p}">{E(n)}</a>' for p, *_, n in DOCS if n)
    return f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{SITE}{path}"><link rel="icon" href="{up}mark.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}og.png"><meta property="og:locale" content="ru_RU"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False).replace("</", "<\\/")}</script><style>{CSS.replace("FONT", up + "fonts/")}</style></head><body>
<header><div class="w"><a class="logo" href="{up or './'}">{MARK}free-ai-russia</a>{menu}<a href="{GH}">GitHub</a></div></header>
<main class="w">{body}</main>
<footer><div class="w"><a href="{GH}">Исходные данные на GitHub</a><a href="{GH}/issues">Сообщить об ошибке</a><a href="https://aviamastersgh.github.io/vpn-free-russia/">Бесплатный VPN</a><a href="https://github.com/aviamastersgh/awesome-free-llm-apis-ru">Бесплатные LLM API</a><span>Ссылка на стабильный VPN партнёрская</span></div></footer></body></html>"""


def write(path, text):
    f = OUT / path / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text, encoding="utf-8")


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    shutil.copytree(ROOT / "site" / "fonts", OUT / "fonts")
    shutil.copy(ROOT / "assets" / "logo" / "mark.svg", OUT)
    shutil.copy(ROOT / "assets" / "og.png", OUT)
    (OUT / ".nojekyll").touch()
    t, st = update.tables(), update.load("status.json", {}).get("updated_at", "")
    s, free, world = update.load("services.json", {})["services"], update.load("free_models.json", []), update.load("world.json", [])
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    faq = re.findall(r"^\*\*(.+?\?)\*\* (.+)$", readme.split("## ❓ FAQ")[1].split("\n---")[0], re.M)
    plain = lambda x: re.sub(r"[`*]|\[([^\]]+)\]\([^)]+\)", lambda m: m[1] or "", x)
    day = f"{st[8:10]}.{st[5:7]}.{st[:4]}" if st else ""
    body = f"""<h1>Нейросети, которые работают в России</h1><p class="lead">Бесплатные чаты и API без VPN и иностранной карты. По каждому сервису есть официальный источник.</p>
<ul class="go"><li><a href="#chats">Выбрать нейросеть</a></li><li><a href="gigachat-api/">Бесплатный API для своего бота</a></li><li><a href="{VPN}" rel="noopener sponsored">Нужен стабильный VPN для YouTube и зарубежных сайтов?</a></li></ul>
<div class="nums"><div><b>{sum(x["ru"] != "no" for x in s)}</b>работают в России</div><div><b>{len(free)}</b>моделей сейчас бесплатно</div><div><b>{day}</b>проверено</div></div>
<h2 id="chats">Чаты</h2>{md(t["chat"], "")}<h2 id="api">API для программ и ботов</h2>{md(t["api"], "")}<p><a href="gigachat-api/">Первый запрос к GigaChat API на Python</a></p>
<h2 id="guides">Инструкции</h2><ul class="list">{"".join(f"<li><a href={chr(34)}{d[0]}{chr(34)}>{E(d[2].split(chr(58))[0])}</a></li>" for d in DOCS)}</ul><p><a href="free-models/">Какие модели сейчас раздают бесплатно</a></p><h2 id="closed">ChatGPT, Claude и Gemini</h2><p>Официально не работают с Россией.</p>{md(t["closed"], "")}<p><a href="chatgpt-claude-gemini/">Чем рискуете и чем заменить</a></p>
<h2 id="faq">Вопросы</h2>{"".join(f"<details><summary>{E(q)}</summary>{md(a, '')}</details>" for q, a in faq)}"""
    ld = [{"@type": "WebSite", "name": "free-ai-russia", "url": SITE, "inLanguage": "ru"}, {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in faq]}]
    write("", page("", "Бесплатные нейросети в России без VPN: чаты и API", "Какие нейросети официально работают в России: GigaChat, Алиса, Yandex AI Studio. Что бесплатно, что за рубли и чем заменить ChatGPT и Claude.", body, ld))
    crumbs = lambda path, n: {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Главная", "item": SITE}, {"@type": "ListItem", "position": 2, "name": n, "item": SITE + path}]}
    for path, src, title, desc, name in DOCS:
        write(path, page(path, title, desc, f'<article>{md((ROOT / "docs" / src).read_text(encoding="utf-8"), "../")}</article>', [{"@type": "TechArticle", "headline": title, "description": desc, "url": SITE + path, "inLanguage": "ru"}, crumbs(path, name or title.split(":")[0])]))
    path = "free-models/"
    body = f"""<h1>Бесплатные модели и API нейросетей</h1><p class="lead">Список обновляется сам каждые 6 часов. Проверено {day}.</p><h2>Модели с нулевой ценой</h2><p>Из каталога OpenRouter. Для России он закрыт, но многие из этих моделей открытые: их можно <a href="../local/">запустить у себя</a>.</p>{md(t["models"], "../")}
<h2>Бесплатные API в мире</h2><p>Для тех, кто живёт не в России. Данные: <a href="https://github.com/mnfst/awesome-free-llm-apis">awesome-free-llm-apis</a>, лицензия CC0.</p>{md(t["world"], "../")}"""
    write(path, page(path, "Бесплатные модели и LLM API сейчас: список с обновлением", f"{len(free)} языковых моделей с нулевой ценой и {len(world)} сервиса с бесплатным API. Список обновляется каждые 6 часов.", body, [crumbs(path, "Бесплатные модели")]))
    urls = ["", *(d[0] for d in DOCS), path]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}{u}</loc></url>" for u in urls) + "</urlset>\n", encoding="utf-8")
    for f in OUT.rglob("*.html"):   # a broken inner link stops the deploy
        for link in re.findall(r'href="([^"#]+)', f.read_text(encoding="utf-8")):
            if "://" not in link and not link.startswith("mailto:"):
                x = (f.parent / link).resolve()
                if not (x / "index.html" if x.is_dir() else x).is_file():
                    raise SystemExit(f"{f.relative_to(OUT)}: broken link {link}")
    print("pages:", len(urls))


if __name__ == "__main__":
    main()
