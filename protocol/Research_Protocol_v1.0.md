# Research protocol (Steps 5 to 10)

**Version 1.0, FROZEN 2026-12-20, before any model was fitted to real data.** Later changes must be listed in section 12 and reported as deviations. v0.1 was written before any patient data was analysed. v0.2 and v0.3 add the go/no-go and follow-up results (counts and data quality only, no model results).

**Title:** Same endpoint, different events: outcome-mix standardised evaluation of ward deterioration models

## 1. Problem and contribution

Ward models are usually judged on "ICU transfer or death". Hospitals differ in how much of that endpoint is ICU transfer, so reported AUROCs may differ even when a model works equally well on each event type. We will measure this effect, provide a way to remove it, and test whether calibration and coverage hold within each event type.

Evidence for the gap: `literature/Literature_Review.md`.

## 2. Research questions

| | Question | Role | Primary measure |
| --- | --- | --- | --- |
| RQ1 | How much of an AUROC difference between cohorts comes from event mix alone? | **Primary** | Mix component of the AUROC difference |
| RQ3 | Do composite calibration and 90% event coverage hold within ICU transfers and within deaths? | **Key secondary** | Coverage in each event type; calibration slope and intercept |
| RQ2 | At what event mix does the preferred model change? | **Exploratory** | ICU share at the crossover |

- **H1.** The mix component is different from zero when Barcelona and MIMIC-IV are compared.
- **H2.** A threshold set for 90% coverage of all events covers fewer than 90% of ICU transfers in Barcelona.

RQ2 is exploratory because simulation shows that 107 ICU transfers locate the crossover poorly (section 8).

## 3. Data

| | Barcelona | MIMIC-IV v3.1 |
| --- | --- | --- |
| Role | Main cohort | Second cohort |
| Setting | One Spanish hospital, 2022 | One US hospital |
| Ward vital signs | Yes | None documented |
| Labs | Leukocytes, hemoglobin, creatinine, potassium | The same |
| ICU transfer and death | Yes | Yes, from `transfers` and `admissions` (verified) |
| Care limits | Not recorded | Code status orders in `poe_detail` |

- **Analysis A (Barcelona):** landmarks with a vital sign in the previous 24 h; vitals and the four labs; NEWS2 (comparator only, not a model input), logistic regression, gradient boosting.
- **Analysis B (both cohorts):** one labs-only model with the same inputs: leukocytes, hemoglobin, creatinine and potassium, plus age band and sex. CRP is left out of all models because MIMIC-IV rarely has it. This is the cross-hospital test.
- **Analysis C (MIMIC-IV):** repeat after removing patients with a care limit ordered before the landmark.

## 4. Cohort and outcome

- **Include:** adult general-ward stays with at least one landmark. **Exclude:** invalid or reversed timestamps.
- **Landmarks:** every 8 h from 8 h after ward arrival. Only data recorded at or before the landmark may be used.
- **Outcome in the next 24 h, first event only:** (1) ICU transfer, (2) death without ICU transfer, (3) neither.
- A stay with both events counts as ICU transfer if that came first.
- **Death time (Barcelona):** use the stay end when the death date is the same day. Main analysis leaves out the death stays whose date differs (72); a sensitivity analysis includes them.
- No landmark falls at or after the end of the stay. A death flag on a stay that is not the last of its episode counts as no event.

## 5. Predictors

Last value, 24 h minimum, maximum, mean and slope, hours since last reading, reading count, age band, sex, oxygen use and alertness (last value). Logistic regression adds missing indicators and median imputation. **Never used as inputs:** NEWS2, end date, next care level, length of stay, discharge or death fields, ICD codes.

## 6. Analysis

**Notation.** w = share of events that are ICU transfers; A1 and A2 = AUROC for ICU transfer and death, each against the same event-free rows.

1. **Composite:** A = w A1 + (1 - w) A2. This is exact when controls are shared and ties count one half.
2. **Mix-standardised AUROC:** the same formula at a fixed reference w. Report w = 0.5 and the whole curve from 0 to 1.
3. **Decomposing a difference between cohorts a and b (RQ1):**
   - mix part = (wa - wb) x [mean A1 - mean A2]
   - performance part = mean w x (A1a - A1b) + (1 - mean w) x (A2a - A2b)
   - the two parts add up exactly to the total difference.
4. **Crossover (RQ2):** with d1 and d2 the model differences on each event type, w* = -d2 / (d1 - d2), reported only if d1 and d2 have opposite signs.
5. **Coverage (RQ3):** split-conformal threshold on all events, then coverage in each type; repeat with a separate threshold per type. Calibration by event type before and after component recalibration (Gondrie 2012).
6. **Also reported:** AUPRC, alerts per true event, decision curves. The averaging formula does **not** hold for AUPRC.

**Choices fixed in the notebook (v0.7):**

