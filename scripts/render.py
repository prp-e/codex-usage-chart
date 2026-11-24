"""Render a personalized Codex usage snapshot from JSON on stdin."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from random import Random
import sys
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.ft2font import FT2Font
from matplotlib.offsetbox import AnnotationBbox, HPacker, TextArea
from matplotlib.patches import FancyBboxPatch, Rectangle

BACKGROUND = "#06110e"
PANEL = "#0a2018"
BORDER = "#265341"
TEXT = "#edf9f2"
MUTED = "#a1c7b3"
ACCENT = "#76ffad"
DISPLAY_FONT = FontProperties(
    fname=Path(__file__).resolve().parents[1] / "assets" / "Wallpoet-Regular.ttf"
)


# Short steps for making makizushi, read from top to bottom.
SUSHI_STEPS = (
    "米を洗って炊く",
    "酢と砂糖と塩を混ぜる",
    "ご飯にすし酢を混ぜる",
    "海苔に酢飯を広げる",
    "きゅうりと具をのせる",
    "巻きすで巻いて切る",
)


def draw_rain(fig):
    fonts = sorted(Path("/System/Library/Fonts").glob("ヒラ*W3.ttc"))
    font = FontProperties(fname=fonts[0]) if fonts else FontProperties(
        family=["Hiragino Sans", "Noto Sans CJK JP", "Yu Gothic"]
    )
    random = Random(42)
    for column in range(46):
        x = (column + 0.32) / 46
        y = 1.07 + random.uniform(-0.14, 0.14)
        while y > 0:
            step = random.choice(SUSHI_STEPS)
            for row, character in enumerate(step):
                fig.text(x, y, character, fontproperties=font, fontsize=9,
                         color=ACCENT, alpha=0.07 + 0.24 * (row / len(step)) ** 2,
                         ha="center", va="center", clip_on=True, zorder=-1)
                y -= 0.025
            y -= random.uniform(0.035, 0.14)


def draw_percentage(ax, y, value, caption, color, size, weight="normal"):
    label = HPacker(children=[
        TextArea(f"{value:.12g}%", textprops={
            "fontproperties": DISPLAY_FONT, "fontsize": size, "color": color,
        }),
        TextArea(caption, textprops={
            "family": "monospace", "fontsize": size, "color": color, "weight": weight,
        }),
    ], align="baseline", pad=0, sep=0)
    ax.add_artist(AnnotationBbox(
        label, (0.96, y), xycoords="axes fraction", box_alignment=(1, 0.5),
        frameon=False, pad=0,
    ))


def draw_window(fig, window, bottom):
    ax = fig.add_axes([0.065, bottom, 0.87, 0.28])
    ax.set_axis_off()
    ax.add_patch(FancyBboxPatch(
        (0.002, 0.005), 0.996, 0.99, boxstyle="round,pad=0,rounding_size=0.024",
        transform=ax.transAxes, facecolor=PANEL + "c7", edgecolor=BORDER, linewidth=1,
    ))
    ax.text(0.04, 0.79, window["label"], color=TEXT, fontsize=16,
            weight="bold", va="center", parse_math=False)

    used = window.get("used")
    bar_left, bar_width = 0.04, 0.92
    ax.add_patch(Rectangle(
        (bar_left, 0.44), bar_width, 0.12, facecolor="#234335",
        edgecolor="black" if used is not None else "none",
        hatch="///" if used is not None else None, linewidth=0,
    ))
    if used is None:
        ax.add_patch(Rectangle((bar_left, 0.44), bar_width, 0.12,
                               facecolor="none", edgecolor=BORDER, hatch="//"))
        ax.text(0.96, 0.79, "Usage unavailable", color=MUTED, fontsize=12,
                family="monospace", ha="right", va="center")
    else:
        if not 0 <= used <= 100:
            raise ValueError("Used percentage must be between 0 and 100.")
        ax.add_patch(Rectangle(
            (bar_left, 0.44), bar_width * used / 100, 0.12, facecolor=ACCENT,
            edgecolor="black", hatch="///", linewidth=0,
        ))
        draw_percentage(ax, 0.79, 100 - used, " left", ACCENT, 21, weight="bold")
        draw_percentage(ax, 0.19, used, " used", MUTED, 11)

    if window.get("reset"):
        ax.text(0.04, 0.19, f'Resets {window["reset"]}', color=MUTED,
                fontsize=11, family="monospace", va="center", parse_math=False)


def render(snapshot, output):
    windows = snapshot["windows"]
    if len(windows) != 2:
        raise ValueError("Expected the five-hour and weekly windows.")

    fig = plt.figure(figsize=(9, 5.5), facecolor=BACKGROUND)
    draw_rain(fig)
    name = snapshot.get("name")
    if name:
        glyphs = FT2Font(DISPLAY_FONT.get_file()).get_charmap()
        name_font = DISPLAY_FONT if all(ord(char) in glyphs for char in name) else FontProperties(
            family="monospace"
        )
        fig.text(0.065, 0.895, name, color=ACCENT, fontsize=13,
                 fontproperties=name_font, parse_math=False)
    fig.text(0.06, 0.766, "Codex usage", color=TEXT, fontsize=41,
             fontproperties=DISPLAY_FONT)

    now = datetime.now(ZoneInfo(snapshot.get("timezone", "Asia/Tehran")))
    fig.add_artist(Rectangle(
        (0.695, 0.754), 0.24, 0.16, transform=fig.transFigure,
        facecolor=PANEL, edgecolor=BORDER, linewidth=1, zorder=0,
    ))
    fig.text(0.815, 0.855, now.strftime("%H:%M"), color=ACCENT, fontsize=25,
             fontproperties=DISPLAY_FONT, ha="center", va="center")
    fig.text(0.815, 0.791, now.strftime("%Y-%m-%d  %Z"), color=MUTED,
             fontsize=10, family="monospace", ha="center", va="center")

    for window, bottom in zip(windows, (0.397, 0.07)):
        draw_window(fig, window, bottom)

    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("outputs/codex-usage.png"))
    render(json.load(sys.stdin), parser.parse_args().output)
