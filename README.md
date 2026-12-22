# Copilot Review Agent

Guardrail-first pull-request review: deterministic checks catch leaked
secrets, oversized changes, and missing tests before any LLM is involved;
then a Copilot-style prompt generator produces a grounded review prompt for
design-level feedback. Ships as a CLI, a GitHub Action, and an MCP tool
server for Copilot agent mode.

Built to practise the skills from **GitHub Copilot (GH-300)**: prompt
engineering for code review, Copilot Chat/agent workflows, responsible-AI
guardrails, and extending Copilot with MCP tools.

## Why guardrails first?

LLM reviewers are great at design questions and unreliable at exact-match
problems like "is there a live API key in this diff?" This project splits
the work the way production AI tooling should:

| Layer | Job | Why |
|---|---|---|
| Deterministic checks | Secrets scan, change-size warnings, missing-test detection, TODO tracking | Fast, explainable, zero false negatives on known patterns |
| Copilot prompt | Role + grounded diff + constrained output format | Design feedback, correctness questions, test-gap analysis |
| MCP server | Exposes both layers as tools | Copilot agent mode / Claude / VS Code can call them mid-workflow |

## Quickstart

```bash
git clone https://github.com/Unigalactix/copilot-review-agent.git
cd copilot-review-agent
python -m venv .venv && source .venv/bin/activate
pip install -e .

# Review the bundled sample diff (it intentionally contains a leaked key)
copilot-review examples/sample.diff --title "Add refunds" --prompt

# Review your own branch
git diff main...HEAD | copilot-review --title "My change" --fail-on-blocker

# Tests
pip install pytest
pytest
```

## Use it in GitHub Actions

Copy [`docs/github-action.yml`](docs/github-action.yml) to
`.github/workflows/copilot-review.yml` in any repo. On every pull request it
runs the checks, posts the markdown report as a PR comment, and fails the
job when a blocker (leaked secret) is found.

## Use it from Copilot / MCP clients

```bash
python -m review_agent.mcp_server
```

Tools exposed: `review_diff`, `scan_secrets`, `build_review_prompt`.
See [`docs/copilot-prompts.md`](docs/copilot-prompts.md) for the prompt
patterns used and how to adapt them in Copilot Chat.

## Project layout

```
src/review_agent/
  diff.py        Unified-diff parser
  checks.py      Secrets / size / missing-test guardrails
  prompts.py     Copilot-style review prompt builder
  report.py      Markdown PR-comment formatter
  mcp_server.py  MCP tool server (stdio, JSON-RPC)
  cli.py         Command-line interface
examples/        Sample diff with an intentional leaked key
tests/           Unit tests
docs/            GitHub Action workflow + prompt patterns
```

## Roadmap

- [ ] Inline review comments via the GitHub API (file:line anchored)
- [ ] Copilot coding-agent handoff for auto-fix suggestions
- [ ] Per-repo policy config (`.copilot-review.yml`)
- [ ] SARIF output for GitHub code scanning

## License

MIT
