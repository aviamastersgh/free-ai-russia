#!/usr/bin/env python3
"""Refreshes the free model list, checks that the service pages answer, rebuilds the tables in README.md.

    python3 scripts/update.py            network refresh + build
    python3 scripts/update.py --offline  only rebuild README.md from data/

No keys are used. When a source is unavailable or looks wrong, the previous data stays.
"""
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
MODELS = "https://openrouter.ai/api/v1/models"
WORLD = "https://raw.githubusercontent.com/mnfst/awesome-free-llm-apis/main/data.json"
UA = {"User-Agent": "Mozilla/5.0 (compatible; free-ai-russia; +https://github.com/aviamastersgh/free-ai-russia)"}
RU = {"yes": "Да", "local": "Да, на своём компьютере", "no": "Нет"}
CLOSED = {"Google Gemini", "Groq", "OpenRouter"}   # the official list or statement excludes Russia, see data/services.json


def load(name, default):
    try:
        return json.loads((DATA / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save(name, value):
    (DATA / name).write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.loads(r.read(20_000_000))


def clean(s, n=80):
    """Foreign text goes into a Markdown table: one line, no markup."""
    return re.sub(r"\s+", " ", re.sub(r"[|<>`\[\]\\]", "", str(s))).strip()[:n]


def free_models(payload):
    """Text models with a zero price. Aliases («~vendor/...-latest») repeat a real model and are skipped."""
    out = []
    for m in payload["data"]:
        a, p = m.get("architecture") or {}, m.get("pricing") or {}
        if m["id"].startswith("~") or not m["id"].endswith(":free") or "text" not in (a.get("output_modalities") or ["text"]):
            continue
        if float(p.get("prompt", 1)) or float(p.get("completion", 1)):
            continue
        out.append({"id": clean(m["id"]), "name": clean(re.sub(r"\s*\(free\)$", "", m.get("name", ""))), "context": int(m.get("context_length") or 0),
                    "input": sorted(x for x in a.get("input_modalities", []) if x in ("text", "image", "audio", "video"))})
    return sorted(out, key=lambda m: m["id"])


def world(payload):
    return sorted(({"name": clean(p["name"], 40), "url": p["url"], "api": clean(p.get("baseUrl", ""), 120), "models": len(p.get("models", []))}
                   for p in payload["providers"] if str(p.get("url", "")).startswith("https://")), key=lambda p: p["name"].lower())


def alive(url):
    """True – the site answers, even if it asks to sign in or refuses a robot. None – no answer this time."""
    try:
        return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25).status < 500
    except urllib.error.HTTPError as e:
        return e.code < 500 and e.code not in (404, 410)
    except OSError:
        return None


def refresh():
    for name, url, fn in (("free_models.json", MODELS, free_models), ("world.json", WORLD, world)):
        try:
            new = fn(get(url))
            if len(new) < 3:
                raise ValueError(f"only {len(new)} rows")
            save(name, new)
            print(f"{name}: {len(new)}")
        except Exception as e:   # a broken source must not erase good data
            print(f"{name}: kept the previous version ({type(e).__name__}: {e})")
    state = {s["name"]: alive(s["url"]) for s in load("services.json", {})["services"]}
    print(json.dumps(state, ensure_ascii=False))
    save("status.json", {"updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "answers": state})


def ctx(n):
    return f"{n / 1_000_000:.0f} млн" if n >= 1_000_000 else f"{n / 1000:.0f} тыс." if n else "–"


def tables():
    s, st = load("services.json", {})["services"], load("status.json", {"answers": {}})
    down = lambda x: "<br>⚠️ Сайт не ответил при последней проверке" if st["answers"].get(x["name"]) is False else ""
    row = lambda x: f"| [{x['name']}]({x['url']}){down(x)} | {x['free']} | {x['pay']} | {x['good']} |"
    head = "| Сервис | Бесплатно | Оплата | Для чего |\n|---|---|---|---|\n"
    names = {"text": "текст", "image": "картинки", "audio": "звук", "video": "видео"}
    free = load("free_models.json", [])
    return {
        "chat": head + "\n".join(row(x) for x in s if x["kind"] in ("chat", "local")),
        "api": head + "\n".join(row(x) for x in s if x["kind"] == "api"),
        "closed": "| Сервис | Почему | Источник |\n|---|---|---|\n" + "\n".join(f"| {x['name']} | {x['why']} | [открыть]({x['source']}) |" for x in s if x["kind"] == "closed"),
        "models": f"Сейчас в списке {len(free)}.\n\n| Модель | Код для API | Контекст, токенов | Понимает |\n|---|---|---|---|\n" + "\n".join(
            f"| {m['name']} | `{m['id']}` | {ctx(m['context'])} | {', '.join(names[i] for i in names if i in m['input'])} |" for m in free),
        "world": "| Сервис | Бесплатных моделей | Адрес API | Россия |\n|---|---|---|---|\n" + "\n".join(
            f"| [{p['name']}]({p['url']}) | {p['models']} | `{p['api']}` | {'Закрыто' if p['name'] in CLOSED else 'Не проверено'} |" for p in load("world.json", [])),
        "updated": (lambda v: f'<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badges/stats-dark.svg?v={v}"><img src="assets/badges/stats-light.svg?v={v}" alt="Сколько нейросетей работает в России и сколько моделей сейчас бесплатно" height="62"></picture></p>')(re.sub(r"\D", "", st.get("updated_at", ""))),
    }


# ---------------------------------------------------------------- pictures
# GitHub strips CSS from README, so the strip with numbers is an SVG file, one for each theme.

THEMES = {"light": ("#f6f8fa", "#d0d7de", "#1f2328", "#59636e"), "dark": ("#161b22", "#30363d", "#e6edf3", "#9198a1")}
FONT = "Segoe UI,Helvetica,Arial,sans-serif"


def strip(items, theme):
    bg, border, text, muted = THEMES[theme]
    col, h = 190, 62
    w = col * len(items)
    cells = "".join((f'<line x1="{i * col}" y1="14" x2="{i * col}" y2="{h - 14}" stroke="{border}"/>' if i else "")
                    + f'<text x="{i * col + col / 2}" y="30" text-anchor="middle" fill="{text}" font-size="17" font-weight="700">{escape(a)}</text>'
                    + f'<text x="{i * col + col / 2}" y="48" text-anchor="middle" fill="{muted}" font-size="11.5">{escape(b)}</text>' for i, (a, b) in enumerate(items))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(", ".join(a + " " + b for a, b in items))}" font-family="{FONT}">'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{bg}" stroke="{border}"/>{cells}</svg>\n')


def pictures():
    s = load("services.json", {})["services"]
    t = load("status.json", {}).get("updated_at", "")
    nums = [(str(sum(x["ru"] != "no" for x in s)), "работают в России"), (str(len(load("free_models.json", []))), "моделей сейчас бесплатно"),
            (str(len(load("world.json", []))), "бесплатных API в мире"), (f"{t[8:10]}.{t[5:7]} в {t[11:16]} UTC" if t else "–", "обновлено автоматически")]
    for theme in THEMES:
        (ROOT / "assets" / "badges" / f"stats-{theme}.svg").write_text(strip(nums, theme), encoding="utf-8")


def build(text):
    for key, body in tables().items():
        text, n = re.subn(rf"(<!-- {key}:start -->\n).*?(<!-- {key}:end -->)", lambda m: m[1] + body + "\n" + m[2], text, flags=re.S)
        if n != 1:
            raise SystemExit(f"README.md: the block {key} is found {n} times")
    return text


if __name__ == "__main__":
    if "--offline" not in sys.argv:
        refresh()
    pictures()
    p = ROOT / "README.md"
    p.write_text(build(p.read_text(encoding="utf-8")), encoding="utf-8")
