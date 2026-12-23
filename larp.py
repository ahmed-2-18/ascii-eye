"""Opens the eye in its own window, then types its source code behind it.

Keep this next to index.html and run:  python larp.py
Options:  python larp.py --speed 3     (faster typing)
          python larp.py --no-window   (typing only)
Ctrl+C stops it.
"""
import argparse
import os
import random
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = HERE / "index.html"

COLORS = {
    "comment": "\033[38;5;65m",
    "string": "\033[38;5;173m",
    "keyword": "\033[38;5;176m",
    "type": "\033[38;5;79m",
    "call": "\033[38;5;187m",
    "number": "\033[38;5;151m",
}
GUTTER, RESET = "\033[38;5;240m", "\033[0m"

TOKEN = re.compile(r"""
    (?P<comment>//.*)
  | (?P<string>'[^']*'|"[^"]*")
  | (?P<keyword>\b(?:const|let|if|else|for|of|in|return|new|function|try|catch|uniform|out|precision|void)\b)
  | (?P<type>\b(?:float|vec2|vec3|vec4|ivec2|sampler2D|int|Math|gl)\b)
  | (?P<call>\b[A-Za-z_]\w*(?=\())
  | (?P<number>\b\d+\.?\d*|\.\d+)
""", re.X)


def open_eye():
    if os.name != "nt":
        print("Auto-open is Windows only. Open index.html yourself.")
        return
    # Edge ships with Windows; --app hides the tabs and address bar.
    os.system(f'start "" msedge --app="{PAGE.as_uri()}" --window-size=900,600')


def pieces(line):
    """Split a line into (color, text) pairs."""
    pos = 0
    for m in TOKEN.finditer(line):
        if m.start() > pos:
            yield "", line[pos:m.start()]
        yield COLORS[m.lastgroup], m.group()
        pos = m.end()
    yield "", line[pos:]


def type_out(lines, speed):
    for number, line in enumerate(lines, 1):
        sys.stdout.write(f"{GUTTER}{number:4}  {RESET}")
        for color, text in pieces(line):
            sys.stdout.write(color)
            for i in range(0, len(text), 3):
                sys.stdout.write(text[i:i + 3])
                sys.stdout.flush()
                time.sleep(random.uniform(0.004, 0.02) / speed)
            sys.stdout.write(RESET)
        sys.stdout.write("\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--no-window", action="store_true")
    args = ap.parse_args()
    if not PAGE.exists():
        sys.exit("index.html has to be in the same folder as larp.py")
    if args.speed <= 0:
        sys.exit("--speed has to be above 0")

    os.system("")  # turns on colors in older Windows consoles
    sys.stdout.reconfigure(encoding="utf-8")
    source = PAGE.read_text(encoding="utf-8")
    code = source.split("<script>", 1)[1].split("</script>", 1)[0].strip().splitlines()

    if not args.no_window:
        open_eye()
    try:
        while True:
            type_out(code, args.speed)
    except KeyboardInterrupt:
        print(RESET)


if __name__ == "__main__":
    main()
