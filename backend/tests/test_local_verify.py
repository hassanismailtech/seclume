"""Maintainer harness records failures safely and cleans up before config removal."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

spec = importlib.util.spec_from_file_location("local_verify", Path(__file__).resolve().parents[2] / "scripts/local_verify.py")
verify = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)


def test_record_does_not_overwrite_existing_evidence(tmp_path: Path) -> None:
    path = tmp_path / "record.md"
    path.write_text("previous evidence")
    with pytest.raises(FileExistsError):
        verify.Record(path)
    assert path.read_text() == "previous evidence"


def test_environment_probe_failure_is_recorded_without_raw_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def unavailable():
        raise subprocess.CalledProcessError(1, ["hardware-probe"], output="private-fixture-output", stderr="private-fixture-error")

    monkeypatch.setattr(verify, "hardware", unavailable)
    monkeypatch.setattr(sys, "argv", ["local_verify", "--output-dir", str(tmp_path)])
    assert verify.main() == 1
    text = next(tmp_path.glob("*.md")).read_text()
    assert "| Host environment capture | 1 |" in text
    assert "Overall: FAIL" in text
    assert "private-fixture" not in text


@pytest.mark.parametrize(("metadata", "exit_code"), [(False, 0), (False, 7), (True, 7)])
def test_child_transcripts_and_errors_are_never_retained(tmp_path: Path, metadata: bool, exit_code: int, capsys: pytest.CaptureFixture) -> None:
    record = verify.Record(tmp_path / "record.md")
    command = [sys.executable, "-c", f"import sys; print('private-fixture-input'); print('private-fixture-error',file=sys.stderr); sys.exit({exit_code})"]
    if exit_code:
        with pytest.raises(verify.CheckFailed):
            record.run("safe-step", command, verify.environment(), metadata=metadata)
    else:
        assert record.run("safe-step", command, verify.environment()) == ""
    record.close(exit_code == 0)
    assert "private-fixture" not in (tmp_path / "record.md").read_text()
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("failed_stage", ["Build development images", "Start and wait for development health"])
def test_build_failure_cleans_up_while_temporary_config_still_exists(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, failed_stage: str) -> None:
    seen = []

    def run(self, name, args, env, **kwargs):
        if name == "Source commit":
            return "f" * 40
        if name == "Build development images":
            override = json.loads(Path(args[args.index("-f", args.index("-f") + 1) + 1]).read_text())
            configured = override["services"]["aegis"]["environment"]
            assert configured["NER_TIMEOUT_MS"] == env["NER_TIMEOUT_MS"] == "60000"
            assert configured["NER_RUNTIME"] == "torch"
            assert override["services"]["aegis"]["healthcheck"] == {"start_period": "300s"}
        if name == "Start and wait for development health":
            assert args[-2:] == ["--wait-timeout", "600"]
            assert kwargs["timeout"] == 720
        if name == failed_stage:
            raise verify.CheckFailed(name)
        if name == "Fallback Compose cleanup":
            configs = [Path(args[index + 1]) for index, value in enumerate(args) if value == "-f"]
            assert all(path.is_file() for path in configs)
            seen.append(name)
        return ""

    class UnusedPort:
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def settimeout(self, timeout): pass
        def connect_ex(self, address): return 1

    monkeypatch.setattr(verify.Record, "run", run)
    monkeypatch.setattr(verify, "hardware", lambda: {"os": "test"})
    monkeypatch.setattr(verify.subprocess, "run", lambda *args, **kwargs: SimpleNamespace(stdout=b"", returncode=0))
    monkeypatch.setattr(verify.socket, "socket", UnusedPort)
    monkeypatch.setattr(sys, "argv", ["local_verify", "--output-dir", str(tmp_path)])
    assert verify.main() == 1
    assert seen == ["Fallback Compose cleanup"]
    assert "Overall: FAIL" in next(tmp_path.glob("*.md")).read_text()


def test_provider_credentials_and_overrides_are_not_inherited(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("UPSTREAM_API_KEY", "private-fixture-key")
    monkeypatch.setenv("UPSTREAM_BASE_URL", "https://provider.invalid/v1")
    monkeypatch.setenv("AEGIS_KEYS_FILE", "/private-fixture-file")
    monkeypatch.setenv("OPENAI_API_KEY", "private-fixture-key")
    env = verify.environment()
    assert env["UPSTREAM_API_KEY"] == ""
    assert env["UPSTREAM_BASE_URL"] == "http://mock-upstream:9000/v1"
    assert "AEGIS_KEYS_FILE" not in env
    assert env["OPENAI_API_KEY"] == "sk-synthetic-local-verification"


@pytest.mark.parametrize("message", ["HTTP benchmark failed: kind=status status=503 completed=2", "HTTP benchmark failed: kind=private-fixture status=503 completed=2", "HTTP benchmark failed: kind=status status=503 completed=2\nprivate-fixture-error"])
def test_failed_benchmark_retains_only_strict_metadata(tmp_path: Path, message: str) -> None:
    record = verify.Record(tmp_path / "record.md")
    command = [sys.executable, "-c", f"import sys; print({message!r}); sys.exit(1)"]
    with pytest.raises(verify.CheckFailed):
        record.run("HTTP benchmark", command, verify.environment(), metadata=True)
    record.close(False)
    text = (tmp_path / "record.md").read_text()
    assert "private-fixture" not in text
    if "private-fixture" not in message:
        assert message in text
