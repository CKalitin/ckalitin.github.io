"""Collect the data behind /charts/ into blog-stats.json (stdlib only; no matplotlib needed).

Regenerate (from the blog repo root, with full git history):
    python3 scripts/charts/extract.py --vault ~/Fondak     # writes scripts/charts/blog-stats.json
    python3 scripts/charts/plot.py                         # needs matplotlib; writes public/assets/images/charts/*.png
Then commit the JSON and the PNGs. The Cloudflare build only reads the committed files.

Words are counted like the "N words" line under each post (src/lib/wordcount.ts): body only,
code, images, link targets, markup and HTML tags removed. Drafts also drop Obsidian embeds.
A post whose frontmatter date is a joke (before 2020, e.g. 1925-02-08) is dated by the day its
file was first added to this repo's git history.

Drafted words: Markdown files under "Projects/Blog Posts/" in the Obsidian vault (a git repo
read without changes). Only daily aggregates are written out: no titles, filenames or text.
  * Before the vault's first backup commit, each draft's word count in that first backup is placed on the day
    it was last edited (frontmatter `updated:`, else file mtime). That's exact for drafts left
    untouched since then; growth during writing isn't visible.
    A draft that first shows up in a later backup but was last edited before the backups began
    (e.g. synced late) is treated the same way.
  * From the first backup commit on, the totals come from every backup commit.
  "Words drafted" (cumulative) = sum over drafts of every increase in a draft's word count
  (renames and moves are followed, so a moved draft isn't counted twice).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
POSTS = REPO / "src/content/posts"
OUT = Path(__file__).resolve().parent / "blog-stats.json"
DRAFTS_DIR = "Projects/Blog Posts"
JOKE_DATE_BEFORE = "2020-01-01"

_FRONT = re.compile(r"\A---\s*\n.*?\n---\s*\n", re.S)
# Same rules as src/lib/wordcount.ts (the "N words" under each post title), so the numbers match.
_WORDCOUNT_TS = [
    (re.compile(r"```[\s\S]*?```"), " "),
    (re.compile(r"`[^`]*`"), " "),
    (re.compile(r"!\[[^\]]*\]\([^)]*\)"), " "),
    (re.compile(r"\[([^\]]*)\]\([^)]*\)"), r"\1"),
    (re.compile(r"(\*\*\*|\*\*|\*|___|__|_)"), ""),
    (re.compile(r"^#{1,6}\s*", re.M), ""),
    (re.compile(r"^>\s?", re.M), ""),
    (re.compile(r"^([-*_])\1{2,}\s*$", re.M), " "),
    (re.compile(r"<[^>]+>"), " "),
]
_OBSIDIAN = [  # drafts only: embeds vanish, [[target|alias]] -> alias
    (re.compile(r"!\[\[[^\]]*\]\]"), " "),
    (re.compile(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]"), r"\1"),
]


def frontmatter(text: str) -> dict:
    m = _FRONT.match(text)
    out = {}
    if m:
        for line in m.group(0).splitlines():
            k, _, v = line.partition(":")
            if v and not k.startswith((" ", "-")):
                out[k.strip()] = v.strip().strip("'\"")
    return out


def count_words(text: str, obsidian: bool = False) -> int:
    body = _FRONT.sub("", text, count=1)
    for rx, rep in (_OBSIDIAN if obsidian else []) + _WORDCOUNT_TS:
        body = rx.sub(rep, body)
    return len(body.split())


def git(*args, cwd) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def published() -> list[dict]:
    posts = []
    for f in sorted(POSTS.glob("*.md")):
        text = f.read_text(encoding="utf-8")
        fm = frontmatter(text)
        date = joke_date = fm["date"][:10]
        if date < JOKE_DATE_BEFORE:
            date = git("log", "--diff-filter=A", "--follow", "--format=%as", "--", str(f.relative_to(REPO)), cwd=REPO).split()[-1]
        tags = re.findall(r"^\s+-\s+(.+)$", _FRONT.match(text).group(0), re.M)
        posts.append({"slug": re.sub(r"^\d{4}-\d{2}-\d{2}-", "", f.stem), "date": date,
                      "joke_date": joke_date if joke_date != date else None, "words": count_words(text),
                      "unfinished": "Drafts" in tags})
    return sorted(posts, key=lambda p: p["date"])


def drafts(vault: Path) -> dict:
    commits = [l.split() for l in git("log", "--reverse", "--format=%H %cs", cwd=vault).splitlines()]
    first_day = commits[0][1]
    blob_words: dict[str, str] = {}

    def snapshot(sha):  # {path: (blob, words)} for the drafts folder at one commit
        out = {}
        for line in git("ls-tree", "-r", sha, "--", DRAFTS_DIR, cwd=vault).splitlines():
            meta, path = line.split("\t", 1)
            if path.endswith(".md"):
                blob = meta.split()[2]
                if blob not in blob_words:
                    text = git("cat-file", "-p", blob, cwd=vault)
                    blob_words[blob] = (count_words(text, obsidian=True), frontmatter(text))
                out[path] = blob_words[blob]
        return out

    def last_edit(path, fm):  # frontmatter `updated:`, else mtime (Obsidian Sync keeps it)
        if fm.get("updated"):
            return fm["updated"][:10]
        p = vault / path
        if not p.exists():  # moved since: find it by name
            p = next((vault / DRAFTS_DIR).rglob(Path(path).name), p)
        return dt.date.fromtimestamp(p.stat().st_mtime).isoformat() if p.exists() else None

    snaps = [(sha, day, snapshot(sha)) for sha, day in commits]

    # Drafts follow renames/moves, so a moved draft keeps its history (key = its first path).
    key_of: dict[str, str] = {}
    created = []
    pre = []  # drafts that already existed before the backups: their first-seen words at their last edit
    prev = None
    for sha, day, snap in snaps:
        if prev:
            for line in git("diff", "-M", "--name-status", "--diff-filter=R", prev, sha, "--", DRAFTS_DIR, cwd=vault).splitlines():
                _, old, new = line.split("\t")
                if old in key_of:
                    key_of[new] = key_of[old]
        for path, (w, fm) in snap.items():
            if path not in key_of:
                key_of[path] = path
                created.append((fm.get("created") or "9999")[:10])
                edited = last_edit(path, fm)
                if edited and edited < first_day:
                    pre.append((edited, path, w))
        prev = sha

    words: dict[str, int] = {}
    written = 0
    daily: dict[str, dict] = {}
    for day, key, w in sorted(pre):
        written += w
        words[key] = w
        daily[day] = {"in_folder": sum(words.values()), "written": written, "drafts": len(words)}
    for sha, day, snap in snaps:
        now = {}
        for path, (w, _) in snap.items():
            now[key_of[path]] = w
        for key, w in now.items():
            written += max(0, w - words.get(key, 0))
        # a pre-history draft not yet in this commit still counts as existing
        words = {**{k: v for k, v in words.items() if k not in now and any(k == p for _, p, _ in pre)}, **now}
        daily[day] = {"in_folder": sum(words.values()), "written": written, "drafts": len(words)}

    return {
        "first_draft_created": min(created),
        "backups_since": first_day,
        "last_backup": commits[-1][1],
        "daily": [{"date": d, **v} for d, v in sorted(daily.items())],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", type=Path, default=Path(os.path.expanduser("~/Fondak")))
    args = ap.parse_args()
    data = {"generated": dt.date.today().isoformat(), "posts": published(), "drafts": drafts(args.vault)}
    OUT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    p, d = data["posts"], data["drafts"]
    print(f"{len(p)} posts, {sum(x['words'] for x in p):,} words published; "
          f"drafts since {d['first_draft_created']}, {d['daily'][-1]['written']:,} words drafted, "
          f"{d['daily'][-1]['in_folder']:,} in folder now -> {OUT.relative_to(REPO)}")


if __name__ == "__main__":
    main()
