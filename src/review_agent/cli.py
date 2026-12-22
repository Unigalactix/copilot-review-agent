"""CLI: review a diff file or stdin, print report and/or Copilot prompt."""
from __future__ import annotations

import argparse
import pathlib
import sys

from .checks import run_checks
from .diff import parse_diff
from .prompts import build_review_prompt
from .report import build_report


def main() -> None:
    parser = argparse.ArgumentParser(prog="copilot-review",
                                     description="AI-assisted PR review checks")
    parser.add_argument("diff", nargs="?", default="-",
                        help="Path to a unified diff file, or - for stdin")
    parser.add_argument("--title", default="", help="Pull request title")
    parser.add_argument("--prompt", action="store_true",
                        help="Also print the Copilot review prompt")
    parser.add_argument("--fail-on-blocker", action="store_true",
                        help="Exit 1 when blocker findings exist (for CI)")
    args = parser.parse_args()

    text = sys.stdin.read() if args.diff == "-" else pathlib.Path(args.diff).read_text()
    files = parse_diff(text)
    findings = run_checks(files)
    print(build_report(files, findings, args.title))
    if args.prompt:
        print("\n---\n")
        print(build_review_prompt(files, findings, args.title))
    if args.fail_on_blocker and any(f.severity == "blocker" for f in findings):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