- **Primary test of H1:** the mix part for one score, the gradient boosting model developed in MIMIC-IV, cross-validated there and applied unchanged to Barcelona. The reverse direction, each cohort's own model and logistic regression are secondary.
- **w** in the decomposition is the share of event *landmarks*, because the AUROC identity holds at that level. The share of event stays is reported beside it.
- **Same endpoint rule in both cohorts:** the event time is the end of the ward stay.
- **Lab timing:** a result counts as known 2 h after the sample, in both cohorts. Barcelona gives only the sampling time.
- **Coverage (RQ3)** is counted per event stay: covered when any landmark in the last 24 h is at or above the threshold. Calibration and test halves are split by patient.
- **Age** is a ten-year band in both cohorts. Stays are never dropped for missing labs.
- **12 and 48 h horizons** rescore the 24 h model; they do not refit it.
- Intervals reflect patient sampling with the fitted models held fixed; models are not refitted in each resample.

**Validation.** Patient-grouped 5-fold cross-validation, 5 repeats. Imputation, scaling and early stopping use training patients only. Hyperparameters are fixed in advance in the notebook, with no tuning. Logistic regression in MIMIC-IV and the frequency-only model use 1 repeat.

**Uncertainty.** Patient-level bootstrap, paired across models and event types: 2,000 resamples for the primary test and RQ2, 1,000 for coverage, 500 for secondary and sensitivity analyses. Calibration is reported without intervals. H2 is judged on the Barcelona vitals-and-labs boosting model. One primary test (H1), two-sided 5%. Others are reported with intervals and no significance claim.

**Seed:** 20261220.

## 7. Sensitivity analyses

Horizons of 12 and 48 h; one random landmark per stay; a measurement-frequency-only model; oncology stays removed.

Ward specialties cannot be analysed as separate cohorts: only one has 20 ICU transfers. Their event mix will be shown descriptively.

**Not part of the frozen analysis; an idea suggested by the data on 2026-12-20:** "NEWS2 stopped" as a possible marker of a care limit, defined as vital signs still being recorded after NEWS2 recording has ended. It is unvalidated. Recording habits may differ by ward, and 37% of these death stays have no NEWS2 score at all. Test it against code status orders in MIMIC-IV if a comparable signal exists, otherwise report as a hypothesis only. It must never be used as a predictor. Bakkes 2025 gives indirect support: vital signs were missing far more often before deaths with care limits (`literature/Literature_Review.md`, section 7).

**Monitoring and event mix:** requiring a vital sign in the previous 24 h can drop dying patients and so change the mix itself. Report the event mix before and after this rule, and repeat RQ1 without it. The same applies to labs: about a quarter of MIMIC-IV ward-death stays have none, so stays are never dropped for missing labs.

## 8. Feasibility (simulated data only)

Script: `feasibility/simulate_feasibility.py`, 1,000 repeats, event counts from Barcelona, one row per stay. Real intervals will be wider because patients contribute repeated rows.

| Question | Result |
| --- | --- |
| RQ1, AUROC 0.71 v 0.78 (assumed) | Moving from the Barcelona mix to the Chicago mix shifts composite AUROC by 0.05 (95% of estimates 0.01 to 0.09); detected in 78% |
| RQ1, 0.75 v 0.78 | Shift 0.02; detected in only 23% |
| RQ2, model differences of 0.06 | Crossover estimates range from 0.37 to 0.76 |
| RQ3, 0.71 v 0.78 | ICU-transfer coverage averages 85% (74 to 94%) |
| RQ3, worst case by arithmetic | 90% overall coverage is compatible with 19% for ICU transfers |

**Reading:** RQ1 works only if the two AUROCs differ by about 0.07 or more. MIMIC-IV should add many more ICU transfers.

### Go/no-go results, Barcelona (real data, aggregates)

| Check | Result |
| --- | --- |
| Counts match the dataset page | Pass: 22,146 stays, 17,457 patients, 107 ICU, 768 deaths, 866 total |
| ICU transfers left after landmarking | Pass: 102 (needed 80); deaths without ICU transfer 720 |
| NEWS2 inputs | Pass: each recorded in 92.7% to 99.2% of stays |
| NEWS2 recorded by the hospital | Present in 75.2% of stays |
| Death flag on a non-final stay | Fewer than 10; rule needed |
| Death date v stay end | Resolved for most: the death field is a date with no time (100% at midnight). It falls on the day the stay ended in 687 of 759 (90.5%). The other 72 need a rule |
| Palliative code or unit | **Cannot be identified.** Many ICD codes are cut to 3 characters. 282 rows start with Z51, which also covers chemotherapy, and none can be read as Z51.5 |
| Specialties with at least 20 ICU transfers | Only cardiovascular surgery (23) |
| Event mix by specialty | ICU share 61% in cardiovascular surgery (23 of 38); under 5% in medical oncology (fewer than 10 of about 225) |
| Oncology | 220 of 759 deaths without ICU transfer (29%) |
| Last recorded NEWS2 before stay end, median | Deaths 37.0 h; ICU transfers 9.4 h; neither 6.0 h |
| Last vital sign before stay end, median | Deaths 6.9 h; ICU transfers 0.8 h; neither 4.4 h |

