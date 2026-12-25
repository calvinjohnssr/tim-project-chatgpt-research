# CG-DEV-003 — Implementation B partial checkpoint 02

**Disposition: PARTIAL_NOT_READY_FOR_EXCHANGE.** This checkpoint advances B without opening Implementation A's code or results. No remote repository write was performed by the checker. The four disclosed corrected-production tally totals were already known before B, as recorded in the frozen addendum; this work is not fully blinded on those values. The commit-before-exchange rule remains in force for A's undisclosed material.

## Reproduce

Use Python 3.12 or later, standard library only. From this directory:

```bash
python negative_fixtures.py
python implementation_b.py
```

Both programs verify all 16 frozen input SHA-256 identities before consuming them. They operate on copied files. The calculator does not import or execute the frozen production generator; it parses limited literal expressions from its AST and implements calculations independently. `retrieve_inputs.py` and `retrieve_rendered.py` retain the acquisition routes; the included snapshots mean network access is unnecessary to rerun this checkpoint. Re-fetching live pages changes the capture, so it must be a separately identified run.

## Completed scope

- Verified all 16 manifest-listed frozen inputs against their published byte counts and full SHA-256 values, retrieved at operative commit `598ba788bb72b911e32d40fc9690b2380d6cf24f`. The frozen package's authoritative local byte identities remain those in its original manifest; this later retrieval commit does not move the freeze.
- Recomputed A1–A8 and B1–B8 from the frozen data.
- Extracted B11 and C1–C5 directly from the frozen generator. These are constants and prose, not newly verified cosmological results.
- Retrieved the historical dashboard at freeze-reference commit `5f2edf1127b5fdc15916c465944e7254ccedd615` and live GitHub Pages dashboard/data. Compared 14 selected stat/prose/footer values. The Cloudflare requests returned HTTP 403; no two-host parity is established.
- Executed 19 scoped CALC failure probes, all detecting their chosen injected condition. Accounted explicitly for the 20th, S6, as blocked. This is not completion of the entire registered GATE/CALC/RENDER acceptance design.

## Values

| Metric | Independent B result |
|---|---:|
| A1 claims | 73 |
| A2 predictions | 31 |
| A3 documents | 98 |
| A4 Tim / Muse | 34 / 64 |
| A5 AI files | 271 |
| A6 code files | 84 |
| B3 version entries | 51 |
| B4 total tally | 779 |
| B5 historical `holds` sum | 0 |
| B6 `partly` sum | 262 |
| B7 historical `fails` sum | 0 |
| B8 `cant` sum | 137 |
| Correct source-key `hold` / `dont` | 219 / 159 |
| Additional `not_run` / `split` | 1 / 1 |

The source-key tally reconciliation is `219 + 262 + 159 + 137 + 1 + 1 = 779`. The historical generator's `holds`/`fails` keys are preserved as defects in the as-coded comparison. They are not silently corrected.

Two corrections to the previous B checkpoint were necessary after inspecting the exact frozen code:

1. **A4:** `build.py` reads `document_counts.Muse`, which is 64. The metric-definition prose names `claude`, and the previous B result's corresponding null was wrong. The exact code and frozen data agree on the `Muse` key; the definition document needs a clarifying erratum.
2. **Non-string status handling:** the frozen `bucket_counts` function uses `str(status).upper()`. A numeric status is coerced and falls through to Other; a missing `status` still raises KeyError in the upstream list comprehension. The earlier B implementation threw on every non-string. This checkpoint reproduces the coercion and reports a separate type anomaly.

Historical selected values show nine matches and these five differences from the later frozen local input:

| Metric | Frozen-input calculation | Historical rendered value |
|---|---:|---:|
| A5 AI-library files | 271 | 270 |
| B3 version rounds | 51 | 43 |
| B4 scored claims | 779 | 679 |
| B6 partly | 262 | 240 |
| B8 cannot verify | 137 | 118 |

Those differences are consistent with the package's explicit freeze-time revision-lag disclosure. They are recorded with both identities. They are not merged with the separate B5/B7 definition defects. The live GitHub sample's 14 selected fields match its paired live data and the corrected source-key tally definitions. This is a sampled source/render check, not execution of the current production generator.

## Fixture limits

The machine-readable fixture record contains each injection, expected failure, observed behavior, and pass/fail. All fixtures act on copies or synthetic metadata. Important boundaries:

- S6 needs exact frozen corrected and defective MF-1 result bytes and their identities; no current or fabricated substitute was used.
- `validate_data.py` was not supplied in the hash-pinned frozen package. No production GATE execution is claimed, including its integer-guard behavior in S9.
- S4 implements the specifically registered illustrative CONFIRMED → REGISTERED transition without a correction reference. The glossary is not a complete machine-readable transition system; this is not a general status-history adjudicator.
- S11 simulates two divergent host captures on copied HTML. Actual Cloudflare/GitHub production divergence was not observed or established.
- S12 is a derived-ratio probe, since the dashboard currently has no percentage metric. S13 probes a last-digit formatting mismatch at 3 dp; it does not stand in for missing historical evidence values.
- S14 catches a new `data-stat` metric. An exhaustive provenance sweep over all arbitrary numeric prose is still missing.
- The comparison classifier uses supplied revision identities. A shared timestamp or simultaneous fetch alone does not prove a shared generation revision. Post-generation-alteration is demonstrated here only by controlled same-revision fixture S15.
- Record diagnostics use explicit status prefixes and limited glossary-term coverage. A historical document's inclusion in an archival count may be intentional. These diagnostics are not automatic scientific adjudications.

## Outstanding

B9, B10, B12, and B13 remain `BLOCKED_MISSING_FROZEN_INPUT`, with value null. Required artifacts are the five exact D2 JSON results, the historical ΛCDM Stage C checkpoint's original size/mtime provenance (and original bytes or a properly frozen attestation), and the exact historical ΛCDM emulator gate JSON. The referenced supplemental provenance document is also unavailable in the inspected operative tree. Current D3 rerun artifacts cannot close this older frozen-input requirement.

A full displayed-metric sweep, full registered fixture acceptance, a two-host comparison, and the independent A↔B comparison remain outstanding. B must be committed as a complete sealed filing before opening A's outputs. This partial checkpoint is safe to preserve as partial work; it is not authority to open A or close CG-DEV-003.

## Evidence files

- `input-retrieval.json`: immutable input URLs, byte counts, and verified hashes.
- `rendered-retrieval.json`: exact capture URLs, timestamps, HTTP outcomes and hashes.
- `results/implementation-b-partial-02.json`: metric results, constants, diagnostics, scoped comparisons, and blockers.
- `results/negative-fixtures-partial-02.json`: 20-row fixture accounting, 19 executed scoped probes and S6 blocked.
- `results/result-canonical-sha256.txt`: SHA-256 of the result JSON canonicalized with sorted keys, UTF-8, compact separators, no trailing newline.
- `execution-record.json`: actual commands, exit codes, runtime, and stdout/stderr hashes.
- `MANIFEST.json`: raw-byte identity of the checkpoint contents, excluding the manifest itself and the outer ZIP.
