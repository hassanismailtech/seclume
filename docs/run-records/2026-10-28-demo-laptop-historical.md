# Historical benchmark transcription

This record was transcribed on 2026-12-01 from the existing [benchmark notes at faabe2e](https://github.com/hassanismailtech/seclume/blob/faabe2e90b1560f1f99089a6b641ebdbbf554f2a/NOTES.md#phase-2-task-4-onnx-skip-and-cache). It is not a new execution of the verification harness. Missing environment fields remain missing; this record does not establish current performance or a complete reproducible run.

| Environment field | Historical evidence |
|---|---|
| Run date | 2026-10-28, as recorded in the benchmark source history |
| Source revision containing results | faabe2e90b1560f1f99089a6b641ebdbbf554f2a |
| Exact benchmarked working-tree revision / dirty state | Not recorded independently of the results commit |
| OS / machine | Windows demo laptop |
| RAM | 14.9 GB, as stated in the notes |
| CPU model / core count / hostname | Not recorded |
| Python / uv / Docker versions | Not recorded for this run |
| Command | `scripts/bench_scrub.py`; 100 iterations per prompt, cold model cache bypassed |
| Layers | Pattern rules plus gazetteer; GLiNER Torch or optional ONNX int8 on leftover text |
| HTTP / container measurements | Not measured by this benchmark |
| Exit / complete raw command output | Not retained in the historical record |

The following values reproduce the notes. All table timing pairs are p50 / p95 in milliseconds. “Before” is the notes' pre-change state; “after” is their branch, not today's source. These synthetic workload measurements are project-authored and hardware-specific.

| Prompt | Layer | Before | After (Torch) | After (ONNX int8) |
|---|---|---|---|---|
| 60 words | Pattern rules + gazetteer | 0.18 / 0.53 | 0.15 / 0.25 | 0.22 / 4.78 |
| 60 words | Cold NER | 370.8 / 639.9 | 439.2 / 734.2 | 350.0 / 878.8 |
| 60 words | NER cache hit | Not recorded | 0.38 / 1.77 | 0.41 / 6.09 |
| 500 words | Pattern rules + gazetteer | 1.75 / 2.28 | 1.96 / 4.95 | 2.17 / 6.49 |
| 500 words | Cold NER | 4066.8 / 10723.5 | 4305.4 / 10476.9 | 3193.2 / 9273.8 |
| 500 words | NER cache hit | Not recorded | 0.65 / 1.88 | 0.36 / 0.89 |
| No-candidate probe | Skip gate | Not recorded | 0.44 / 1.44 | 0.33 / 0.96 |

Cold long-text timings exceeded the default request timeout; the notes report blocked requests under load. Cache-hit/skip measurements are different paths from cold model work. This record supports tracing existing historical copy, not a claim of present latency, new measurement, independent audit or production capacity. Use the new local verification harness for a complete current run record.
