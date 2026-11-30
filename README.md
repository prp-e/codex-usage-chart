# Codex Usage Chart

**Type `beep` in Codex to see how much usage you have left and when it resets.**

Codex Usage Chart is a skill that turns your live five-hour and weekly limits into a compact terminal chart in Codex CLI or a personalized Matplotlib chart in image-capable chat. It shows both windows on the same 0–100% scale, with your display name above the chart and reset times in your timezone.

## Quick start

Clone the skill into your personal Codex skills directory.

```sh
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
git clone https://github.com/prp-e/codex-usage-chart.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/codex-usage-chart"
```

Use a Python environment with Matplotlib available if you want the PNG chart. The Japanese background uses Hiragino Sans on macOS. Install Noto Sans CJK JP or use Yu Gothic on other systems. Then open Codex and send:

```text
beep
```

You can also ask **“Show my Codex usage chart”** or invoke **`$codex-usage-chart`** directly. The skill fetches live limits from the session's usage tool or a locally authenticated Codex CLI.

## Codex CLI

The chart appears directly in the response and needs only Python 3. The blocks share a 0–100% scale. Solid blocks represent used capacity and shaded blocks represent remaining capacity.

```text
◈  Codex usage
├─ Five-hour limit
│  ██████░░░░░░░░░░░░░░░░░░
│  25% used · 75% left
│  Resets Dec 1, 19:30 Asia/Tehran
│
└─ Weekly limit
   ████████████░░░░░░░░░░░░
   50% used · 50% left
   Resets Dec 5, 12:00 Asia/Tehran
```

## PNG chart

![Example Codex usage chart showing five-hour and weekly limits, percentages used and remaining, reset times, and a local date and time panel](docs/usage-preview.png)

The Matrix-inspired chart uses Japanese text from a makizushi recipe as digital rain. The example uses sample data to show the calculator-style lettering, striped bars, and local date and time panel. The chart is displayed inline and saved to `outputs/codex-usage.png` in the active workspace. A refresh replaces that PNG. If an individual usage window is unavailable, the chart labels it accordingly. If PNG rendering is unavailable, the skill returns the live figures as text bars.

## Repository

- [`SKILL.md`](SKILL.md) defines the live lookup, personalization, and fallback behavior.
- [`scripts/render.py`](scripts/render.py) turns the usage snapshot into a 1440 × 880 PNG.
- [`scripts/render_terminal.py`](scripts/render_terminal.py) formats the same snapshot for the Codex CLI transcript.
