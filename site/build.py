#!/usr/bin/env python3
"""
Сборка сайта EQLBM.CLUB.

Запуск:  python3 build.py

Читает data/site.yml и все файлы из data/rooms/,
раскладывает их по шаблонам из templates/
и складывает готовые страницы в dist/.

Ничего в data/ не меняет. Папку dist/ каждый раз пересоздаёт.
"""

import shutil
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("Нужен PyYAML. Установи командой:  pip install pyyaml")

try:
    from jinja2 import Environment, FileSystemLoader
except ImportError:
    sys.exit("Нужен Jinja2. Установи командой:  pip install jinja2")

ROOT = Path(__file__).parent
DIST = ROOT / "dist"

def load(path):
    with open(path, encoding="utf-8") as f:
        try:
            return yaml.safe_load(f)
        except yaml.YAMLError as e:
            mark = getattr(e, "problem_mark", None)
            where = f", строка {mark.line + 1}" if mark else ""
            sys.exit(
                f"\nОшибка в файле {path.name}{where}.\n\n"
                "Чаще всего причина одна: в тексте есть двоеточие или кавычки,\n"
                "и строку нужно взять в кавычки целиком. Было:\n"
                "    text: Открытая часть: разборы\n"
                "Надо:\n"
                '    text: "Открытая часть: разборы"\n'
            )


def norm_tone(room):
    """YAML читает yes/no как True/False. Возвращаем их обратно в слова,
    чтобы в файлах можно было писать и yes, и "yes" — работать будет одинаково."""
    for v in room.get("verdict") or []:
        t = v.get("tone")
        if t is True:
            v["tone"] = "yes"
        elif t is False:
            v["tone"] = "no"
        elif t is None:
            v["tone"] = "yes"
    return room


def main():
    site = load(ROOT / "data" / "site.yml")
    links = load(ROOT / "data" / "links.yml")
    home = load(ROOT / "data" / "home.yml")
    club = load(ROOT / "data" / "club.yml")
    css = (ROOT / "assets" / "style.css").read_text(encoding="utf-8")
    link_map = links.get("rooms") or {}

    room_files = sorted((ROOT / "data" / "rooms").glob("*.yml"))
    if not room_files:
        sys.exit("В data/rooms/ нет ни одного файла.")

    env = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        trim_blocks=True,
        lstrip_blocks=True,
        extensions=["jinja2.ext.loopcontrols"],
    )
    room_tpl = env.get_template("room.html")
    rooms_tpl = env.get_template("rooms.html")
    home_tpl = env.get_template("home.html")
    club_tpl = env.get_template("club.html")
    nf_tpl = env.get_template("404.html")

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()

    shutil.copytree(ROOT / "assets", DIST / "assets")

    built = []
    cards = []
    for f in room_files:
        room = norm_tone(load(f))
        slug = room["slug"]

        entry = link_map.get(slug)
        if not entry or not entry.get("url"):
            sys.exit(
                f"Для рума «{slug}» нет ссылки в data/links.yml.\n"
                f"Добавь туда блок:\n\n  {slug}:\n    url: <партнёрская ссылка>\n    code: <промокод или пусто>"
            )
        room["ref_url"] = entry["url"]
        room["promo_code"] = entry.get("code") or None

        # Страница рума
        out = DIST / "rooms" / slug
        out.mkdir(parents=True)
        (out / "index.html").write_text(
            room_tpl.render(
                css=css,
                og_title=f"{room['name']} — условия и регистрация",
                og_desc=room["intro"],
                og_path=f"/rooms/{slug}/",
                site=site,
                room=room,
                go_url=f"{site['domain']}{site['go_prefix']}/{slug}",
                link_is_placeholder=not entry.get("checked"),
            ),
            encoding="utf-8",
        )

        # Редирект /go/<slug> на партнёрскую ссылку
        go = DIST / "go" / slug
        go.mkdir(parents=True)
        (go / "index.html").write_text(
            '<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8">'
            f'<meta http-equiv="refresh" content="0; url={room["ref_url"]}">'
            '<meta name="robots" content="noindex">'
            f'<title>{room["name"]}</title></head>'
            f'<body><a href="{room["ref_url"]}">Продолжить</a></body></html>',
            encoding="utf-8",
        )

        r = dict(room)
        tr = next((v for v in room["verdict"] if str(v["label"]).startswith("Трекер")), None)
        r["tracker_tone"] = tr["tone"] if tr else "yes"
        r["tracker_value"] = tr["value"] if tr else ""
        cards.append(r)

        built.append(slug)

    cards.sort(key=lambda r: r.get("order", 999))
    (DIST / "rooms" / "index.html").write_text(
        rooms_tpl.render(css=css, og_title="Румы — EQLBM.CLUB",
                         og_desc="Условия румов без прикрас: где разрешены трекеры, откуда легко выходят деньги и что нужно сделать до первого вывода.",
                         og_path="/rooms/", site=site, rooms=cards), encoding="utf-8"
    )

    (DIST / "index.html").write_text(
        home_tpl.render(css=css, og_title=f"{site['brand']} — {site['thesis']}",
                        og_desc=home["hero"]["sub"], og_path="/",
                        site=site, home=home, rooms=cards), encoding="utf-8"
    )

    (DIST / "club").mkdir(parents=True)
    (DIST / "club" / "index.html").write_text(
        club_tpl.render(css=css, og_title="Клуб — EQLBM.CLUB",
                        og_desc=club["hero"]["sub"], og_path="/club/",
                        site=site, club=club), encoding="utf-8"
    )

    (DIST / "404.html").write_text(
        nf_tpl.render(css=css, site=site), encoding="utf-8"
    )

    if site.get("cname"):
        (DIST / "CNAME").write_text(site["cname"] + "\n", encoding="utf-8")
    # чтобы GitHub Pages не прогонял файлы через Jekyll
    (DIST / ".nojekyll").write_text("", encoding="utf-8")

    print(f"Собрано страниц: {len(built)} + список румов + главная + клуб + 404")
    for s in built:
        print(f"  /rooms/{s}/   →   /go/{s}/")
    ok = [k for k, v in link_map.items() if (v or {}).get("checked")]
    if len(ok) < len(link_map):
        pend = sorted(set(link_map) - set(ok))
        print(f"\nСсылки подтверждены: {len(ok)} из {len(link_map)}")
        print("Ждут подтверждения: " + ", ".join(pend))

        print("Впиши ссылку и поставь checked с датой, когда подтвердишь её.")


if __name__ == "__main__":
    main()
