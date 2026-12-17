import re
from pathlib import Path

from app.tools.check_rules import RULES

POLICY_DIR = Path(__file__).resolve().parent.parent / "policy_docs"
CLAUSE_HEADING = re.compile(r"^#{2,3} ([A-Z]+-\d{2}):", re.MULTILINE)


def doc_clause_ids() -> list[str]:
    ids: list[str] = []
    for path in sorted(POLICY_DIR.glob("*.md")):
        ids.extend(CLAUSE_HEADING.findall(path.read_text(encoding="utf-8")))
    return ids


def test_at_least_five_policy_docs():
    assert len(list(POLICY_DIR.glob("*.md"))) >= 5


def test_clause_ids_are_unique():
    ids = doc_clause_ids()
    assert len(ids) == len(set(ids)), ids


def test_every_rule_clause_exists_in_policy_docs():
    missing = set(RULES) - set(doc_clause_ids())
    assert not missing, f"clause ids in code but not in policy_docs/: {missing}"
