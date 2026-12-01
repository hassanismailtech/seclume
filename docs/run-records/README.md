# Verification run records

## Current batch: 2026-12-01

The batch is closed. No complete local harness pass was obtained; do not restart it as part of closeout. See [delivery status](../delivery-status.md) for the verified live/CI results and deferred work.

| Record | Result | Last observed outcome |
|---|---|---|
| [Attempt 1](2026-12-01-DESKTOP-PC3SKAU-092747-59b22d41.md) | FAIL | Layer benchmark/evaluation passed; HTTP benchmark failed; cleanup passed. |
| [Attempt 2](2026-12-01-DESKTOP-PC3SKAU-102723-d0396353.md) | FAIL | Layer benchmark/evaluation passed; HTTP benchmark failed; cleanup passed. |
| [Attempt 3](2026-12-01-DESKTOP-PC3SKAU-122055-2cc311b7.md) | FAIL | Images built; startup health failed; cleanup passed. |
| [Attempt 4](2026-12-01-DESKTOP-PC3SKAU-125641-196b38c1.md) | FAIL | Environment capture failed before container commands. |
| [Attempt 5](2026-12-01-DESKTOP-PC3SKAU-130217-94e73a4a.md) | CANCELED / nonzero | Operator stopped image building at the maintainer's closeout instruction; cleanup passed. Its FAIL summary is not a new application diagnosis. |
| [Website audit](2026-12-01-website-audit.md) | Scoped observations | Baseline mobile performance 72; completed post-fix accessibility/best-practices/SEO checks 100 each. |

## Harness usage and evidence policy

Every published performance number must cite a run record identifying the source revision, hardware, execution mode and actual command result. A benchmark is local evidence, not a production capacity claim. Quality evidence in metrics.txt remains the synthetic, project-authored evaluation; never relabel a lite-mode run as full-model accuracy.

From a clean checkout, start Docker Desktop (Linux containers) and run one of these from the repository root:

```powershell
.\scripts\local_verify.ps1
```

```sh
sh scripts/local_verify.sh
```

Prerequisites: Git, uv with the project's Python environment, Docker Engine/Compose, a POSIX shell and curl 8.4 or newer. Windows can use the shell bundled with Git for Windows. Downloads include both application images, model weights and the official Caddy test image; allow adequate disk space and time. No Python/npm dependency is added.

Ports 6379, 8000, 9000 and 8080 on loopback must be free. The harness refuses occupied ports rather than stopping an unrelated service. It uses uniquely named Compose projects, forces the mock Upstream with synthetic credentials, waits for health, benchmarks the Scrubber, runs held-out evaluation, measures 200 Proxy HTTP requests, and runs the existing synthetic agent with its verbose transcript discarded. Layer measurements run in host Python; HTTP measurements run through the containerised Proxy. Both host hardware and Docker VM resources are recorded.

The development stack is stopped before the isolated lite playground starts. A temporary Caddy sidecar shares the playground Proxy's network namespace, uses the repository Caddyfile unchanged, and publishes only an additional loopback ingress port. All seven smoke checks run through that ingress, including the quota and forged-forwarding checks. This local ingress result does not establish public DNS/TLS or external availability.

Only tracked backend working-tree files enter the build context; untracked model exports, local environment files and audit databases are excluded. A source commit and dirty state (excluding run records) are recorded. Prefer a clean source checkout for shareable evidence. Nothing is sent to a real Upstream provider.

Each run exclusively creates a new dated hostname/time/random-suffix Markdown file. An existing record is never overwritten. Any failed check returns nonzero and the record remains marked FAIL. Child build/error output and request/response transcripts are discarded; the record includes command-stage exit results, safe benchmark/evaluation output and a final summary. Cleanup runs on both success and failure, before temporary configuration is removed, and removes only that run's projects and volumes. A cleanup failure also fails the run. A forcibly terminated process or machine shutdown can prevent cleanup; inspect the recorded project prefix before manually removing leftovers.

Review the generated record, commit it on a task branch and open a PR. Cite the exact record beside any performance table or sentence. Never substitute an unexecuted harness, CI runner timing, or historical note for a new laptop measurement. Keep failed records and label reruns; do not cherry-pick a passing subset as a complete run.

The first Windows run on 2026-12-01 retained a failed HTTP benchmark and successful cleanup in [its record](2026-12-01-DESKTOP-PC3SKAU-092747-59b22d41.md). Its environment heading describes the intended 10000 ms NER timeout, but the original Compose override did not forward that setting: the Proxy used its 2000 ms default. The harness now explicitly forwards the runtime, model and timeout into the container. This discrepancy is a finding, not proof of the failure's cause. The old record is preserved unchanged.

OMP_NUM_THREADS and MKL_NUM_THREADS are recorded environment values. Existing model warm-up explicitly sets torch intra-op threads to min(4, os.cpu_count()); do not describe the environment variables as a two-thread torch cap. Current records state this qualification. The HTTP client runs on the host and measures roundtrips through the containerised Proxy.

The [second Windows run](2026-12-01-DESKTOP-PC3SKAU-102723-d0396353.md) also failed at the HTTP benchmark and cleaned up. The local benchmark profile now uses a 60000 ms NER timeout and 120-second HTTP client timeout, explicitly recorded; production defaults are unchanged. Failed benchmark records retain only a strict classification, status code and completed-request count. These diagnostics do not include error messages, headers or transcripts. Earlier unclassified failures remain unclassified; a later isolated success is not a complete harness pass.

The [third Windows attempt](2026-12-01-DESKTOP-PC3SKAU-122055-2cc311b7.md) built both images but failed local startup health and cleaned up. Later records separate build and health stages, identify their Compose project names and give the full-model maintainer profile a 300-second startup grace with a bounded 600-second wait. This is a laptop verification setting, not a production-health change or a waiver of readiness. Keep all failed attempts when reviewing a later pass.

The [fourth attempt](2026-12-01-DESKTOP-PC3SKAU-125641-196b38c1.md) failed during environment capture before running a container command. Later records include an explicit environment-capture result; a failed probe remains a nonzero run with raw child errors discarded.
