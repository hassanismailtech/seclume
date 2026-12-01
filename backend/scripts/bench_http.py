"""Measure synthetic loopback Proxy-to-mock latency; print metadata only."""

import argparse
import asyncio
import json
import math
import time
import uuid
from pathlib import Path
from urllib.parse import urlsplit

import httpx

ROOT = Path(__file__).resolve().parents[2]


class BenchmarkFailure(ValueError):
    def __init__(self, kind: str, completed: int, status: int = 0):
        super().__init__(f"http_benchmark_{kind}")
        self.kind, self.completed, self.status = kind, completed, status

    def metadata(self) -> str:
        return f"HTTP benchmark failed: kind={self.kind} status={self.status} completed={self.completed}"


def percentile(samples: list[float], fraction: float) -> float:
    ordered = sorted(samples)
    position = (len(ordered) - 1) * fraction
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


async def measure(client: httpx.AsyncClient, text: str, count: int = 200) -> dict:
    elapsed, overhead = [], []
    session = "bench-" + uuid.uuid4().hex
    for _ in range(count):
        started = time.perf_counter()
        try:
            response = await client.post(
                "/v1/chat/completions",
                headers={"Authorization": "Bearer sk-synthetic-benchmark", "X-Aegis-Session": session},
                json={"model": "mock", "messages": [{"role": "user", "content": text}]},
            )
        except httpx.TimeoutException:
            raise BenchmarkFailure("timeout", len(elapsed)) from None
        except httpx.RequestError:
            raise BenchmarkFailure("transport", len(elapsed)) from None
        if response.status_code != 200:
            raise BenchmarkFailure("status", len(elapsed), response.status_code)
        try:
            value = float(response.headers["X-Aegis-Overhead-Ms"])
        except (KeyError, ValueError):
            raise BenchmarkFailure("overhead", len(elapsed)) from None
        if not math.isfinite(value) or value < 0:
            raise BenchmarkFailure("overhead", len(elapsed))
        elapsed.append((time.perf_counter() - started) * 1000)
        overhead.append(value)
    return {
        "requests": count,
        "fixture": "p01",
        "upstream": "local mock (operator-configured)",
        **{name: {f"p{int(q * 100)}_ms": round(percentile(values, q), 3)
                  for q in (0.5, 0.95, 0.99)}
           for name, values in (("http_roundtrip", elapsed), ("X-Aegis-Overhead-Ms", overhead))},
    }


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    args = parser.parse_args()
    url = urlsplit(args.base_url)
    if url.scheme != "http" or url.hostname not in {"127.0.0.1", "localhost", "::1"} or url.username or url.password or url.path not in {"", "/"} or url.query or url.fragment:
        parser.error("base URL must be a bare loopback HTTP origin")
    rows = json.loads((ROOT / "demo/prompts.json").read_text(encoding="utf-8"))
    text = next(row["text"] for row in rows if row["id"] == "p01")
    try:
        async with httpx.AsyncClient(base_url=args.base_url, trust_env=False, timeout=120) as client:
            result = await measure(client, text)
    except BenchmarkFailure as error:
        print(error.metadata())
        return 1
    except Exception:
        print("HTTP benchmark failed: kind=internal status=0 completed=0")
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
