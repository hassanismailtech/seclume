"""Maintainer-only Docker verification; records metadata, never transcripts."""

import argparse
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import ProxyHandler, build_opener

ROOT = Path(__file__).resolve().parents[1]


class CheckFailed(Exception):
    pass


class Record:
    def __init__(self, path: Path):
        self.path = path
        self.stream = path.open("x", encoding="utf-8", newline="\n")
        self.steps: list[tuple[str, int]] = []

    def write(self, text: str) -> None:
        self.stream.write(text + "\n")
        self.stream.flush()

    def run(self, name: str, args: list[str], env: dict, *, metadata: bool = False, timeout: int = 1800) -> str:
        try:
            result = subprocess.run(args, cwd=ROOT, env=env, stdout=subprocess.PIPE if metadata else subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", timeout=timeout)
            code = result.returncode
        except (OSError, subprocess.TimeoutExpired):
            self.steps.append((name, 1))
            self.write(f"\n### {name}\n\nFailed to execute or exceeded its bounded timeout. No child output retained.")
            raise CheckFailed(name) from None
        self.steps.append((name, code))
        self.write(f"\n### {name}\n\nExit: {code}.")
        if metadata and code == 0:
            self.write("\n```text\n" + result.stdout.strip() + "\n```")
        if code:
            if metadata and re.fullmatch(r"HTTP benchmark failed: kind=(?:status|overhead|timeout|transport|internal) status=(?:0|[1-5]\d{2}) completed=(?:\d|[1-9]\d|1\d\d|200)\n?", result.stdout):
                self.write("\n" + result.stdout.strip())
            raise CheckFailed(name)
        return result.stdout or ""

    def close(self, success: bool) -> None:
        self.write("\n## Summary\n\n| Check | Exit |\n|---|---|")
        for name, code in self.steps:
            self.write(f"| {name} | {code} |")
        self.write(f"\nOverall: {'PASS' if success else 'FAIL'}. No request/response transcripts retained.")
        self.stream.close()


def environment() -> dict:
    env = {key: value for key, value in os.environ.items() if not key.startswith(("AEGIS_", "UPSTREAM_", "PLAYGROUND_", "NER_", "OPENAI_", "ANTHROPIC_"))}
    env.update(PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1", OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", NER_ENABLED="true", NER_RUNTIME="torch", NER_TIMEOUT_MS="60000", NER_MODEL="urchade/gliner_small-v2.1", UPSTREAM_BASE_URL="http://mock-upstream:9000/v1", UPSTREAM_API_KEY="", UPSTREAM_MODEL_OVERRIDE="", AEGIS_DEMO_TOKEN="", AEGIS_TICKET_SECRET="", OPENAI_API_KEY="sk-synthetic-local-verification", CORS_ORIGINS="http://127.0.0.1:3001", PLAYGROUND_ENABLED="false", AEGIS_URL="http://127.0.0.1:8000", REDIS_URL="redis://127.0.0.1:6379/0")
    return env


def hardware() -> dict:
    data = {"os": platform.platform(), "python": platform.python_version(), "logical_cpus": os.cpu_count()}
    if os.name == "nt":
        result = subprocess.run(["powershell.exe", "-NoProfile", "-Command", "$cpu=Get-CimInstance Win32_Processor; $mem=Get-CimInstance Win32_ComputerSystem; @{model=@($cpu.Name); physical_cores=($cpu|Measure-Object NumberOfCores -Sum).Sum; ram_bytes=$mem.TotalPhysicalMemory}|ConvertTo-Json -Compress"], capture_output=True, text=True, check=True, timeout=30)
        data.update(json.loads(result.stdout))
    else:
        cpu = Path("/proc/cpuinfo").read_text() if Path("/proc/cpuinfo").exists() else ""
        memory = Path("/proc/meminfo").read_text() if Path("/proc/meminfo").exists() else ""
        data.update(model=next((line.split(":", 1)[1].strip() for line in cpu.splitlines() if line.startswith("model name")), platform.processor() or "not recorded"), physical_cores=len(set(re.findall(r"physical id\s*:\s*(\d+)\n.*?core id\s*:\s*(\d+)", cpu, re.S))) or "not recorded", ram_bytes=int(re.search(r"MemTotal:\s*(\d+)", memory)[1]) * 1024 if memory else "not recorded")
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "docs/run-records")
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    host = re.sub(r"[^A-Za-z0-9_-]", "_", socket.gethostname())
    args.output_dir.mkdir(parents=True, exist_ok=True)
    record = Record(args.output_dir / f"{now:%Y-%m-%d}-{host}-{now:%H%M%S}-{uuid.uuid4().hex[:8]}.md")
    env = environment()
    identity = "seclume-verify-" + uuid.uuid4().hex[:12]
    normal = ["docker", "compose", "--project-name", identity, "-f", str(ROOT / "docker-compose.yml")]
    isolated = ["docker", "compose", "--project-name", identity + "-playground", "-f", str(ROOT / "deploy/compose.playground.yml")]
    cleanup: list[list[str]] = []
    success = False
    workspace = tempfile.TemporaryDirectory(prefix="seclume-verify-")
    record.write(f"# Local verification run\n\nUTC: {now.isoformat()}\n\nStatus is recorded in the final summary. Measurements are local, synthetic and project-authored; they are not independent evaluation or production capacity. HTTP requests originate on the host and traverse the containerised Proxy; the Scrubber benchmark/evaluation use the host Python environment.\n")
    record.write(f"Compose projects: {identity} and {identity}-playground. Local full-model startup grace=300s; health wait bounded at 600s. Production health settings unchanged.\n")
    try:
        try:
            host_hardware = hardware()
        except (OSError, subprocess.SubprocessError, ValueError):
            record.steps.append(("Host environment capture", 1))
            record.write("\n### Host environment capture\n\nExit: 1. Probe unavailable; no raw child error retained.")
            raise CheckFailed("host_environment_capture") from None
        record.steps.append(("Host environment capture", 0))
        record.write("## Environment\n\nHost and development-container OMP_NUM_THREADS=2 and MKL_NUM_THREADS=2. Existing torch warm-up overrides its intra-op thread count to min(4, os.cpu_count()); these variables are not a two-thread torch cap. NER runtime=torch, enabled=true, local benchmark timeout=60000 ms (production default unchanged). HTTP client timeout=120s.\n\n```json\n" + json.dumps(host_hardware, indent=2) + "\n```")
        commit = record.run("Source commit", ["git", "rev-parse", "HEAD"], env, metadata=True).strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", ".", ":!docs/run-records"], cwd=ROOT, capture_output=True, check=True).stdout
        record.write(f"\nDirty checkout excluding run records: {bool(dirty)}.")
        record.run("uv version", ["uv", "--version"], env, metadata=True)
        record.run("Docker client/server versions", ["docker", "version", "--format", "{{.Client.Version}} / {{.Server.Version}}"], env, metadata=True)
        record.run("Compose version", ["docker", "compose", "version"], env, metadata=True)
        record.run("Docker VM resources", ["docker", "info", "--format", "CPUs={{.NCPU}} RAM_bytes={{.MemTotal}} OS={{.OperatingSystem}}"], env, metadata=True)
        for port in (6379, 8000, 9000, 8080):
            with socket.socket() as probe:
                probe.settimeout(1)
                if probe.connect_ex(("127.0.0.1", port)) == 0:
                    raise CheckFailed("required_loopback_port_in_use")
        env["SECLUME_IMAGE"] = "aegis:verify-" + commit[:12]
        directory = workspace.name
        temporary = Path(directory)
        # Copy tracked working-tree files only: local models/audit files never enter an image.
        tracked = subprocess.run(["git", "ls-files", "-z", "backend"], cwd=ROOT, check=True, capture_output=True).stdout.decode().split("\0")
        for name in filter(None, tracked):
            source = ROOT / name
            target = temporary / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        context = str(temporary / "backend")
        build_override = temporary / "build.json"
        build_override.write_text(json.dumps({"services": {key: {"build": {"context": context}, "environment": {"OMP_NUM_THREADS": "2", "MKL_NUM_THREADS": "2"}} for key in ("aegis", "mock-upstream")}}))
        override_data = json.loads(build_override.read_text())
        override_data["services"]["aegis"]["environment"].update({key: env[key] for key in ("NER_RUNTIME", "NER_MODEL", "NER_TIMEOUT_MS")})
        override_data["services"]["aegis"]["healthcheck"] = {"start_period": "300s"}
        build_override.write_text(json.dumps(override_data))
        normal += ["-f", str(build_override)]
        cleanup.append(normal)
        record.run("Development Compose configuration", normal + ["config", "--quiet"], env)
        record.run("Build development images", normal + ["build", "aegis", "mock-upstream"], env, timeout=3600)
        record.run("Start and wait for development health", normal + ["up", "-d", "--no-build", "--wait", "--wait-timeout", "600"], env, timeout=720)
        for name, script in (("Scrubber layer benchmark", "bench_scrub.py"), ("Held-out evaluation", "eval_heldout.py"), ("HTTP Proxy-to-mock benchmark (200 requests)", "bench_http.py")):
            record.run(name, [sys.executable, str(ROOT / "backend/scripts" / script)], env, metadata=True)
        record.run("Synthetic demo agent (transcripts discarded)", [sys.executable, str(ROOT / "demo/agent.py")], env)
        record.run("Stop development stack", normal + ["down", "--volumes", "--remove-orphans"], env, timeout=120)
        env.update(NER_ENABLED="false", SECLUME_IMAGE="aegis:verify-" + commit[:12] + "-lite")
        caddy = temporary / "Caddyfile"
        shutil.copyfile(ROOT / "deploy/Caddyfile", caddy)
        override = temporary / "playground.json"
        override.write_text(json.dumps({"services": {"aegis": {"build": {"context": context}, "ports": ["127.0.0.1:8080:8080"]}, "caddy": {"image": "caddy:2.11.9-alpine", "network_mode": "service:aegis", "environment": {"PLAYGROUND_HOST": "http://127.0.0.1:8080"}, "volumes": [{"type": "bind", "source": str(caddy), "target": "/etc/caddy/Caddyfile", "read_only": True}]}}}))
        isolated += ["-f", str(override)]
        env["PLAYGROUND_HOST"] = "http://127.0.0.1:8080"
        cleanup.append(isolated)
        record.run("Playground Compose configuration", isolated + ["config", "--quiet"], env)
        record.run("Build and wait for playground health", isolated + ["up", "-d", "--build", "--wait", "--wait-timeout", "180"], env, timeout=3600)
        opener = build_opener(ProxyHandler({}))
        for attempt in range(30):
            try:
                with opener.open("http://127.0.0.1:8080/healthz", timeout=2) as ready:
                    if ready.status == 200 and ready.read() == b"":
                        break
            except OSError:
                pass
            time.sleep(1)
        else:
            raise CheckFailed("local_ingress_health")
        shell = shutil.which("sh")
        if not shell and os.name == "nt":
            candidate = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Git/bin/bash.exe"
            shell = str(candidate) if candidate.is_file() else None
        if not shell:
            raise CheckFailed("posix_shell_missing")
        record.run("Seven ingress smoke checks", [shell, str(ROOT / "scripts/smoke_playground.sh"), "http://127.0.0.1:8080", env["CORS_ORIGINS"]], env, metadata=True, timeout=180)
        # Cleanup must run while the temporary Compose/config files still exist.
        for compose in reversed(cleanup):
            record.run("Compose cleanup", compose + ["down", "--volumes", "--remove-orphans"], env, timeout=120)
        cleanup.clear()
        success = True
    except (CheckFailed, OSError, subprocess.SubprocessError, ValueError):
        record.write("\nVerification failed. No raw child error output or transcript retained.")
    finally:
        for compose in reversed(cleanup):
            try:
                record.run("Fallback Compose cleanup", compose + ["down", "--volumes", "--remove-orphans"], env, timeout=120)
            except CheckFailed:
                success = False
        workspace.cleanup()
        record.close(success)
    print(f"Local verification {'PASS' if success else 'FAIL'}; record: {record.path}")
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
