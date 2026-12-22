"""Copilot Review Agent: guardrail-first PR review checks, Copilot-style
prompt generation, and an MCP tool server."""

from .checks import run_checks
from .diff import parse_diff
from .prompts import build_review_prompt
from .report import build_report

__all__ = ["parse_diff", "run_checks", "build_review_prompt", "build_report"]
__version__ = "1.0.0"
