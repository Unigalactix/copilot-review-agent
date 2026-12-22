"""Copilot-style review prompt builder.

Prompt-engineering patterns from GitHub Copilot (GH-300): give the model a
role, ground it in the actual diff, constrain the output format, and ask for
questions instead of rewrites when intent is unclear. The generated prompt
can be pasted into Copilot Chat or sent to any chat model.
"""
from __future__ import annotations

from .checks import Finding
from .diff import FileDiff

MAX_DIFF_CHARS = 12000


def build_review_prompt(files: list[FileDiff], findings: list[Finding],
                        pr_title: str = "") -> str:
    file_summary = "\n".join(
        f"- {f.path} (+{f.additions}/-{f.deletions})" for f in files)
    findings_text = "\n".join(
        f"- [{f.severity}] {f.file}:{f.line or '-'} {f.message}" for f in findings
    ) or "- None from automated checks."

    diff_text = []
    budget = MAX_DIFF_CHARS
    for file in files:
        chunk = [f"### {file.path}"]
        chunk += [f"+{lineno}: {text}" for lineno, text in file.added[:80]]
        chunk += [f"-{lineno}: {text}" for lineno, text in file.removed[:40]]
        block = "\n".join(chunk)
        if len(block) > budget:
            block = block[:budget] + "\n... (truncated)"
        diff_text.append(block)
        budget -= len(block)
        if budget <= 0:
            break

    return f"""You are a senior engineer reviewing a pull request. Be specific,
cite file and line, and separate blockers from suggestions. If intent is
unclear, ask a question instead of proposing a rewrite. Do not repeat the
automated findings below; build on them.

## Pull request
{pr_title or "(no title provided)"}

## Changed files
{file_summary}

## Automated findings (already reported)
{findings_text}

## Diff (added/removed lines)
{chr(10).join(diff_text)}

## Respond with
1. Summary of what this change does (2-3 sentences)
2. Blockers (correctness, security, data loss) with file:line
3. Suggestions (readability, naming, simpler alternatives)
4. Test gaps worth covering before merge
"""
