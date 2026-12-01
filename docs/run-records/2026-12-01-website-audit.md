# Production website audit — 2026-12-01

Operator transcription of completed Lighthouse 13.6.0 JSON reports from an external Windows client. The temporary audit tool is Apache-2.0 and was installed outside the repository; application dependencies were unchanged. Full JSON reports and screenshots are retained in the operator's local Codex visualization artifacts. This is a lab observation, not a production capacity or accessibility certification.

The invocation summaries omit their operator-local output paths. Scores below were extracted from JSON; the quiet CLI did not print these score tables. The host was Windows 11 on an AMD Ryzen 3 PRO 2300U, four logical/four physical cores and 16,036,216,832 bytes of RAM, as captured in this batch's environment records.

## Baseline mobile audit

URL: `https://www.seclume.tech`; fetched `2026-12-01T12:41:54.323Z`. Default mobile form factor/throttling; Chrome headless; error reporting disabled. A local full-image build was running concurrently. The public production alias can advance after later merges; this report does not assert an immutable deployment URL.

```text
lighthouse https://www.seclume.tech --only-categories=performance,accessibility,best-practices,seo --output=json --chrome-flags=--headless=new --no-enable-error-reporting --quiet
Exit: 0
Performance: 72
Accessibility: 96
Best practices: 100
SEO: 100
```

Lighthouse warned that the test device's CPU was slower than expected and could negatively affect performance. The mobile performance target was not met; no idle-host rerun is claimed. The accessibility finding was a colour-only inline methodology link.

## Follow-up after the inline-link fix

URL: `https://www.seclume.tech`; fetched `2026-12-01T13:09:43.272Z`. The production deployment observed before this check was READY at `fabde13375e181454255fd801b2eee97b5142c57` (merged accessibility fix). The report completed before operator closeout; no further audit was started afterward.

```text
lighthouse https://www.seclume.tech --only-categories=accessibility,best-practices,seo --output=json --chrome-flags=--headless=new --no-enable-error-reporting --quiet
Exit: 0
Accessibility: 100
Best practices: 100
SEO: 100
runtimeError: null
```

Performance was not included in this follow-up. Do not combine these scores into a claimed passing full performance audit. Physical-phone testing and comprehensive manual accessibility review remain unverified.
