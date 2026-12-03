# Evaluation set and measured results

This evaluation set contains **100 hand-authored synthetic items**:

- `acronym_test.json`: 50 acronym detection and resolution cases, including contextual meanings, ambiguous uses, and absent terms.
- `summary_test.json`: 50 short procurement excerpts with exact required-fact spans.

The examples are synthetic and contain no operational or personal data. Acronym expected meanings follow the project's DAP 2020-based lexicon in `data/acronyms/defence_procurement_acronyms.json`. Summary excerpts and figures are fictional. These files were held out from any training; the project model was not fine-tuned.

## Run the evaluation

From the repository root, with the documented virtual environment and model weights installed:

```powershell
.\.venv\Scripts\python scripts\evaluate_acronyms.py
.\.venv\Scripts\python scripts\evaluate_summaries.py
```

The scripts write detailed item-level results under `data/eval/results/`.

## Results

Measured on 3 December 2026 with the project's local Qwen2.5-1.5B-Instruct Q4_K_M GGUF model:

| Task | Result | What the metric measures |
| --- | ---: | --- |
| Acronym resolution | 35/50 correct (70.0%) | Expected status and exact expected meaning, or expected absence |
| Summary sentence check | 50/50 passed (100%) | No sentence was rejected by the project's heuristic verifier |
| Required-fact recall | 118/124 (95.2%) | Exact required-fact strings found in generated summaries |

### Observed failures and limits

- The acronym resolver failed 15/50 cases. The failures all involve document-written definitions where the resolver includes a leading article such as “The” or “An” in the captured meaning. The term was detected, but the returned expansion did not match the expected lexicon meaning.
- Six required-fact strings were not found exactly in summaries across five items. Several are paraphrases or normalized forms (for example, “15%” for “15 percent” and “60 cm” for “60 centimetres”), so exact-match recall can undercount semantically retained facts. The per-item report shows each output and miss.
- The verifier's pass rate is not a factuality guarantee. Its checks use number matching and word overlap; they do not establish semantic entailment or detect every unsupported claim.
- This is a small, synthetic test set. It does not establish performance on real government PDFs, scanned pages, complex tables, or every acronym sense. Results should be supplemented by human review and a larger, independently authored set before making accuracy claims.
