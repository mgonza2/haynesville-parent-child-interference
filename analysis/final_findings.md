# Haynesville Parent–Child Interference: Final Findings

**A Public-Data Event Study of Parent-Unit Production Response**

Exploratory undergraduate reservoir-engineering study using public Louisiana SONRIS
data. All results are associations with deviation from a pre-event production trend.
No causal claim is made or implied.

---

## 1. Research question

Is the timing between parent development and nearby child development associated with
a measurable deviation in parent-unit gas production in the Haynesville Shale?

The unit of analysis is the **parent LUW** (Lease/Unit/Well reporting entity), not the
individual well. Louisiana SONRIS reports production at LUW level, and many LUWs
contain several wells. Production is never divided by well count anywhere in this
study. Each observation is therefore a *unit-level* response, and any real
single-well effect is diluted by the other wells reporting on the same LUW.

### Method

For each event:

| Element | Definition |
|---|---|
| Month 0 | Child completion month. Excluded from the impact calculation. |
| Months −6 to −1 | Baseline window. A log-linear (exponential) trend is fit to these six monthly gas volumes. |
| Months +1 to +6 | Response window. The fitted trend is extrapolated across it to form the counterfactual. |
| Impact | (actual six-month post gas − expected six-month post gas) / expected six-month post gas |
| Stable-unit QC | Reported well count must be constant and ≥ 1 across all thirteen months, month 0 included. |

Baseline quality is graded by the R² of the log-linear fit: **Strong** ≥ 0.70,
**Moderate** 0.40–0.70, **Weak** < 0.40. Weak events remain in the exploratory
dataset but do not drive the engineering conclusion.

---

## 2. Analytical sample

Eleven QC-passing stable-unit events. All eleven pass the stable-unit screen; none
were dropped after results were seen.

| Attribute | Range / composition |
|---|---|
| Events | 11 (5 from the original shortlist, 6 from the replacement screen) |
| Baseline quality | 4 Strong, 3 Moderate, 4 Weak |
| Analysis tier | 6 Primary, 5 Sensitivity |
| Timing gap | 6.2 to 109.6 months |
| Approximate spacing | 331 to 1,085 ft |
| Parent LUW well count | 1 to 6 wells (constant within each event) |
| Parent completions | May 2015 to October 2022 |
| Child completions | May 2017 to July 2024 |
| Operators (current, well level) | Expand Operating (6), Comstock Oil & Gas–LA (5) |
| Fields (well level) | Belle Bower, Bethany Longstreet, Brushy Bayou, Caspiana, Logansport, Oxford, Red River–Bull Bayou |

### Event results

| Event | Parent LUW | Timing (mo) | Wells | Baseline R² | Quality | 6-mo deviation | Tier |
|---|---|---|---|---|---|---|---|
| E01 | 615665 | 6.2 | 6 | 0.959 | Strong | −16.8% | Primary |
| E02 | 618131 | 9.7 | 1 | 0.090 | Weak | −16.8% | Sensitivity |
| E03 | 616960 | 10.5 | 6 | 0.605 | Moderate | −11.2% | Primary |
| E04 | 616864 | 11.7 | 5 | 0.639 | Moderate | +904.4% | Sensitivity (anomaly) |
| E05 | 615402 | 13.3 | 5 | 0.931 | Strong | +15.2% | Primary |
| E06 | 616120 | 18.3 | 1 | 0.868 | Strong | +5.9% | Primary |
| E07 | 616893 | 20.2 | 4 | 0.371 | Weak | +176.8% | Sensitivity |
| E08 | 617209 | 32.1 | 2 | 0.221 | Weak | +50.8% | Sensitivity |
| E09 | 617225 | 51.5 | 1 | 0.704 | Strong | +145.0% | Primary |
| E10 | 617185 | 56.8 | 3 | 0.260 | Weak | −22.1% | Sensitivity |
| E11 | 615962 | 109.6 | 4 | 0.508 | Moderate | +54.4% | Primary |

### Reproduction and verification

