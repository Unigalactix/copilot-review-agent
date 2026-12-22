# Copilot prompt patterns used in this project

Patterns from GitHub Copilot (GH-300) applied to code review:

## 1. Role + grounding + output contract

Weak: "Review this code."
Strong: "You are a senior engineer reviewing a pull request. Be specific,
cite file and line, separate blockers from suggestions..." followed by the
actual changed files and diff, then an explicit response structure
(summary / blockers / suggestions / test gaps). The structure is what makes
the output skimmable in a PR thread.

## 2. Don't ask the LLM to do a regex's job

Secret detection, file-size limits, and "did tests change?" are exact-match
problems. Running them deterministically first — and telling the model
"automated findings are already reported, build on them" — stops the model
from hallucinating findings and focuses it on judgement calls.

## 3. Questions over rewrites

"If intent is unclear, ask a question instead of proposing a rewrite" keeps
review comments collaborative and avoids confident-but-wrong suggestions —
a responsible-AI guardrail, not just a style preference.

## 4. Context budgeting

Diffs are truncated per file with a total character budget, and the prompt
says when truncation happened. Silent truncation produces reviews that
confidently miss the second half of a change.

## 5. Tools over pasted context (MCP)

Exposing `review_diff`, `scan_secrets`, and `build_review_prompt` as MCP
tools lets Copilot agent mode fetch exactly the analysis it needs during a
task instead of relying on whatever context was pasted into chat.
