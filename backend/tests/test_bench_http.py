"""Benchmark samples and failure output never include synthetic payloads."""

import math

import httpx
import pytest

from scripts.bench_http import BenchmarkFailure, measure, percentile


def test_percentiles_interpolate_without_changing_samples() -> None:
    values = [3.0, 1.0, 2.0, 4.0]
    assert percentile(values, 0.5) == 2.5
    assert percentile(values, 0.95) == pytest.approx(3.85)
    assert percentile(values, 0.99) == pytest.approx(3.97)
    assert values == [3.0, 1.0, 2.0, 4.0]


@pytest.mark.asyncio
async def test_real_http_transport_collects_200_samples_without_body_output(capsys: pytest.CaptureFixture) -> None:
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(200, headers={"X-Aegis-Overhead-Ms": "2.5"}, text="sensitive-fixture-reply")

    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000", transport=httpx.MockTransport(handler)) as client:
        result = await measure(client, "sensitive-fixture-input")
    assert len(calls) == result["requests"] == 200
    assert {request.url.path for request in calls} == {"/v1/chat/completions"}
    assert len({request.headers["X-Aegis-Session"] for request in calls}) == 1
    assert result["X-Aegis-Overhead-Ms"] == {"p50_ms": 2.5, "p95_ms": 2.5, "p99_ms": 2.5}
    assert all(math.isfinite(value) and value >= 0 for value in result["http_roundtrip"].values())
    assert "sensitive-fixture" not in str(result)
    assert capsys.readouterr().out == ""


@pytest.mark.asyncio
async def test_failure_records_completed_count_and_status_without_response_values() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(200 if calls < 3 else 503, headers={"X-Aegis-Overhead-Ms": "2"}, text="private-fixture-reply")

    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000", transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(BenchmarkFailure) as failure:
            await measure(client, "private-fixture-input")
    assert failure.value.metadata() == "HTTP benchmark failed: kind=status status=503 completed=2"


@pytest.mark.parametrize(("exception", "kind"), [(httpx.ReadTimeout, "timeout"), (httpx.RemoteProtocolError, "transport")])
@pytest.mark.asyncio
async def test_transport_errors_never_echo_exception_values(exception, kind: str) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise exception("private-fixture-error", request=request)

    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000", transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(BenchmarkFailure) as failure:
            await measure(client, "private-fixture-input")
    assert failure.value.metadata() == f"HTTP benchmark failed: kind={kind} status=0 completed=0"


@pytest.mark.parametrize(("status", "header"), [(503, "2"), (200, None), (200, "NaN"), (200, "inf"), (200, "-1"), (200, "private-fixture-header")])
@pytest.mark.asyncio
async def test_failure_is_metadata_only(status: int, header: str | None, capsys: pytest.CaptureFixture) -> None:
    headers = {} if header is None else {"X-Aegis-Overhead-Ms": header}
    transport = httpx.MockTransport(lambda _: httpx.Response(status, headers=headers, text="private-fixture-reply"))
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000", transport=transport) as client:
        with pytest.raises(ValueError, match="^http_benchmark_(status|overhead)$"):
            await measure(client, "private-fixture-input", count=1)
    assert capsys.readouterr().out == ""
