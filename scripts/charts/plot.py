"""Draw the /charts/ page's PNGs from blog-stats.json (made by extract.py; see its docstring).

    python3 scripts/charts/plot.py      # needs matplotlib; writes public/assets/images/charts/*.png
"""
from __future__ import annotations

import datetime as dt
import json
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
from matplotlib.backends.backend_agg import FigureCanvasAgg  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

HERE = Path(__file__).resolve().parent
DATA = HERE / "blog-stats.json"
OUT = HERE.parents[1] / "public/assets/images/charts"

SIGNATURE = "Christopher Kalitin 2026"
PUBLISHED = "#2980B9"
DRAFTED = "#27AE60"
INK = "#1F2A44"
MUTED = "#888888"
MIN_POST_WORDS = 100  # words-per-post charts skip near-empty pages (portfolio, empty drafts)

matplotlib.rcParams.update({
    "figure.constrained_layout.use": True,
    "axes.grid": True, "grid.linestyle": "--", "grid.alpha": 0.4,
    "axes.titleweight": "bold", "axes.titlesize": 15, "axes.titlepad": 14,
    "axes.axisbelow": True, "font.size": 11, "legend.fontsize": 10,
    "hatch.linewidth": 0.8, "text.parse_math": False,
})


# ---- shared helpers ------------------------------------------------------------------------
def new_figure():
    fig = Figure(figsize=(10, 5.6), dpi=150)
    FigureCanvasAgg(fig)
    return fig, fig.add_subplot(1, 1, 1)


def finish(fig, name, source):
    fig.get_layout_engine().set(rect=(0, 0.035, 1, 0.965))
    fig.text(0.995, 0.006, SIGNATURE, ha="right", va="bottom", fontsize=9, color=MUTED)
    fig.text(0.005, 0.006, source, ha="left", va="bottom", fontsize=8, color=MUTED)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", facecolor="white")
    print(f"wrote {name}.png")


def thousands(ax):
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v/1000:g}k" if v >= 1000 else f"{v:g}"))


def date_axis(ax, months=None):
    if months:
        loc = mdates.MonthLocator(bymonth=months)
        ax.xaxis.set_major_locator(loc)
        ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(loc))
    else:
        ax.xaxis.set_major_locator(mdates.YearLocator())
        ax.xaxis.set_minor_locator(mdates.MonthLocator(bymonth=[4, 7, 10]))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))


def unfinished_kw(color):
    return dict(facecolor=matplotlib.colors.to_rgba(color, 0.3), edgecolor="white", hatch="///", linewidth=0.6)


def solid_kw(color):
    return dict(facecolor=color, edgecolor="white", linewidth=0.6)


PAD = dt.timedelta(days=12)  # room right of the last data point


def d(s):
    return dt.datetime.strptime(s, "%Y-%m-%d")


def cumulative(dates, values, start, end):
    """Step series from `start` (0) through each event to `end`."""
    xs, ys, total = [start], [0], 0
    for x, v in zip(dates, values):
        total += v
        xs.append(x), ys.append(total)
    xs.append(end), ys.append(total)
    return xs, ys


def end_label(ax, x, y, text, color):
    ax.annotate(text, (x, y), xytext=(-6, 8), textcoords="offset points", ha="right", va="bottom",
                fontsize=11, fontweight="bold", color=color)


# ---- charts --------------------------------------------------------------------------------
def words_published(posts, today, source):
    fig, ax = new_figure()
    dates = [d(p["date"]) for p in posts]
    start = dates[0] - dt.timedelta(days=20)
    xs, ys = cumulative(dates, [p["words"] for p in posts], start, today)
    ax.step(xs, ys, where="post", color=PUBLISHED, lw=2.2)
    ax.fill_between(xs, ys, step="post", color=PUBLISHED, alpha=0.10)
    ax.plot(dates, ys[1:-1], "o", ms=3.2, color=PUBLISHED)
    end_label(ax, today, ys[-1], f"{ys[-1]:,} words in {len(posts)} posts", INK)
    ax.set(title="Words Published vs Time", ylabel="Words published (cumulative)", xlim=(start, today + PAD), ylim=(0, ys[-1] * 1.1))
    thousands(ax)
    date_axis(ax)
    finish(fig, "words-published", source)


def quarter(s):
    y, m = int(s[:4]), int(s[5:7])
    return y, (m - 1) // 3 + 1


def per_quarter(posts, today, field, title, ylabel, name, source, fmt):
    q0, q1 = quarter(posts[0]["date"]), quarter(today.strftime("%Y-%m-%d"))
    qs, (y, q) = [], q0
    while (y, q) <= q1:
        qs.append((y, q))
        y, q = (y + 1, 1) if q == 4 else (y, q + 1)
    val = lambda p: 1 if field == "count" else p["words"]  # noqa: E731
    fin = [sum(val(p) for p in posts if quarter(p["date"]) == k and not p["unfinished"]) for k in qs]
    unf = [sum(val(p) for p in posts if quarter(p["date"]) == k and p["unfinished"]) for k in qs]
    fig, ax = new_figure()
    x = range(len(qs))
    ax.bar(x, fin, width=0.72, **solid_kw(PUBLISHED))
    ax.bar(x, unf, width=0.72, bottom=fin, **unfinished_kw(PUBLISHED))
    top = max(a + b for a, b in zip(fin, unf))
    for i, (a, b) in enumerate(zip(fin, unf)):
        if a + b:
            ax.text(i, a + b + top * 0.012, fmt(a + b), ha="center", va="bottom", fontsize=9, color=INK)
    ax.set_xticks(list(x), [f"Q{q}\n{y}" if q == 1 or i == 0 else f"Q{q}" for i, (y, q) in enumerate(qs)], fontsize=9.5)
    ax.grid(axis="x", visible=False)
    ax.set(title=title, ylabel=ylabel, xlim=(-0.6, len(qs) - 0.4), ylim=(0, top * 1.12))
    if field != "count":
        thousands(ax)
    ax.legend(handles=[Patch(**solid_kw(PUBLISHED), label="Finished posts"),
                       Patch(**unfinished_kw(PUBLISHED), label='Published unfinished ("Drafts" column)')],
              loc="upper left", frameon=True)
    finish(fig, name, source + f"  ·  Q{q1[1]} {q1[0]} in progress")


