"""Guard: azure-to-aws gives the Terraform `environment` one defined source.

Clarify Q-A2 records `global.environment_scope`, preferring a value the source declares
over the name-pattern heuristic and recording `["default"]` when neither yields anything.
The preferences schema documents those values, and Generate Step 2 derives the
`environment` variable default from them in a fixed order, falling back to `production`.
`migration_summary.environment` is `var.environment`. These tests anchor on structural
substrings, not wording.
"""
from __future__ import annotations

from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
SKILL = PLUGIN_ROOT / "skills" / "azure-to-aws"
REFS = SKILL / "references"
CLARIFY_GLOBAL = REFS / "phases" / "clarify" / "clarify-global.md"
SCHEMA = REFS / "shared" / "schema-preferences.md"
GENERATE_INFRA = REFS / "phases" / "generate" / "generate-artifacts-infra.md"


def _read(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def _section(text: str, start: str, end: str) -> str:
    assert start in text, start
    body = text.split(start, 1)[1]
    assert end in body, end
    return body.split(end, 1)[0]


def _step2(text: str) -> str:
    return _section(text, "## Step 2:", "## Step 3:")


def test_generate_step2_environment_precedence_order() -> None:
    step2 = _step2(_read(GENERATE_INFRA))
    assert "The `environment` default" in step2
    first = step2.index("exactly one value in `environment_scope.value` other than `default`")
    second = step2.index("one consistent environment value the discovered source declares")
    third = step2.index("otherwise `production`")
    assert first < second < third
    # The second step reuses Q-A2's rules rather than restating a different set.
    assert "`clarify-global.md` Q-A2" in step2


def test_generate_step2_names_where_the_value_came_from_and_never_invents() -> None:
    step2 = _step2(_read(GENERATE_INFRA))
    assert "`terraform.tfvars.example`" in step2
    assert "name where the value came from" in step2
    assert "With several scope values, use `production`" in step2
    assert "Never invent a value" in step2


def test_source_with_no_declared_environment_resolves_to_production() -> None:
    # A source with no declared value and no matching name pattern: Q-A2 records
    # `["default"]`, Step 2's first rule skips `default`, its second rule finds nothing
    # declared, so the third rule gives `production` and the comment says why.
    qa2 = _section(_read(CLARIFY_GLOBAL), "### Q-A2", "### Q-A3")
    assert '`value: ["default"]`' in qa2
    assert "*no environment identified*" in qa2

    step2 = _step2(_read(GENERATE_INFRA))
    assert "other than `default`" in step2
    declared = step2.index("one consistent environment value the discovered source declares")
    fallback = step2.index("otherwise `production`")
    assert declared < fallback
    assert "no environment identified; defaulted to production" in step2

    defaults = _section(_read(SCHEMA), "## Non-obvious defaults", "## Status")
    assert '`["default"]` means no environment identified' in defaults
    assert "`production`" in defaults


def test_generate_inputs_point_at_environment_scope() -> None:
    inputs = _section(_read(GENERATE_INFRA), "## Inputs", "## Output structure")
    assert "`global.environment_scope`" in inputs


def test_migration_summary_environment_is_var_environment() -> None:
    step4 = _section(_read(GENERATE_INFRA), "## Step 4:", "## Step 5:")
    assert "`migration_summary`" in step4
    assert "`migration_summary.environment = var.environment`" in step4


def test_schema_documents_default_token_and_generate_derivation() -> None:
    text = _read(SCHEMA)
    defaults = _section(text, "## Non-obvious defaults", "## Status")
    assert "`global.environment_scope`" in defaults
    assert '`["default"]` means no environment identified' in defaults
    assert "`generate-artifacts-infra.md` § Step 2" in defaults
    assert "`production`" in defaults


def test_clarify_qa2_prefers_declared_value_over_name_patterns() -> None:
    text = _read(CLARIFY_GLOBAL)
    qa2 = _section(text, "### Q-A2", "### Q-A3")
    declared = qa2.index("A declared environment value takes precedence over the name-pattern heuristic")
    fallback = qa2.index("Name patterns are the fallback")
    none_found = qa2.index('`value: ["default"]`')
    assert declared < fallback < none_found
    assert 'variable "environment"' in qa2
    assert "*no environment identified*" in qa2
    # tfvars is read for one key only, under Discover's secret rule.
    assert "read only that one key" in qa2
    assert "`discover-iac.md` § Step 5" in qa2


def test_clarify_consumer_table_names_generate_step2() -> None:
    consumers = _section(_read(CLARIFY_GLOBAL), "## Who consumes these", "## Status")
    assert "`environment_scope`" in consumers
    assert "`generate-artifacts-infra.md` § Step 2" in consumers
