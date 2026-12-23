# Changes after the protocol was frozen (section 12 of the protocol)

No frozen analysis, setting or result has been changed. The full run used the frozen code; only `STAGE` and `PROTOCOL_FROZEN` were switched.

## 12.1 Added analysis: measurement pattern (post-hoc, exploratory)

- **When and why:** planned on 2026-12-20, **after the main results were seen**. In the main run the Barcelona boosting model (Analysis A) had an AUROC of 0.953 for death and 0.658 for ICU transfer. Monitoring often falls before an expected death, so the model may be reading how patients are measured instead of how ill they are.
- **Notebook:** `notebooks/02_posthoc_measurement_pattern.ipynb`, Barcelona only. Cohort, features, folds, model settings and statistics are copied from the frozen notebook. It uses 1,000 patient resamples. SHA-256 of the notebook file before the run on real data (the copy here has the same code but a new introduction, so its checksum differs): `ffa8513e32c5f55d6011688ac7b1f0dcd49aea8eff344f7346245083895f498e`.
- **Same boosting model with different inputs:**
  1. all inputs (the main model, repeated as a check)
  2. values and trends, without reading counts or hours since last reading; gaps still show as missing values
  3. last values only, with gaps filled by random values from training patients, so gaps are hidden; trends are lost too
  4. counts and hours since last reading only, with no values
- **Reported for each, and for NEWS2:** AUROC by event type; the same where a vital sign was recorded in the previous 8 h; AUROC by time left before the event (0 to 8, 8 to 16, 16 to 24 h); coverage with one 90% threshold; monitoring before each outcome.
- **Reading rule, written before this analysis was run.** The death result will be described as depending substantially on the measurement pattern if **either** holds (the cut-offs are our judgement):
  - the timing-only model reaches an AUROC of 0.80 or more for death
  - the death AUROC falls by 0.05 or more from model 1 to model 3
- **Limits:** a fall from model 1 to model 3 also includes the loss of trends. The check cannot show *why* monitoring changed, because Barcelona has no care-limit record.
- **Use:** reported as exploratory whatever it shows. It does not replace the results for H1 or H2.
- **Result (run 2026-12-20, code unchanged, main model repeated exactly to three decimals for AUROC):** death AUROC was 0.953 with all inputs, 0.950 without counts and recency, 0.923 with last values only, and 0.819 with timing only. The first condition of the reading rule **is met** (0.819 is at least 0.80); the second is not (fall of 0.030, 95% CI 0.023 to 0.036). By the rule, the death result is described as depending substantially on the measurement pattern, and all four figures are reported together. With one 90% threshold, coverage of ICU transfers was 49.2%, 50.0%, 44.7% and 74.5% in the same order.

## 12.2 Added description: patient characteristics

Planned on 2026-12-20, after the main results were seen. `notebooks/03_patient_characteristics.ipynb` counts age, sex, oncology units and length of stay for the patient table, with the frozen cohort rules. No model is involved.
