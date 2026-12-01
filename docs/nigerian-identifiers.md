# Nigerian identifier catalogue

## How to read this

**Covered** means a current EntityType detector and a measured row in [metrics.txt](metrics.txt) exist. It does not mean every valid identifier is detected, that identity is authenticated, or that every issuer format has been verified. The public lite playground uses patterns and the name gazetteer; the metrics below used GLiNER as well and are not lite-mode accuracy measurements.

All issuer-format entries are **unverified**: official source URLs and verification dates are intentionally blank in the [machine-readable catalogue](identifier-coverage.json). Proposed formats are investigation notes, not issuer specifications. Verify official sources before publishing format claims or adding fixtures/validators. No new detector is added here.

Accuracy is copied only from the 2026-10-28, 220-sentence synthetic, project-authored evaluation in [metrics.txt](metrics.txt). It is not an independent audit. PERSON over-redacts: both precision and recall are shown. Other categories are **not measured**; incidental matches by another detector do not establish coverage.

| Identifier | Issuer | Format (unverified) | Validation / checksum | Rule-detectable | Current coverage | Measured accuracy | Official source / date |
|---|---|---|---|---|---|---|---|
| Bank Verification Number | CBN / NIBSS | 11 digits; issuer format unverified | No public checksum verified | Yes; unlabelled non-phone 11-digit runs default to BVN | covered | Precision 100.0%; recall 100.0%; TP 60/60 ([metrics.txt](metrics.txt), `BVN` row) | unverified; source/date blank |
| National Identification Number | NIMC | 11 digits; issuer format unverified | No public checksum verified | Yes; NIN label in preceding context | covered | Precision 100.0%; recall 100.0%; TP 36/36 ([metrics.txt](metrics.txt), `NIN` row) | unverified; source/date blank |
| Virtual NIN | NIMC | Alphanumeric; length and permitted characters unverified | Unverified | Potential pattern; unverified | not covered | not measured | unverified; source/date blank |
| NUBAN account number | CBN / banks | 10 digits; issuer format unverified | Code validates a check digit with a known bank code; explicit account labels bypass validation | Yes; account label or validated named-bank context | covered | Precision 100.0%; recall 100.0%; TP 100/100 ([metrics.txt](metrics.txt), `ACCOUNT_NO` row) | unverified; source/date blank |
| Phone number | NCC / operators | National and +234 forms; current regex is not a complete numbering plan | Prefix/format checks only; no ownership verification | Yes; national/international prefix or phone context | covered | Precision 100.0%; recall 100.0%; TP 60/60 ([metrics.txt](metrics.txt), `PHONE` row) | unverified; source/date blank |
| Email address | Email provider / domain operator | Current ASCII-oriented email regex; not a complete address standard | No deliverability or ownership verification | Yes; current regex | covered | Precision 100.0%; recall 100.0%; TP 48/48 ([metrics.txt](metrics.txt), `EMAIL` row) | unverified; source/date blank |
| Person name | Not applicable | Free text; language coverage is not established by the evaluation | No identity verification | Gazetteer plus optional GLiNER model; not rule-only | covered | Precision 61.9%; recall 96.9%; TP 190/196 ([metrics.txt](metrics.txt), `PERSON` row) | unverified; source/date blank |
| Payment card number (PAN) | Card schemes / issuers | Card-scheme lengths and prefixes unverified | Luhn applicability unverified against issuer sources | Potential pattern and checksum; no dedicated detector | not covered | not measured | unverified; source/date blank |
| Tax Identification Number | Tax authorities | Current formats and relationship to NIN unverified | Unverified | Potential labelled pattern; unverified | not covered | not measured | unverified; source/date blank |
| CAC registration number (RC, BN, IT) | Corporate Affairs Commission | Prefixes and digit lengths unverified | Unverified | Potential prefixed pattern; unverified | not covered | not measured | unverified; source/date blank |
| Passport number | Nigeria Immigration Service | Letter/digit format unverified | Unverified | Potential pattern; ambiguity unmeasured | not covered | not measured | unverified; source/date blank |
| Driver's licence number | FRSC | Alphanumeric format unverified | Unverified | Potential pattern; ambiguity unmeasured | not covered | not measured | unverified; source/date blank |
| Voter's identification number | INEC | Length and character set unverified | Unverified | Potential pattern; ambiguity unmeasured | not covered | not measured | unverified; source/date blank |
| Pension RSA PIN | PenCom / pension administrators | Prefix and length unverified | Unverified | Potential prefixed pattern; unverified | not covered | not measured | unverified; source/date blank |
| Vehicle registration plate | FRSC / states | Jurisdiction and vehicle-class formats unverified | Unverified | Potential pattern; ambiguity unmeasured | not covered | not measured | unverified; source/date blank |
| Health insurance ID | NHIA | Scheme-specific formats unverified | Unverified | Requires verified partner formats | not covered | not measured | unverified; source/date blank |
| HMO enrollee, policy or hospital folder number | Provider / hospital | Provider-specific; no shared format verified | Unverified | Requires verified partner formats | not covered | not measured | unverified; source/date blank |
| Date of birth | Not applicable | Multiple date representations; quasi-identifier | Calendar validity does not establish identity | Context-sensitive; no dedicated detector | not covered | not measured | unverified; source/date blank |
| Street address and postcode | NIPOST / address holder | Free text; postcode format unverified | Unverified | Context/model needed; city names deliberately remain | not covered | not measured | unverified; source/date blank |
| NYSC call-up number | NYSC | Batch and identifier format unverified | Unverified | Potential pattern; unverified | not covered | not measured | unverified; source/date blank |
| JAMB registration number | JAMB | Digit/letter format unverified | Unverified | Potential pattern; unverified | not covered | not measured | unverified; source/date blank |
| Student matriculation or staff number | Institution / employer | Institution-specific | Unverified | Requires verified institution formats | not covered | not measured | unverified; source/date blank |
| SIM ICCID and IMEI | Operators / device manufacturers | Lengths and allocation rules unverified | Checksum applicability unverified | Potential pattern/checksum; no dedicated detector | not covered | not measured | unverified; source/date blank |
| IP address and device identifier | Network / device operator | IPv4, IPv6 and provider-specific device identifiers | Format validation is not identity verification | Potential parsing; no dedicated detector | not covered | not measured | unverified; source/date blank |
| Health and other sensitive categories | Not applicable | Free-text diagnoses, religion and ethnicity; not a single identifier format | Not applicable | Context/model needed; no dedicated detector | not covered | not measured | unverified; source/date blank |

## Measurement and verification changes

Confirm issuer specifications with a source URL and verification date before changing a format status. Add focused fixtures and validators in a separate reviewed task; measure the detector before changing coverage. Card numbers, CAC numbers and TIN are candidates for later work, not scheduled or implemented detectors. Provider-specific health/institution identifiers need partner specifications. Cross-country packs are separate future work.

The [claims register](CLAIMS.md) and [limitations](limitations.md) govern public wording. This catalogue does not expand the supported request surfaces or the Scrubber contract.