All eleven events were recomputed from the monthly panel in
`data/raw_monthly_events.csv` and reproduce the workbook to within rounding
(largest difference 0.04 percentage points, on E04).

Independently, 78 of the 143 monthly rows were cross-checked directly against the
downloaded SONRIS production CSVs — gas volumes and well counts — with zero
mismatches. The remaining 65 rows (E03, E05, E06, E10, E11) could not be verified
because those production pulls are not among the retained project files.

---

## 3. Sensitivity results

Correlations are between timing gap (months) and six-month deviation.

| Group | N | Pearson r | Spearman ρ | Median deviation | Positive | Negative |
|---|---|---|---|---|---|---|
| **A.** All QC-passing events | 11 | −0.141 | +0.300 | +15.2% | 7 | 4 |
| **B.** Excluding LUW 616864 anomaly | 10 | +0.235 | +0.442 | +10.6% | 6 | 4 |
| **C.** Strong + Moderate, excluding anomaly | 6 | +0.559 | +0.886 | +10.6% | 4 | 2 |
| **D.** Strong baselines only | 4 | +0.987 | +0.800 | +10.6% | 3 | 1 |

Source: `analysis/final_sensitivity_results.csv`.

p-values are deliberately not reported. With N between 4 and 11, and with group
membership determined by a quality filter rather than by random sampling, a
significance test would imply more inferential weight than this design can carry.

### Robustness checks

Two diagnostics were run before interpreting the table above
(`analysis/final_correlation_diagnostics.csv`).

**Leave-one-out stability.** Removing any single event moves the correlation
substantially:

| Group | Full | Range across leave-one-out |
|---|---|---|
| C (n=6), Pearson | +0.559 | +0.489 to +0.988 |
| C (n=6), Spearman | +0.886 | +0.800 to +0.900 |
| D (n=4), Pearson | +0.987 | +0.758 to +0.999 |
| D (n=4), Spearman | +0.800 | +0.500 to +1.000 |

Dropping E09 alone takes Group D from Pearson +0.987 to +0.758 and Spearman +0.80 to
+0.50. Dropping E11 takes Group C from +0.559 to +0.988. Individual observations
are carrying the result.

**Alternative correlates of the deviation.** Timing is not the variable most strongly
associated with the outcome:

| Variable | n=10 (no anomaly) Pearson / Spearman | n=6 (Primary) Pearson / Spearman |
|---|---|---|
| Baseline decline rate | **−0.842 / −0.915** | **−0.921 / −0.886** |
| Expected six-month gas | −0.507 / −0.406 | −0.632 / −0.714 |
| Timing gap | +0.235 / +0.442 | +0.559 / +0.886 |
| Parent LUW well count | −0.201 / −0.167 | −0.655 / −0.736 |
| Approximate spacing | +0.152 / +0.224 | +0.516 / +0.829 |
| Baseline R² | −0.074 / −0.018 | −0.368 / −0.486 |

---

## 4. Key findings

**1. The magnitude and sign of the timing correlation depend on the filtering rule.**
Pearson r moves from −0.141 across all eleven events to +0.987 across the four
Strong-baseline events. A single flagged observation flips the sign of the
full-sample correlation. No stable timing relationship persists across the filtering
choices, and any single reported correlation from this dataset would misrepresent the
spread of results the same data can produce.

**2. Deviation is more strongly associated with the fitted pre-event decline rate
than with timing.** Across the ten non-anomaly events, the fitted baseline rate ranks
against the deviation at Spearman −0.915, while timing reaches only +0.442. The
ordering is monotonic and holds across baseline quality tiers: steeper fitted
pre-event declines are associated with larger positive deviations, and E10 — the only
event with a *positive* fitted slope — carries the most negative deviation in the
sample.

This indicates that the six-month event metric is **sensitive to counterfactual
specification**. The counterfactual is a six-month log-linear extrapolation, so the
size of the forecast, and therefore the size of the ratio built on it, moves directly
with the fitted slope. E09 (figure 04) illustrates the sensitivity: a fitted
−15.0%/month baseline projects the unit toward 27 MMCF/month while actual production
flattens near 110, producing +145% without a visible trend break at month 0.

