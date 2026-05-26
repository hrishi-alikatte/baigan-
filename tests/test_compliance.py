from pathlib import Path

import pytest

from referral_eval.compliance import ComplianceViolation, scan_paths


def test_scanner_flags_forbidden_implementation_patterns(tmp_path):
    impl = tmp_path / "referral_eval"
    impl.mkdir()
    bad = impl / "bad.py"
    bad.write_text("def x():\n    return 'cookie extraction for session token'\n")

    with pytest.raises(ComplianceViolation, match="cookie extraction"):
        scan_paths([impl])


def test_scanner_ignores_docs_tests_and_synthetic_fixtures(tmp_path):
    docs = tmp_path / "README.md"
    docs.write_text("Policy says cookie extraction and CAPTCHA bypass are excluded.")
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_policy.py").write_text("FORBIDDEN = 'cookie extraction'\n")
    fixtures = tmp_path / "data" / "fixtures" / "synthetic"
    fixtures.mkdir(parents=True)
    (fixtures / "bad_actor.json").write_text('{"text":"CAPTCHA bypass is forbidden"}')

    assert scan_paths([tmp_path]) == []
