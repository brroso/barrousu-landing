"""Gera o site estático em dist/.

Uso:  python build.py
      python -m http.server -d dist     (para ver em http://localhost:8000)
"""

import html
import json
import os
import re
import shutil
import urllib.request
from pathlib import Path

import markdown

import config

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
DIST = ROOT / "dist"
esc = html.escape


# ---------- conteúdo ----------

def read_markdown(path: Path) -> dict:
    """Lê um .md com cabeçalho opcional:
    ---
    title: Título
    date: 2026-12-13
    draft: true
    ---
    """
    text = path.read_text(encoding="utf-8")
    meta, body = {}, text
    if text.startswith("---"):
        _, front, body = text.split("---", 2)
        for line in front.strip().splitlines():
            key, _, value = line.partition(":")
            meta[key.strip().lower()] = value.strip()
    meta.setdefault("title", path.stem.replace("-", " "))
    meta.setdefault("date", "")
    meta["slug"] = path.stem
    meta["html"] = markdown.markdown(body, extensions=["fenced_code", "tables"])
    return meta


def load_section(name: str) -> list[dict]:
    folder = CONTENT / name
    posts = [read_markdown(p) for p in folder.glob("*.md")] if folder.exists() else []
    posts = [p for p in posts if p.get("draft", "").lower() != "true"]
    return sorted(posts, key=lambda p: p["date"], reverse=True)


def fetch_itch_games() -> list[dict]:
    key = os.environ.get("ITCH_API_KEY")
    if not key:
        return config.GAMES_FALLBACK
    try:
        req = urllib.request.Request(
            f"https://itch.io/api/1/{key}/my-games",
            headers={"User-Agent": "static-site-builder"},
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.load(resp)
        return [
            {
                "title": g.get("title", ""),
                "url": g.get("url", ""),
                "cover": g.get("cover_url") or "",
                "text": g.get("short_text") or "",
            }
            for g in data.get("games", [])
            if g.get("published", True)
        ]
    except Exception as e:  # build não deve quebrar se o itch estiver fora
        print(f"[aviso] não consegui buscar jogos do itch.io: {e}")
        return config.GAMES_FALLBACK


# ---------- HTML ----------

def layout(title: str, body: str) -> str:
    full_title = f"{title} · {config.SITE_NAME}" if title else config.SITE_NAME
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<link rel="stylesheet" href="/style.css">
</head>
<body>
<header>
  <a class="logo" href="/">{esc(config.SITE_NAME)}</a>
  <nav><a href="/blog/">blog</a><a href="/gamedev/">gamedev</a><a href="/music/">music</a></nav>
</header>
<main>
{body}
</main>
</body>
</html>
"""


def post_list(posts: list[dict], base: str) -> str:
    if not posts:
        return "<p class='muted'>Nada por aqui ainda.</p>"
    items = "".join(
        f"<li><span class='date'>{esc(p['date'])}</span>"
        f"<a href='/{base}/{p['slug']}/'>{esc(p['title'])}</a></li>"
        for p in posts
    )
    return f"<ul class='posts'>{items}</ul>"


def post_page(p: dict, base: str) -> str:
    return layout(p["title"], f"""
<article>
  <h1>{esc(p['title'])}</h1>
  <p class="date">{esc(p['date'])}</p>
  {p['html']}
</article>
<p><a href="/{base}/">← voltar</a></p>""")


def game_grid(games: list[dict]) -> str:
    if not games:
        return "<p class='muted'>Nenhum jogo listado.</p>"
    cards = []
    for g in games:
        img = f"<img src='{esc(g['cover'])}' alt='' loading='lazy'>" if g.get("cover") else ""
        cards.append(
            f"<a class='game' href='{esc(g['url'])}'>{img}"
            f"<strong>{esc(g['title'])}</strong><span>{esc(g.get('text', ''))}</span></a>"
        )
    return f"<div class='games'>{''.join(cards)}</div>"


YOUTUBE_RE = re.compile(r"(?:youtube\.com/(?:watch\?.*?v=|shorts/|embed/)|youtu\.be/)([\w-]{11})")
SPOTIFY_RE = re.compile(r"open\.spotify\.com/(?:intl-[\w-]+/)?(track|album|playlist|artist|episode)/(\w+)")


def embed(url: str) -> str:
    if m := YOUTUBE_RE.search(url):
        return (f"<iframe class='yt' src='https://www.youtube-nocookie.com/embed/{m[1]}' "
                "loading='lazy' allowfullscreen "
                "allow='encrypted-media; picture-in-picture'></iframe>")
    if m := SPOTIFY_RE.search(url):
        height = 152 if m[1] in ("track", "episode") else 352
        return (f"<iframe class='spotify' src='https://open.spotify.com/embed/{m[1]}/{m[2]}' "
                f"height='{height}' loading='lazy' "
                "allow='encrypted-media; clipboard-write; fullscreen; picture-in-picture'></iframe>")
    return f"<p><a href='{esc(url)}'>{esc(url)}</a></p>"


def load_music() -> list[str]:
    path = CONTENT / "music.txt"
    if not path.exists():
        return []
    lines = (line.strip() for line in path.read_text(encoding="utf-8").splitlines())
    return [line for line in lines if line and not line.startswith("#")]


# ---------- build ----------

def write(path: str, content: str) -> None:
    out = DIST / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


def build() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copytree(ROOT / "static", DIST, dirs_exist_ok=True)
    (DIST / "CNAME").write_text(config.DOMAIN + "\n")

    blog = load_section("blog")
    devlog = load_section("gamedev")
    games = fetch_itch_games()

    write("", layout("", f"""
<h1>{esc(config.SITE_NAME)}</h1>
<p>{esc(config.BIO)}</p>
<ul class="home-links">
  <li><a href="/blog/">blog</a> — textos</li>
  <li><a href="/gamedev/">gamedev</a> — jogos e devlog</li>
  <li><a href="/music/">music</a> — onde ouvir</li>
</ul>"""))

    write("blog", layout("blog", "<h1>blog</h1>" + post_list(blog, "blog")))
    for p in blog:
        write(f"blog/{p['slug']}", post_page(p, "blog"))

    write("gamedev", layout("gamedev", f"""
<h1>gamedev</h1>
{game_grid(games)}
<p><a href="{esc(config.ITCH_PROFILE)}">ver tudo no itch.io →</a></p>
<h2>devlog</h2>
{post_list(devlog, "gamedev")}"""))
    for p in devlog:
        write(f"gamedev/{p['slug']}", post_page(p, "gamedev"))

    music = load_music()
    embeds = "".join(embed(u) for u in music) or "<p class='muted'>Nada por aqui ainda.</p>"
    links = " · ".join(f"<a href='{esc(u)}'>{esc(n)}</a>" for n, u in config.MUSIC_LINKS)
    write("music", layout("music", f"<h1>music</h1><div class='music'>{embeds}</div>"
                                   + (f"<p>{links}</p>" if links else "")))

    write("404", layout("404", "<h1>404</h1><p>Página não encontrada.</p>"))
    shutil.move(DIST / "404" / "index.html", DIST / "404.html")
    (DIST / "404").rmdir()

    print(f"ok: {len(blog)} posts, {len(devlog)} devlogs, {len(games)} jogos -> {DIST}")


if __name__ == "__main__":
    build()