### Check results, MIMIC-IV v3.1 (real data, aggregates)

| Check | Result |
| --- | --- |
| Admissions | 546,028, as documented |
| Ward stays of at least 8 h | 448,318 |
| Direct ward-to-ICU transfers in those stays | 20,808 |
| Ward deaths in those stays | 3,903 |
| ICU share of events | **84.2%**, against 12.4% in Barcelona (102 of 822 after landmarking) |
| ICU reached through another area such as PACU | 10,489 in all stays, not counted |
| Leukocytes, hemoglobin, creatinine, potassium | In a sample of 42,422 stays: over 99% of ICU-transfer stays, 76 to 77% of ward-death stays, 95 to 96% of the rest |
| CRP | 11.0%, 4.9% and 8.8% of the same groups: too rare to use |
| Code status | Available; see the Kaggle check below |

The two shares use slightly different rules (8 h stay v usable landmark) and will be recomputed identically.

**Planned transfers.** MIMIC-IV does not label ICU transfers as unplanned, while Barcelona describes its transfers as unplanned. Some of the 20,808 may follow planned surgery. Even if half were planned, the ICU share would be about 73%. Rules:

- Main analysis: direct ward-to-ICU transfers only.
- Sensitivity: leave out transfers into the cardiac vascular ICU and transfers from surgical units.
- Report how the event mix and RQ1 change.

### Kaggle check stage, both cohorts, same rules (real data, aggregates, 2026-12-20)

| | Barcelona | MIMIC-IV |
| --- | --- | --- |
| Landmarks | 513,649 | 5,683,252 |
| Ward stays | 21,756 | 448,317 |
| Stays with ICU transfer / death within 24 h | 102 / 677 | 20,807 / 3,903 |
| ICU share of event stays | **13.1%** | **84.2%** |
| ICU share of event landmarks (w) | 12.0% | 83.8% |
| Leukocytes, creatinine, potassium known at event landmarks | 80 to 86% | 98 to 99% (ICU), about 80% (death) |

- **NEWS2 check:** the calculated score is higher by 2 or more at 8.4% of landmarks and lower by 2 or more at 5.2%. Possible reasons, not tested: SpO2 scale 2 for some patients (we use scale 1 for all), items read at different times, and "agitated" counted as not alert.
- Barcelona hemoglobin is in g/L and is multiplied by 0.1.
- Requiring a vital sign in the previous 24 h moves the Barcelona ICU share only from 13.1% to 13.4%.
- Removing likely planned transfers leaves 13,402 ICU transfers and an ICU share of 77.4% in MIMIC-IV.
- **Care limits:** 93.2% of MIMIC-IV death landmarks, 8.9% of ICU-transfer landmarks and 9.6% of event-free landmarks follow a care-limit order. Without them 319 death stays remain and the ICU share rises to 98.4%. Ward death in MIMIC-IV is therefore mostly death under a care limit, which affects what "performance on death" means. Barcelona cannot be checked for this.

## 9. Stopping rules

1. Fewer than 80 ICU transfers after landmarking in Barcelona: RQ1 moves to MIMIC-IV, and Barcelona becomes the illustration.
2. MIMIC-IV ward stays, labs or code status not usable: single-centre paper, lower journal target.
3. Full reading of Bakkes 2025 shows the same standardisation: stop and re-scope. **Checked 2026-12-20: it does not. Continue.**

## 10. Ethics and data protection

- PhysioNet credentialing, CITI training and a signed agreement for **each** dataset.
- Processing takes place on Kaggle, with private inputs and a private notebook (author's decision, 2026-12-20). The notebook writes aggregates only. Counts from 1 to 9 are suppressed.
- **To confirm:** PhysioNet's notice says restricted data may not be used on online platforms. It does not name Kaggle. Written confirmation from PhysioNet should be kept on file, because a journal may ask where the data were processed.
- **Open:** does the author's institution require ethics approval or a waiver for secondary data?
- Report with TRIPOD+AI. Publish the code, as the agreement requires.

## 11. Freeze checklist, version 1.0

- [x] Go/no-go check run on Barcelona
- [x] Death timing resolved for 90.5% of deaths; rule written for the rest
- [x] Bakkes 2025 and the SDPI preprint read in full (text)
- [x] MIMIC-IV access and transfers verified
- [x] MIMIC-IV ward labs verified
- [x] Barcelona ward labs verified
- [x] MIMIC-IV code status verified
- [x] Calculated NEWS2 agrees with the recorded score after the oxygen fix: equal at 71.2% of 266,421 landmarks, within 1 point at 86.5%
- [ ] PhysioNet confirmation about Kaggle on file
- [ ] Institutional ethics requirement confirmed
- [x] Author agreed the RQs and the primary test: 2026-12-20

The two open items were still open at the freeze. They concern permission, not the analysis plan.

## 12. Deviations after the freeze

None yet.
