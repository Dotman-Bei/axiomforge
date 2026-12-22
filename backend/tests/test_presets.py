# backend/tests/test_presets.py
from axiomforge.engine.presets import (
    get_preset,
    list_presets,
    normalize_policy_text,
)


def test_three_presets_exist_with_curated_adversarial_cases() -> None:
    presets = list_presets()
    assert [p.preset_key for p in presets] == [
        "deal-desk",
        "credit-underwriting",
        "data-access",
    ]
    for preset in presets:
        assert preset.title
        assert preset.clause_count >= 12
        assert len(preset.policy_text) > 400
        assert len(preset.adversarial_cases) == 3
        assert "\r" not in preset.policy_text
        assert get_preset(preset.preset_key) == preset
    assert get_preset("does-not-exist") is None


def test_normalize_policy_text_only_canonicalizes_line_endings() -> None:
    raw = "Line 1  with spaces\r\nLine 2\rLine 3\n"
    assert normalize_policy_text(raw) == "Line 1  with spaces\nLine 2\nLine 3\n"
