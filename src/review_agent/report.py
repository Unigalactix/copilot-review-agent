"""Markdown review-comment formatter (GitHub-flavoured)."""
from __future__ import annotations

from .checks import Finding
from .diff import FileDiff

ICONS = {"blocker": "🛑", "warning": "⚠️", "info": "💡"}


def build_report(files: list[FileDiff], findings: list[Finding],
                 pr_title: str = "") -> str:
    total_add = sum(f.additions for f in files)
    total_del = sum(f.deletions for f in files)
    lines = [
        "## 🤖 Copilot Review Agent",
        "",
        f"**{pr_title or 'Pull request'}** — {len(files)} file(s), "
        f"+{total_add}/-{total_del} lines.",
        "",
    ]
    if not findings:
        lines += ["✅ Automated checks passed: no secrets, no oversized files, "
                  "tests touched alongside code.", ""]
    else:
        lines.append("### Automated findings")
        lines.append("")
        for finding in findings:
            location = f"`{finding.file}`" + (f":{finding.line}" if finding.line else "")
            lines.append(f"- {ICONS[finding.severity]} **{finding.severity}** "
                         f"{location} — {finding.message}")
        lines.append("")
    lines += [
        "### Changed files",
        "",
        *[f"- `{f.path}` (+{f.additions}/-{f.deletions})" for f in files],
        "",
        "_Deterministic checks run first; use the generated Copilot prompt "
        "for design-level review._",
    ]
    return "\n".join(lines)
