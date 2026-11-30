---
name: codex-usage-chart
description: Fetch live Codex usage and show the five-hour and weekly limits as terminal bars in Codex CLI or a personalized Matrix-inspired PNG in image-capable chat. Use when the user asks for a Codex usage chart or sends beep on its own.
---

# Codex usage chart

1. Fetch the current Codex usage limits. If there is no usage-limits tool, use the locally authenticated `codex app-server` over stdio. Send the JSON-RPC `initialize` request with `clientInfo`, wait for its response, send the `initialized` notification, then call `account/rateLimits/read`. Use only the Codex usage windows from that response, identified by their durations of 300 and 10,080 minutes. If the live lookup fails, report the blocker. If an individual window is absent, show it as unavailable.
2. Use the user's stated display name, a connected profile's display name, or the local account's full name (`id -F` on macOS) if it looks like a real name. Omit the name if none is available. Format reset timestamps in the user's timezone.
3. In Codex CLI or when the user requests terminal output, run [the terminal renderer](scripts/render_terminal.py) with Python 3. Copy its stdout into a fenced plain-text block in the final answer so the chart is visible in the CLI transcript. The renderer uses Unicode and no terminal escape sequences. It requires no Matplotlib.
4. In image-capable chat or when the user requests a PNG, run [the Matplotlib renderer](scripts/render.py) with a Python environment that has Matplotlib. Use the script's absolute path and run from the active workspace so the default output is `outputs/codex-usage.png`. Embed that PNG inline using its absolute path. If PNG rendering is unavailable, report the blocker and use the terminal renderer. If the interface is unclear, include the terminal chart alongside the PNG when possible.

Both renderers read the same JSON object on stdin. Include an optional `name`, an optional IANA `timezone` for the PNG header clock, and exactly two `windows` entries in five-hour and weekly order. Each entry contains a `label`, `used` (a percentage from 0 to 100, or null), and an optional `reset` string already formatted with the local time and timezone.