What this analysis does **not** establish is what the true counterfactual production
would have been, that the positive deviations are wholly or partly attributable to
the choice of an exponential form, or that any particular alternative decline model
would be more nearly correct here. The association between fitted slope and deviation
is measured; its cause is not identified. What follows from it is narrower and
sufficient: the metric carries specification sensitivity that limits how confidently
large deviations in either direction can be attributed to development timing.
Alternative decline formulations and longer pre-event histories are listed as future
work in section 7.

**3. Timing is confounded with parent maturity and vintage.** Within the primary
tier, longer timing gaps go with smaller, older units (Spearman between timing and
expected six-month volume = −0.771). Across all eleven events, parent completion year
correlates with timing gap at −0.602 — long-gap parents are simply older wells. The
apparent positive timing relationship in Groups C and D is inseparable from the fact
that older, deeper-in-decline units are the ones with steep fitted baselines. With
n = 6 these effects cannot be disentangled.

**4. The operational-anomaly flag is doing real work.** E04 (LUW 616864) reports
123,112 MCF at month −1 against roughly 921,000 MCF at month −2 and 934,000 MCF at
month 0. That single point steepens the fitted baseline to −33.5%/month and collapses
the six-month forecast to 360 MMCF against 3,613 MMCF actual, producing +904.4%.
The value was verified against the raw SONRIS file, so it is what the state reports.
Its cause is not identifiable from public data — a shut-in, curtailment, or reporting
irregularity are all consistent with it — but a deviation of this size, driven by one
depressed month inside the fit window, cannot be read as a production response to the
child completion. Figure 05 documents the event. It is retained in Group A for
transparency and excluded from Groups B–D by a rule fixed before results were
examined.

**5. The two clean Strong cases point in opposite directions at similar unit scale.**
E01 (figure 03) shows a well-behaved 6-well unit running 16.8% below a
high-quality baseline (R² = 0.959) after a child completion 6.2 months out at 331 ft —
the tightest spacing in the sample. E09 shows a single-well unit 145.0% above
baseline at 51.5 months and 918 ft. Read naively this supports a timing effect. Read
alongside finding 2, E09's result cannot be separated from the steepness of its
fitted baseline. E01 is the single most defensible observation in the study, and it
is one observation.

---

## 5. Engineering conclusion

### Primary conclusion

**Timing alone did not show a stable or consistent relationship with parent-unit
production deviation in this public-data sample.**

The primary-tier rank correlation is positive (Spearman +0.886, n = 6), and taken in
isolation it would look like meaningful evidence for a timing effect. It should not
be taken in isolation, for three reasons:

- It is not robust. The correlation is not stable to removing any single event, and
  the Pearson coefficient changes sign across inclusion rules.
- It is confounded. Longer timing gaps coincide with older, lower-rate parent units
  in this sample, and the design cannot separate the two.
- It is accompanied by a stronger and more stable association between the deviation
  and the fitted baseline slope, which limits how much of the pattern can be
  attributed to timing.

### Secondary methodological finding

**Across the non-anomalous events, production deviation was more strongly associated
with the fitted pre-event decline rate than with parent–child timing, indicating that
the six-month event metric is sensitive to counterfactual specification. This limits
how confidently large positive or negative deviations can be attributed to
development timing.**

This is a statement about the sensitivity of the metric, not a demonstration that any
specific deviation is erroneous. The study measures an association between fitted
slope and deviation; it does not establish the true counterfactual, does not identify
how much of any deviation stems from the choice of decline form, and does not show
that a different decline model would produce different conclusions. Testing that is
future work (section 7).

### Secondary observations

Two further statements are supportable:

- Parent units in this sample deviate from their own pre-event trends in both
  directions, and the sample is not predominantly negative (6 positive, 4 negative
  among the ten non-anomaly events).
- The single clearest negative case (E01) pairs the tightest spacing in the sample
  with the shortest timing gap. This is consistent with the conventional
  parent–child interference expectation but rests on one observation and cannot be
  generalized.

