from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

_FORBIDDEN_PATTERNS = (
    "cookie extraction",
    "session-token extraction",
    "captcha bypass",
    "rate-limit bypass",
    "proxy rotation",
    "private linkedin endpoint",
)
_ALLOWED_PARTS = {"tests", "docs", "synthetic"}
_ALLOWED_FILENAMES = {"README.md", "README_referral_intelligence_architecture.md"}
_IMPL_SUFFIXES = {".py", ".js", ".ts", ".tsx"}


class ComplianceViolation(RuntimeError):
    pass


@dataclass(frozen=True)
class Finding:
    path: str
    pattern: str


def scan_paths(paths: list[str | Path]) -> list[Finding]:
    findings: list[Finding] = []
    for raw_path in paths:
        path = Path(raw_path)
        if path.is_file():
            candidates = [path]
        else:
            candidates = [p for p in path.rglob("*") if p.is_file()]
        for candidate in candidates:
            if _is_allowlisted(candidate):
                continue
            if candidate.suffix not in _IMPL_SUFFIXES:
                continue
            text = candidate.read_text(encoding="utf-8", errors="ignore").lower()
            for pattern in _FORBIDDEN_PATTERNS:
                if pattern in text:
                    findings.append(Finding(path=str(candidate), pattern=pattern))
    if findings:
        first = findings[0]
        raise ComplianceViolation(f"forbidden implementation pattern {first.pattern} in {first.path}")
    return findings


def _is_allowlisted(path: Path) -> bool:
    if path.name in _ALLOWED_FILENAMES:
        return True
    parts = set(path.parts)
    if parts & _ALLOWED_PARTS:
        return True
    if "fixtures" in parts and "synthetic" in parts:
        return True
    return False
