"""Demo: the bundled synthetic Northwind launch sync (fictional people,
fictional product) -> summary, decisions, action items, open questions.
Run: python demo.py  (or: meetingsum demo)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from meetingsum.cli import cmd_demo  # noqa: E402


class _Args:
    pass


def main() -> None:
    raise SystemExit(cmd_demo(_Args()))


if __name__ == "__main__":
    main()