def words_per_post(posts, today, source):
    posts = [p for p in posts if p["words"] >= MIN_POST_WORDS]
    fig, ax = new_figure()
    for unfinished, kw in ((False, dict(color=PUBLISHED, label="Finished post")),
                           (True, dict(facecolor="white", edgecolor=PUBLISHED, label="Published unfinished"))):
        sel = [p for p in posts if p["unfinished"] == unfinished]
        if "color" in kw:
            ax.scatter([d(p["date"]) for p in sel], [p["words"] for p in sel], s=34, alpha=0.85, zorder=3, **kw)
        else:
            ax.scatter([d(p["date"]) for p in sel], [p["words"] for p in sel], s=34, lw=1.3, zorder=3, **kw)
    n = 9
    med = [statistics.median(p["words"] for p in posts[max(0, i - n + 1): i + 1]) for i in range(len(posts))]
    ax.plot([d(p["date"]) for p in posts][n - 1:], med[n - 1:], color=INK, lw=2.2, label=f"Median of last {n} posts", zorder=4)
    ax.set(title="Words per Post vs Time", ylabel="Words", xlim=(d(posts[0]["date"]) - dt.timedelta(days=30), today + PAD),
           ylim=(0, max(p["words"] for p in posts) * 1.12))
    thousands(ax)
    date_axis(ax)
    ax.legend(loc="upper left")
    finish(fig, "words-per-post", source)


def days_between_posts(posts, today, source):
    dates = sorted({d(p["date"]) for p in posts})
    gaps = [(b, (b - a).days) for a, b in zip(dates, dates[1:])]
    fig, ax = new_figure()
    ax.vlines([g[0] for g in gaps], 0, [g[1] for g in gaps], color=PUBLISHED, lw=1.6, alpha=0.55)
    ax.plot([g[0] for g in gaps], [g[1] for g in gaps], "o", ms=5, color=PUBLISHED, label="Days since the previous post")
    n = 9
    med = [statistics.median(g[1] for g in gaps[max(0, i - n + 1): i + 1]) for i in range(len(gaps))]
    ax.plot([g[0] for g in gaps][n - 1:], med[n - 1:], color=INK, lw=2.2, label=f"Median of last {n} gaps")
    ax.set(title="Days Between Posts vs Time", ylabel="Days since the previous post",
           xlim=(dates[0] - dt.timedelta(days=30), today + PAD), ylim=(0, max(g[1] for g in gaps) * 1.22))
    date_axis(ax)
    ax.legend(loc="upper left", ncols=2)
    finish(fig, "days-between-posts", source)


def drafted_vs_published(posts, drafts, today, source):
    start = d(drafts["first_draft_created"])
    backups = d(drafts["backups_since"])
    daily = drafts["daily"]
    fig, ax = new_figure()
    dx = [start] + [d(r["date"]) for r in daily] + [today]
    dy = [0] + [r["written"] for r in daily] + [daily[-1]["written"]]
    ax.step(dx, dy, where="post", color=DRAFTED, lw=2.4, label=f"Words drafted in blog drafts: {dy[-1]:,}")
    ax.fill_between(dx, dy, step="post", color=DRAFTED, alpha=0.08)
    since = [p for p in posts if d(p["date"]) >= start]
    px, py = cumulative([d(p["date"]) for p in since], [p["words"] for p in since], start, today)
    ax.step(px, py, where="post", color=PUBLISHED, lw=2.4, label=f"Words published on the blog: {py[-1]:,}")
    ax.plot(px[1:-1], py[1:-1], "o", ms=3.5, color=PUBLISHED)
    top = max(dy[-1], py[-1]) * 1.15
    ax.axvspan(backups, today, color="#7F8C8D", alpha=0.10, lw=0)
    ax.text(backups - dt.timedelta(days=2), top * 0.97, "vault backed up\nto git →", ha="right", va="top", fontsize=9, color=MUTED)
    ax.text(start + dt.timedelta(days=3), top * 0.97, "← drafts placed at their last edit", ha="left", va="top", fontsize=9, color=MUTED)
    ax.set(title="Words Drafted and Published vs Time", ylabel="Words (cumulative since first draft)",
           xlim=(start, today), ylim=(0, top))
    thousands(ax)
    date_axis(ax, months=range(1, 13))
    ax.legend(loc="center left")
    finish(fig, "drafted-vs-published", source)


def main():
    data = json.loads(DATA.read_text())
    posts, drafts = data["posts"], data["drafts"]
    today = d(data["generated"])
    src = "Source: posts on ckalitin.com"
    words_published(posts, today, src)
    per_quarter(posts, today, "count", "Posts Published per Quarter", "Posts", "posts-per-quarter", src, str)
    per_quarter(posts, today, "words", "Words Published per Quarter", "Words", "words-per-quarter", src,
                lambda v: f"{v/1000:.1f}k")
    words_per_post(posts, today, src + f"; pages under {MIN_POST_WORDS} words left out")
    days_between_posts(posts, today, src)
    drafted_vs_published(posts, drafts, today, "Sources: posts on ckalitin.com; blog-drafts folder of my Obsidian vault")


if __name__ == "__main__":
    main()
