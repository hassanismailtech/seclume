# Live synthetic playground: deployment record

Observed on 2026-12-01. This is a point-in-time operator record, not an availability promise, a capacity measurement or a completed release gate. Use synthetic examples only.

- Website: [playground](https://www.seclume.tech/playground).
- API: `https://api.seclume.tech/v1/playground/scrub`.
- Public readiness status: [healthz](https://api.seclume.tech/healthz), with an empty response body.
- Operating instructions: [deployment boundary](deployment.md) and [first-time GCP runbook](gcp-runbook.md).

## Source, artifact and configuration

| Item | Recorded value |
|---|---|
| GCP project | `seclume` |
| VM / zone | `seclume-playground` / `us-central1-a` |
| Host | Ubuntu 24.04, e2-small, 30 GB balanced persistent disk, Secure Boot |
| Network | Dedicated custom VPC/subnet; no VM service account or API scopes |
| Static IPv4 | `35.184.51.47`; maintainer added the `api` A record |
| Runtime checkout | `c99ec0ec4b56b9d57ad67f138c3ecee234dd7d63` |
| Docker target / mode | `lite` / `NER_ENABLED=false` |
| SECLUME_IMAGE | `aegis:playground-c99ec0ec4b56-lite` |
| Local image ID | `sha256:cda7e29a12afe4d9b8693ccd2f14c050631ffa618fa51e6cd0863770b6868283` |
| Local image size | 271,262,094 bytes; this is not a registry digest or reproducible-build claim |
| Docker / Compose / Caddy | 29.10.1 / v5.8.1 / 2.11.9 |
| CORS origins | `https://www.seclume.tech,https://seclume.tech` |
| PLAYGROUND_HOST | `api.seclume.tech` |

The VM built the lite image from the pinned checkout. The profile starts only the Proxy and Redis. Redis has no published port or persistent volume; the Proxy publishes only on host loopback. No provider key, mock Upstream or real Upstream is configured. The unused provider address points to closed loopback port 9. The full-model synthetic accuracy table does not describe this lite deployment.

The native Caddy service uses the pinned repository Caddyfile. Its root-readable environment file supplies the hostname. The systemd override removes the packaged environment dump and reload command because the admin API is disabled. Existing access/runtime-log restrictions remain in place. The existing startup audit dependency uses temporary container storage; playground requests do not add Telemetry Events.

The Vercel `website` project has production `NEXT_PUBLIC_PLAYGROUND_API=https://api.seclume.tech`. A fresh production build at the recorded runtime revision reached READY with the existing website domains. Later website-only merges can deploy independently of the pinned API image; inspect the current Vercel deployment before attributing its source to this record.

## Observed verification

VM checks returned healthy for both Compose services, Redis `PONG`, internal readiness HTTP 200, Caddy configuration validation exit 0 and Caddy service `active`. SSH configuration validation (`sshd -t`) exited 0.

From an external Windows client, normal certificate-validated HTTPS returned:

```text
GET /healthz: 200
ssl_verify_result: 0
TLS: TLSv1.3
hostname_verified: true
certificate expires: Mar 1 08:27:25 2027 GMT
```

External TCP connection probes:

```text
22: false
80: true
443: true
6379: false
8000: false
```

The scoped web firewall allows TCP 80/443. SSH is available through IAP's source range only; it is not open to the internet. The host port checks establish reachability from this client, not an exhaustive network audit.

The repository smoke script was executed from that external client with TLS verification enabled:

```sh
sh scripts/smoke_playground.sh https://api.seclume.tech https://www.seclume.tech
```

Actual output (exit 0):

```text
PASS scrub: 200 JSON, Placeholders, no-store, allowed origin and no planted originals
PASS routes: GET / and POST /v1/chat/completions return 404
PASS CORS: disallowed-origin preflight has no Access-Control-Allow-Origin
PASS limit: 20 successful requests then request 21 returns 429 with Retry-After in one server minute
PASS forwarded: three forged X-Forwarded-For values still receive 429
PASS health: GET /healthz returns empty 200 with no-store
PASS private: readiness, metrics, docs and operational paths stay blocked; health is GET-only
```

After live requests, Redis `XLEN aegis:events` returned `0`. A real Chrome session opened the production playground, selected its existing synthetic example and submitted it. The browser reported:

```json
{"check":"production_browser_playground","ready":true,"placeholders":6,"entityRows":6,"horizontalOverflow":false}
```

No submitted message or response transcript is retained in this record. Git for Windows curl emitted its build's debug-build warning; no insecure TLS option was used.

## Operation and rollback

A Cloud Monitoring uptime check was created: `projects/seclume/uptimeCheckConfigs/seclume-playground-https-health-YVhiCRk3SiE`. It requests HTTPS `/healthz` once per minute from Iowa, Europe and Asia Pacific, requires status 200 and validates the certificate. Configuration creation succeeded; delivered notifications and a failure/recovery incident have not yet been verified. No request body or private endpoint is monitored.

At `2026-12-01T10:46:57Z`, the latest reported check passed in `usa-iowa`, `eur-belgium` and `apac-singapore`. The enabled alert policy `projects/seclume/alertPolicies/7265170464061197113` requires two failing check locations for two minutes and attaches the enabled email channel for `security@seclume.tech`. It uses Google's [native uptime-policy aggregation](https://docs.cloud.google.com/monitoring/alerts/policies-in-json), not application request telemetry. Channel configuration is verified; inbox delivery and an outage/recovery notification are unverified.

After explicit maintainer approval, only `billingbudgets.googleapis.com` was additionally enabled for the budget setup. The monthly alerts-only budget `a48d4917-671b-4234-a1dc-fd1b01eaa60b` is scoped to project `seclume` (`592819669957`), with USD 25 specified and actual-spend thresholds of 0.5, 0.9 and 1.0. A read-back confirmed the project filter, calendar month, default inclusion of credits and the same email notification channel. Default billing-role recipients were not disabled. This is not a spending cap, automatic shutdown or proof of delivered threshold notifications; see [Google's budget guidance](https://docs.cloud.google.com/billing/docs/how-to/budgets).

The maintainer owns the GCP project, DNS and Vercel production project. Check `/healthz` before changing the service. A failing health check does not justify exposing operational routes, relaxing CORS, enabling request logging or installing provider credentials.

Keep the pinned checkout and local image above until a replacement passes health and the external smoke script. Follow the runbook's [rollback procedure](gcp-runbook.md#10-rollback-and-first-deployment-shutdown): preserve the known-good environment/Compose/Caddy files and image ID, validate before restart, and re-run external checks. No prior deployed revision existed at this first launch; a successful production rollback has not been rehearsed. Redis state and quotas are ephemeral.

## Limits and follow-up evidence

- This record proves the listed observations at a point in time. It is not an uptime history, penetration test, load test, full-model deployment or completed release checklist.
- The historical predeploy report remains a dated record; later successes do not erase its failures or missing checks.
- Local full-image benchmark verification and website responsive/design verification have separate run records and PR results. Do not infer them from this live lite smoke test.
- Monitor, alert-policy and budget configuration are recorded above. Notification delivery, actual budget-threshold crossing and a failure/recovery incident remain unverified. An alerts-only budget does not stop spending; no spending cap is configured.
- Physical-phone testing, forced VM failure/recovery and rollback rehearsal remain unverified.
