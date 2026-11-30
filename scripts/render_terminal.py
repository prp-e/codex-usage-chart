"""Print a Codex usage snapshot from JSON on stdin for a terminal transcript."""

import json
import sys


BAR_WIDTH = 24
PARTIAL_BLOCKS = " ▏▎▍▌▋▊▉"


def usage_bar(used):
    if not 0 <= used <= 100:
        raise ValueError("Used percentage must be between 0 and 100.")
    full, remainder = divmod(round(used / 100 * BAR_WIDTH * 8), 8)
    partial = PARTIAL_BLOCKS[remainder] if remainder else ""
    return "█" * full + partial + "░" * (BAR_WIDTH - full - len(partial))


def render(snapshot):
    windows = snapshot["windows"]
    if len(windows) != 2:
        raise ValueError("Expected the five-hour and weekly windows.")

    lines = ["◈  Codex usage"]
    if snapshot.get("name"):
        lines.append(snapshot["name"])
    for index, window in enumerate(windows):
        branch, indent = ("├─", "│  ") if index == 0 else ("└─", "   ")
        lines.append(f"{branch} {window['label']}")
        used = window.get("used")
        if used is None:
            lines.append(f"{indent}Usage unavailable")
        else:
            lines.append(f"{indent}{usage_bar(used)}")
            lines.append(f"{indent}{used:.12g}% used · {100 - used:.12g}% left")
        if window.get("reset"):
            lines.append(f"{indent}Resets {window['reset']}")
        if index == 0:
            lines.append("│")
    return "\n".join(lines)


if __name__ == "__main__":
    print(render(json.load(sys.stdin)))
