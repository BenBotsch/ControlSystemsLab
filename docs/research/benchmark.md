# Benchmark and updates

## Pilot study

[study.json](../../examples/study.json) describes `controlsystemslab-pilot-01`. It compares `pi_antiwindup` with `constrained_mpc` on development data with the metric `integral_absolute_error@1` and the seeds 17, 29 and 43. Both strategies see the same plant, start values, set points and disturbances. Hard limits are checked first. IAE is compared only on equal horizons and units. Aborted episodes stay in the denominator. The IDs are placeholders for the planned data and component registers. The resolver adds digests, usage rights, environment states and versions before execution, and unresolved resources block the run. Deterministic strategies count independent scenarios only.

A better primary metric alone is not enough. Mandatory checks and completeness of the report come first, then paired difference, uncertainty and resource budget. If the confidence interval lies beyond the agreed harm limit or the result stays unclear, the reference keeps its status. Raw results and negative findings are kept.

## Fair comparison

Hypothesis, scope, exclusions, minimum improvement, primary metric and maximum acceptable harm are fixed before the first result. Protocol changes are explained in the Git history. No overall score across domains offsets legal errors against lower GPU cost.

```mermaid
flowchart TD
    H["Freeze hypothesis and budget"] --> D["Check data rights and groups"]
    D --> V["Train and development"]
    V --> K["Fix candidate and threshold"]
    K --> T["Sealed test with baseline"]
    T --> P["Paired comparison and error analysis"]
    P --> G{"Criteria met?"}
    G -->|Yes| R["Review and versioned report"]
    G -->|No| N["Document the negative result"]
    N --> H
```

| Suite | Purpose | Data | Execution |
|---|---|---|---|
| smoke | Installation and contract check | Small artificial boundary cases | Every pull request, CPU, offline |
| regression | Reproduce known errors | Public versioned fixtures | Pull request with affected components |
| development | Model choice and ablations | Train and dev, any number of times, tests logged | Manual or scheduled |
| release | Final statement | Previously untouched holdout | Controlled release job |
| external | Transferability | Other source, time, site, generator or climate | Before wider statements |

A public test with published labels is a regression suite. New scientific statements need fresh or externally managed test cases. Faulty test cases that were inspected move into the development set of the next generation, and the historical evaluation is kept.

## Statistics

For paired scores per independent unit

$$
\Delta=\frac{1}{n}\sum_{i=1}^{n}(s_{B,i}-s_{A,i}).
$$

Cost metrics mark the desired direction in the report. Bootstrap draws the same groups for both variants. Non-additive metrics such as PR-AUC are recomputed on the drawn raw predictions. Use a block bootstrap for temporal dependence, McNemar for paired binary results of independent pairs and for example the Holm correction for many confirmatory comparisons. Report confidence intervals, effect size and number of cases. With few groups show single results and uncertainty.

- **Error rates.** Planned cases stay in the denominator. Technical aborts, abstention and wrong answers are reported separately. Conditional quality always stands next to coverage.
- **Calibration.** Brier score as the mean of $(p_i-y_i)^2$, reliability diagram and ECE with bins fixed in advance. The calibrator is fitted on separate validation data. Temperature scaling, Platt scaling and isotonic regression are compared.
- **Uncertainty.** Ensembles, MC dropout and conformal prediction sets are optional. Conformal guarantees depend among others on exchangeability, so coverage is measured again after a distribution shift.
- **Performance.** Cold start separately, fixed warm-up, equal parallelism and batch size, GPU synchronised before timing. Report p50 and p95, throughput, peak RAM and VRAM, tokens, model size and cost per successful case.
- **Stochastics.** A pilot with several seeds, then a sample size from the observed spread and the smallest relevant difference. Reinforcement learning also uses interquartile means and performance profiles after [Agarwal et al.](https://arxiv.org/abs/2108.13264).

## Adding a method

1. Record paper, licence, claimed improvement, expected errors and compute budget in `research/papers/`.
2. Write an own adapter with a stable ID. Training access goes through a separate fit port and inference has no access to labels.
3. Add tests for empty input, wrong version, timeout, damaged artifact and reproducible output.
4. Reproduce identical data and settings on the development suite and change one component at a time.
5. Separate two modes. Equal resources answer the efficiency question and equal tuning budget answers the question of best performance.
6. Freeze thresholds before the final test and run baseline and candidate in the same context.
7. Document result, negative findings, cost, known limits and migration. Adopt into the reference configuration only after domain review.
8. Keep old weights, container digests and configurations referenceable as far as licences allow.

When data and model change together, run a 2x2 experiment with old and new model on old and new corpus where all combinations are permitted. It shows whether a result comes from better data or from the model.

## Updates

New work from arXiv, ACL Anthology, OpenReview, journals, model cards and official releases is reviewed monthly. Dataset revisions and schema changes are checked before each study. Every report names the last verified state of its sources. A failed synchronisation is marked visibly and nothing switches to a new state automatically. A scientific claim states a concrete refutable sentence for exactly one task.

| Register field | Example or rule |
|---|---|
| paper_id, revision, URL | Stable DOI or arXiv ID with the version actually checked |
| status | Preprint, peer-reviewed publication, official documentation, own experiment |
| claim and task | Concrete refutable statement for exactly one task |
| code, weights, data | Separate availability, origin, licence, access and hash |
| protocol_match | Same population, splits, information, metric and budget? |
| reproduction | Pending, partial, reproduced, contradictory or blocked |
| decision | Adopt, keep as alternative, check again or discard |
| revisit | Trigger such as new weights, new data, correction or licence change |

## Versioning

A patch fixes compatibly, a minor version extends compatibly and a major version breaks the API. A corrected metric denominator also gets a new metric revision and both variants are recomputed. A new dataset gets a bridge run with the old reference. A release on a developer page shows a short English description, architecture, demo, result file and limits. The public profile uses real measurements only.
