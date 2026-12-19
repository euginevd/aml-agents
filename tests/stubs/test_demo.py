"""`just demo` runs the proof case end to end and finishes with an SMR file for the analyst."""

import pytest
from aml_stubs.demo import main


def test_demo_runs_the_proof_case(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == 0
    out = capsys.readouterr().out
    assert "Recommendation: lodge" in out
    assert "Run status: SUCCEEDED, outcome approve" in out
    assert "SMR file ready" in out


def test_demo_closes_a_false_positive(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--scenario", "rpt_fp_business", "--decision", "close"]) == 0
    out = capsys.readouterr().out
    assert "Recommendation: close" in out and "outcome close" in out and "SMR file" not in out


def test_demo_refuses_an_unknown_scenario() -> None:
    with pytest.raises(SystemExit):
        main(["--scenario", "nope"])
