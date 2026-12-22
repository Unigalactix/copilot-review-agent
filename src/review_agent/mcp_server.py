"""Minimal MCP-style tool server over stdio (JSON-RPC 2.0).

Exposes the review checks as tools an AI assistant (Copilot agent mode,
Claude, VS Code) can call: `review_diff`, `scan_secrets`, and
`build_review_prompt`. Implements the core MCP methods — initialize,
tools/list, tools/call — with no third-party dependencies.

Run:  python -m review_agent.mcp_server
"""
from __future__ import annotations

import json
import sys

from .checks import run_checks
from .diff import parse_diff
from .prompts import build_review_prompt
from .report import build_report

TOOLS = [
    {
        "name": "review_diff",
        "description": "Run automated review checks on a unified diff and return a markdown report.",
        "inputSchema": {"type": "object",
                        "properties": {"diff": {"type": "string"},
                                       "pr_title": {"type": "string"}},
                        "required": ["diff"]},
    },
    {
        "name": "scan_secrets",
        "description": "Scan added lines in a unified diff for leaked secrets.",
        "inputSchema": {"type": "object",
                        "properties": {"diff": {"type": "string"}},
                        "required": ["diff"]},
    },
    {
        "name": "build_review_prompt",
        "description": "Build a Copilot-style review prompt grounded in the diff.",
        "inputSchema": {"type": "object",
                        "properties": {"diff": {"type": "string"},
                                       "pr_title": {"type": "string"}},
                        "required": ["diff"]},
    },
]


def call_tool(name: str, arguments: dict) -> str:
    files = parse_diff(arguments.get("diff", ""))
    findings = run_checks(files)
    if name == "review_diff":
        return build_report(files, findings, arguments.get("pr_title", ""))
    if name == "scan_secrets":
        blockers = [f for f in findings if f.severity == "blocker"]
        if not blockers:
            return "No secrets detected in added lines."
        return "\n".join(f"{f.file}:{f.line} {f.message}" for f in blockers)
    if name == "build_review_prompt":
        return build_review_prompt(files, findings, arguments.get("pr_title", ""))
    raise ValueError(f"Unknown tool: {name}")


def handle(request: dict) -> dict | None:
    method = request.get("method")
    request_id = request.get("id")
    if method == "initialize":
        result = {"protocolVersion": "2024-11-05",
                  "capabilities": {"tools": {}},
                  "serverInfo": {"name": "copilot-review-agent", "version": "1.0.0"}}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        params = request.get("params", {})
        text = call_tool(params.get("name", ""), params.get("arguments", {}))
        result = {"content": [{"type": "text", "text": text}]}
    elif method == "notifications/initialized":
        return None
    else:
        return {"jsonrpc": "2.0", "id": request_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"}}
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        response = handle(json.loads(line))
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