**Not supported by this analysis:** that child wells caused any observed gain or
loss; that timing has no effect on parent-well performance generally; that any
particular deviation has been shown to be a modeling artifact; or that these
LUW-level results describe individual-well behavior.

---

## 6. Limitations

**Data structure**

- Production is reported at LUW/unit level, not necessarily individual-well level.
  Parent units here contain 1 to 6 wells. A single-well response is diluted by the
  other wells on the unit, and unit-level totals can move for reasons unrelated to
  any one wellbore.
- Wellbore geometry is public and approximate. Spacing uses simplified straight-line
  two-point geometry and is not true downhole lateral separation.
- Completion date is a proxy for development timing. Actual frac timing, flowback
  schedule, and offset shut-in timing are not available.

**Analytical**

- Small exploratory sample: 11 events, 6 in the primary tier, 4 with Strong
  baselines.
- Six months is a short window for fitting a decline trend, and a log-linear fit
  imposes an exponential form on the baseline. Finding 2 shows the resulting
  deviations are more strongly associated with the fitted slope than with timing,
  which means the metric carries meaningful specification sensitivity. Whether an
  alternative form would fit these units better is untested here.
- The impact metric is a ratio with the forecast in the denominator. When the forecast
  is small, the ratio is unbounded and unstable — this is the mechanism behind E04's
  +904%, and it is the same mechanism underlying the specification sensitivity in
  finding 2.
- Geology is not controlled. Events span seven fields with differing reservoir
  quality and depth.
- Detailed completion variables are unavailable or incomplete. There are no reliable
  controls for stage spacing, cluster spacing, pump rate, treating pressure, proppant
  loading, fluid intensity, bottomhole pressure, depletion state, shut-ins,
  workovers, or curtailments.
- The stable-unit screen holds well *count* constant but cannot detect changes in
  operating condition — choke changes, compression installation, or offset shut-ins
  leave no trace in the public well count.
- Correlation and association only. No causal identification.

**Metadata provenance carried forward**

Field and operator are recorded as *separate columns by source* rather than collapsed
into one value each, because the sources describe different things and disagreeing
values are not necessarily errors. Blank always means the source does not cover that
event; no value is imputed.

| Column | Source | Coverage |
|---|---|---|
| `parent_well_field` | Well-level screening metadata for the parent well | 11 of 11 |
| `parent_luw_reporting_field` | Field shown on the LUW production report | 6 of 11 |
| `workbook_field` | Value recorded in the project workbook `Event_Summary` | 11 of 11 |
| `current_well_operator` | Operator on the well-level screening record | 11 of 11 |
| `production_report_operator` | Reporting organization on the LUW production report | 6 of 11 |

- **Well-level vs. LUW-level field.** These differ for E04 (Brushy Bayou at well
  level, Ten Mile Bayou on the LUW report) and E09 (Belle Bower vs. Bethany
  Longstreet). A well's field designation and the field under which its reporting
  unit files are distinct attributes, so neither is treated as the correct one.
  "Field" is therefore not a single well-defined attribute in this dataset.
- **Workbook vs. well-level field.** These differ for E03 (Red River–Bull Bayou vs.
  Oxford), E06 (Holly vs. Logansport) and E10 (Caspiana vs. Red River–Bull Bayou).
  No LUW production report is retained for these three events, so the disagreement
  cannot be adjudicated from project files. Both values are preserved in their own
  columns and the conflict is stated in `notes`. Neither is labelled wrong.
- **Operator names differ by vintage.** Production reports show Chesapeake (615665),
  SWN Production (616864) and Brix Operating (618131) where the well-level record
  shows Expand Operating — consistent with the Chesapeake/Southwestern consolidation
  into Expand Energy. These are the same asset at different points in time, not a
  discrepancy, and both are retained. One consequence is analytical: the upstream
  screening enforced same-operator pairs using the *current* operator, so that
  condition may not have held at event time for those events.
- **Child LUW unavailable for 4 events** (E03, E05, E06, E10). Left blank rather than
  imputed. Parent and child LUWs are confirmed distinct for the seven events where
  both codes are known; for the remaining four this rests on the upstream screening
  step.
