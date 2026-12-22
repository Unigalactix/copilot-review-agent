"""Deterministic review checks that run before any LLM is involved.

Guardrail-first design (a core GitHub Copilot GH-300 theme): secrets,
oversized changes, and missing tests are caught by fast, explainable rules;
the LLM prompt then focuses on design and correctness questions.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .diff import FileDiff

SECRET_PATTERNS = [
    (re.compile(r"AKIA[0-9A-Z]{16}"), "Possible AWS access key"),
    (re.compile(r"ghp_[A-Za-z0-9]{36,}"), "Possible GitHub personal access token"),
    (re.compile(r"sk-[A-Za-z0-9]{32,}"), "Possible API secret key"),
    (re.compile(r"(?i)(password|passwd|secret|api[_-]?key)\s*=\s*['\"][^'\"]{6,}['\"]"),
     "Hardcoded credential assignment"),
    (re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"), "Private key material"),
]

TEST_HINTS = ("test_", "_test.", "/tests/", "tests/", ".spec.", ".test.")


@dataclass
class Finding:
    severity: str  # "blocker" | "warning" | "info"
    file: str
    line: int | None
    message: str


def is_test_file(path: str) -> bool:
    return any(hint in path for hint in TEST_HINTS)


def run_checks(files: list[FileDiff]) -> list[Finding]:
    findings: list[Finding] = []

    for file in files:
        for lineno, text in file.added:
            for pattern, label in SECRET_PATTERNS:
                if pattern.search(text):
                    findings.append(Finding(
                        "blocker", file.path, lineno,
                        f"{label}. Move secrets to environment variables or a secret manager and rotate this value."))
            if "TODO" in text or "FIXME" in text:
                findings.append(Finding(
                    "info", file.path, lineno,
                    "New TODO/FIXME added. Link a tracking issue so it does not get lost."))

        if file.additions > 400:
            findings.append(Finding(
                "warning", file.path, None,
                f"Large change (+{file.additions} lines). Consider splitting for reviewability."))

    code_files = [f for f in files
                  if f.path.endswith((".py", ".js", ".ts", ".tsx", ".java", ".go"))
                  and not is_test_file(f.path) and not f.is_deleted]
    test_files = [f for f in files if is_test_file(f.path)]
    if code_files and not test_files:
        findings.append(Finding(
            "warning", code_files[0].path, None,
            "Code changed without any test changes. Add or update tests for the new behaviour."))

    return findings
