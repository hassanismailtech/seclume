# Repository map

Start with [delivery status](delivery-status.md), then the [documentation index](index.md). Read [AGENTS.md](../AGENTS.md) and [the PRD](PRD.md) before changing code. Public wording follows [CLAIMS.md](CLAIMS.md); quality measurements come from [metrics.txt](metrics.txt), and performance wording needs a run-record citation.

| Location | Responsibility |
|---|---|
| `backend/app/` | FastAPI runtime: Scrubber, Session Map, Reinjector, Upstream adapters, Wire Tap, authentication and playground boundary. |
| `backend/packs/` and `backend/data/` | Detector-pack definitions and checked-in reference data. Local model exports and databases are generated artifacts. |
| `backend/tests/` | Runtime, privacy, deployment and tooling tests; real-Redis cases remain mandatory where required. |
| `backend/scripts/` | Evaluation, benchmarking, SDK diagnostics and claims lint. |
| `frontend/` | Operator dashboard application. |
| `website/` | Public marketing site and scrub-only playground page; browser checks live in `website/tests/`. |
| `deploy/` | Isolated lite Compose profile, Caddy ingress and public configuration example. |
| `scripts/` | Maintainer verification wrappers, shared harness and external smoke script. |
| `demo/` | Approved synthetic fixtures and local demo agent. |
| `.github/` | CI, evaluation, dependency maintenance and existing publication workflows. Main merges can trigger publication. |
| `docs/` | Contracts, claims, limits, operating guides and review material. |
| `docs/run-records/` | Reviewed verification evidence, including failed and canceled attempts. |
| `NOTES.md` | Assumptions and historical decisions; current status is summarized separately. |

## Operating references

- [Configuration](configuration.md): application and public identity settings.
- [Deployment boundary](deployment.md), [GCP runbook](gcp-runbook.md) and [live record](live-playground.md): preparation, operation and observed deployment facts.
- [Security model](security-model.md) and [limitations](limitations.md): supported boundaries and remaining gaps.
- [Release checklist](release-checklist.md): a separate versioned-release gate, not proof that a deployment or release passed.
- [Reviewer on-ramp](review-in-10-minutes.md): focused entry points for review.

## Generated material

Keep environment files, credentials, model downloads, audit databases, dependency environments and build outputs out of commits. Keep request/response transcripts and Session Map contents out of reports. Commit only reviewed metadata and verification records in their designated directory.

Compatibility names remain `AEGIS_*`, `X-Aegis-*`, the `aegis` CLI and existing Redis prefixes. Repository cleanup does not require renaming those interfaces or moving working application directories.