- **E09's baseline R² is 0.7037**, barely above the 0.70 Strong threshold, and E09 is
  the highest-leverage point in Group D. A threshold of 0.71 would remove it and take
  Group D to n = 3.

---

## 7. What a stronger causal study would require

Public data cannot resolve the questions this analysis raises. A defensible causal
study would need:

**Well-level production.** Individual-well allocated or metered rates rather than
LUW-aggregate volumes. This is the single largest constraint: it removes the
dilution problem, permits genuine decline-curve analysis per wellbore, and makes the
unit of analysis match the physical mechanism.

**Pressure data.** Bottomhole or reliable wellhead flowing pressure on both parent
and child. Interference is a pressure-communication phenomenon; without pressure the
study is inferring a pressure effect from a rate signal that has many other causes.
Parent shut-in pressure before and after child stimulation would be the direct
measurement.

**Operational event logs.** Shut-in dates, choke schedules, compression changes,
workovers, and curtailment records. Finding 4 shows that a single unexplained
operational month can produce a +904% result. Without these logs there is no way to
distinguish an interference response from a facility event, and every large deviation
in this dataset remains ambiguous.

**As-drilled directional surveys.** True three-dimensional lateral separation and
landing-zone depth, rather than straight-line surface-to-bottomhole approximations.
Vertical separation between landing targets is likely as important as lateral spacing
and is entirely absent here.

**Completion design detail.** Stage and cluster spacing, proppant and fluid intensity
per foot, treating pressure and rate, and diverter usage for both parent and child.
Without these, an apparent timing effect cannot be separated from a completion-intensity
effect, since completion designs changed materially over the 2015–2024 span of this
sample.

**Depletion state at child completion.** Parent cumulative production and estimated
reservoir pressure at the time of the child frac. Time since parent completion is a
crude proxy for depletion, and finding 3 shows it is confounded with unit vintage in
this sample.

**A larger, better-controlled sample.** Enough events within a single field and
landing zone to hold geology roughly constant, with a matched control group of
comparable parent units that had *no* nearby child development over the same calendar
window. A control group would absorb commodity-price-driven curtailment, seasonal
effects, and normal decline-model error — none of which the current design can
separate from a genuine child-completion response.

**Counterfactual sensitivity testing.** Finding 2 shows the six-month metric is
sensitive to the fitted pre-event slope, but it does not identify the correct
counterfactual. A successor study should treat this directly as future work: refit
the baseline over a longer pre-event history, test alternative decline formulations
including hyperbolic and Arps forms, and report how each event's deviation moves
under each specification. Whether any of these would change the conclusions here is
an open question, not a resolved one. Reporting a deviation alongside its
specification sensitivity — rather than as a single number — would make the metric
substantially more interpretable.

---

## Files

| File | Contents |
|---|---|
| `src/final_event_analysis.py` | Full analysis. Run from repository root. |
| `data/raw_monthly_events.csv` | Monthly panel, 143 rows, 11 events × 13 months. |
| `data/event_metadata.csv` | Static event attributes and QC notes. |
| `data/final_event_summary.csv` | Generated. 11 events, 30 columns. |
| `analysis/final_sensitivity_results.csv` | Generated. Four sensitivity groups. |
| `analysis/final_correlation_diagnostics.csv` | Generated. Leave-one-out and alternative-correlate checks. |
| `figures/01_timing_vs_impact_all.png` | All 11 events, broken axis, anomaly identified. |
| `figures/02_timing_vs_impact_primary.png` | Primary tier only, labeled by event. |
| `figures/03_negative_case_615665.png` | Clean Strong negative case (E01). |
| `figures/04_positive_case_617225.png` | Clean Strong positive case (E09). |
| `figures/05_anomaly_case_616864.png` | Why the anomaly flag matters (E04). |

No final impact values are hardcoded; every number above is computed from the monthly
panel by `src/final_event_analysis.py`. Dependencies: pandas, numpy, matplotlib.
