import subprocess
import sys
from pathlib import Path

from meetingsum.cli import DEMO_PATH, main

ROOT = Path(__file__).resolve().parents[1]


def test_demo_command_exits_zero(capsys):
    assert main(["demo"]) == 0
    out = capsys.readouterr().out
    assert "TL;DR:" in out
    assert "Decisions (3):" in out
    assert "Action items (6):" in out
    assert "Open questions (3):" in out
    assert "Segments: 5" in out


def test_demo_counts_match_ground_truth(capsys):
    assert main(["demo"]) == 0
    out = capsys.readouterr().out
    assert "Bilal: Bilal will fix the payment retry bug by Friday. [2026-12-04]" in out
    assert "Sara: I will finish the onboarding screens by Wednesday. [2026-12-02]" in out
    assert "Omar: I will draft the launch email by Thursday. [2026-12-03]" in out
    assert "Ayesha: I will book the launch review by Monday, so we can sign off the final build together. [2026-12-07]" in out


def test_subcommands_on_demo_transcript(capsys):
    for command in ("summarize", "actions", "decisions", "report", "email"):
        assert main([command, "--transcript", str(DEMO_PATH),
                     "--date", "2026-12-01"]) == 0
        out = capsys.readouterr().out
        assert out.strip()


def test_root_demo_script_runs():
    result = subprocess.run(
        [sys.executable, str(ROOT / "demo.py")],
        capture_output=True, text=True, cwd=ROOT)
    assert result.returncode == 0
    assert "Decisions (3):" in result.stdout
    assert "Action items (6):" in result.stdout


def test_summarize_respects_sentence_limit(capsys):
    assert main(["summarize", "--transcript", str(DEMO_PATH),
                 "--date", "2026-12-01", "--sentences", "2"]) == 0
    out = capsys.readouterr().out
    assert out.count("\n- ") == 2
