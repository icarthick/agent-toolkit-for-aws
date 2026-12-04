"""Knowledge-base reference links to aws.amazon.com/startups are absolute URLs.

The learn articles are snapshots of aws.amazon.com/startups pages. A site-relative target such
as `](/startups/learn)` resolves against the filesystem root inside the plugin and on GitHub, so
every link into the AWS Startups site carries the full `https://aws.amazon.com/startups/` origin.
"""
from __future__ import annotations

from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
REFERENCES = PLUGIN_ROOT / "skills" / "knowledge-base-for-startups" / "references"
SITE_RELATIVE = "](/startups/"


def test_references_exist():
    assert any(REFERENCES.rglob("*.md")), f"no Markdown files under {REFERENCES}"


def test_no_site_relative_startups_links():
    offenders = [
        f"{path.relative_to(PLUGIN_ROOT)}:{number}: {line.strip()}"
        for path in sorted(REFERENCES.rglob("*.md"))
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1)
        if SITE_RELATIVE in line
    ]
    assert not offenders, (
        "site-relative /startups/ link targets found; use https://aws.amazon.com/startups/... instead:\n"
        + "\n".join(offenders)
    )
