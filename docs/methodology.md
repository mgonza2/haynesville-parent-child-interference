# Methodology

Technical documentation for the Haynesville parent–child interference event study.
This document covers study design, definitions, equations, QC rules, and treatment
decisions in more detail than the README. For results and interpretation, see
[`../analysis/final_findings.md`](../analysis/final_findings.md).

---

## 1. Study Design

### 1.1 Design type

Retrospective observational **event study** on a selected sample of parent–child
development sequences.

An event study anchors each observation on a discrete event in time, characterizes
behavior before the event, projects that behavior forward as a counterfactual, and
measures the divergence between projection and observation afterward. It is used here
because it requires only a production time series and an event date, both of which
are available publicly, and because it makes the counterfactual explicit rather than
implicit.

The design supports statements of the form *"production deviated from the unit's own
prior trend by X% over the six months following the child completion."* It does not
support statements of the form *"the child completion reduced parent production by
X%."* The distinction is maintained throughout.

### 1.2 What this design cannot do

There is no control group. Without a matched set of comparable parent units that had
no nearby child development over the same calendar window, the design cannot separate
a child-completion response from commodity-price-driven curtailment, seasonal
operating patterns, ordinary decline-model error, or any other contemporaneous
influence. Every measured deviation is a deviation from a *model*, not from a
counterfactual world.

### 1.3 Unit of analysis

The **parent LUW** (Lease/Unit/Well reporting entity). See §5.

---

## 2. Study Area

**Haynesville Shale, De Soto Parish, Louisiana.**

Selection rationale:

- Dry-gas unconventional play; a single-phase production stream avoids the complications of variable oil/gas/water ratios in the response metric.
- Dense horizontal development with a long enough history to contain many parent–child sequences, including some with very long timing gaps.
- Louisiana publishes well attributes, wellbore geometry, and monthly production through SONRIS, so the underlying records are public and independently checkable. See §4.4 for what is and is not reproducible from this repository.

The sample spans seven field designations at the well level: Belle Bower, Bethany
Longstreet, Brushy Bayou, Caspiana, Logansport, Oxford, and Red River–Bull Bayou.
Geology is therefore **not** held constant across the sample.

---

## 3. Parent and Child Definitions

**Parent well.** The earlier-completed well of a pair. Its associated reporting unit
is the subject of the analysis.

**Child well.** A later-completed well in the same reservoir interval, within the
spacing window of the parent, drilled on a broadly parallel azimuth.

**Timing gap.** Months between parent completion date and child completion date:

```
timing_gap_months = (child_completion_date − parent_completion_date) / 30.44
```

Completion date is used as the development-timing proxy. This is an approximation.
The physically relevant moment is the child's hydraulic stimulation, which precedes
the recorded completion date by an unknown interval, and the recorded date itself is
an administrative filing rather than a field measurement.

**Event date.** Month 0 is the calendar month containing the child completion date.

---

## 4. Candidate Screening

Screening used geometry, timing, and administrative metadata only. **Production data
was never consulted at any screening stage,** so candidate selection could not have
been influenced by outcomes.

### 4.1 Filters

| Parameter | Threshold | Rationale |
|---|---|---|
| Minimum timing gap | 6 months | Ensures a distinguishable pre-event baseline period |
| Spacing window | 300 – 1,500 ft | Excludes co-located wells below and non-interacting wells above |
| Reservoir match | Required where both known | Wells must target the same interval to plausibly interact |
| Lateral orientation | Within 20° | Restricts to broadly parallel laterals, so spacing is meaningful |
| Operator match | Required | Reduces variation in completion philosophy and operating practice |
| Field match | Required where both known | Partial geological control |

These filters produced approximately **280 engineering-screened candidate pairs**
(`src/refine_candidate_pairs.py`, `src/tighten_candidate_pairs.py`).

### 4.2 Shortlist construction

Shortlists were drawn across four timing buckets — 6–12, 12–24, 24–36, and 36+ months —
to preserve variation in the independent variable. Within each bucket, candidates were
ranked by a geometry score preferring spacing near 900 ft and near-parallel laterals,
and selected without reusing a parent well, child well, or parent LUW.

The 900 ft preference is a **comparability device, not an optimum.** It keeps the
sample geometrically homogeneous so that spacing varies less across events. It is not
a claim that 900 ft is a preferred well spacing.

An original shortlist of 15 event windows was drawn
(`src/select_balanced_shortlist.py`). After the QA discovery described in §6, a
replacement search was run (`src/select_replacement_candidates.py`) which additionally
attached LUW codes and removed same-LUW pairs.

### 4.3 Attrition to the final sample

| Stage | Count |
|---|---|
| Engineering-screened candidate pairs | ~280 |
| Original shortlist event windows | 15 |
| Passing production-reporting QA | 5 |
| Replacement candidates fully screened | 12 |
| Passing production-reporting QA | 6 |
| **Final analytical sample** | **11** |

Two additional older replacement candidates were not screened, because the sample had
already exceeded its target once the replacements passed.

The dominant source of attrition is production-reporting QA (§8), not the engineering
filters.

### 4.4 What is and is not reproducible

**The final 11-event analysis and figures are reproducible** from the included
analytical inputs — `data/raw_monthly_events.csv` and `data/event_metadata.csv` — by
running `src/final_event_analysis.py`. This covers every reported deviation,
correlation, sensitivity group, diagnostic, and figure.

**The upstream candidate-screening workflow is not fully reproducible from this
repository.** Earlier screening scripts are retained under `src/screening_archive/`
for methodological transparency, but the complete screening path cannot be re-run
because:

- the initial stage-1 candidate-generation script was not retained in a publishable state and has not been reconstructed;
- the intermediate screening inputs and outputs — the raw candidate pair file, the wellbore geometry GeoJSON, and the successive filtered CSVs — are working files that are not published here.

The archived scripts therefore document the filters, thresholds, and selection logic
that produced the screened pool, but a reader cannot regenerate the ~280-pair
candidate set or the shortlists from this repository alone. This is a real limitation
of the published artifact and is stated rather than concealed.

---

## 5. LUW Reporting Structure

Louisiana reports oil and gas production by **LUW — Lease/Unit/Well** — which is a
*reporting entity*, not a well.

A LUW may contain one well or many. Its reported monthly volume is the combined output
of all wells reporting under it. In the final sample, parent LUW well counts range from
1 to 6.

Consequences carried through this study:

- Reported production is a **unit-level aggregate** and is described as such everywhere.
- Production is **never divided by well count.** Doing so would produce a per-well figure corresponding to no actual measurement, because wells on a unit are at different ages, different stages of decline, and different operating conditions. An aggregate divided by a count is not a well.
- A response confined to one well on a multi-well unit is **diluted** in the reported total. Genuine interference may therefore be invisible at this resolution.
- A change in the number of wells reporting under a LUW changes the reported volume for reasons unrelated to reservoir behavior. This motivates the stable-unit rule (§8.2).

---

## 6. Methodological Pivot

### 6.1 Original design

Individual-well decline-curve analysis. Fit a decline model to each parent well's
production history before the child completion, forecast forward, and measure the
divergence. This is the conventional approach to the question.

### 6.2 QA discovery

While attaching LUW codes to candidate wells — in order to verify that parents and
children belonged to different reporting units — it became clear that the production
series being treated as "the parent well's production" was in several cases the
aggregate of multiple wells sharing a LUW.

### 6.3 Why the original design was not viable

1. **Decline parameters fit to a multi-well aggregate describe no individual wellbore.** The aggregate of several exponential declines at different ages is not itself a single exponential decline, so the fitted parameters would not correspond to any physical well.
2. **Per-well normalization would have made it worse.** Dividing by well count would have produced a plausible-looking number that is not a measurement of anything, obscuring the problem rather than correcting it.
3. **The label would have been wrong.** Reporting a result described as individual-well decline behavior, computed from unit aggregates, would misrepresent what was measured regardless of how carefully the arithmetic was done.

### 6.4 Redesign

The unit of analysis was changed to the **parent LUW**, matching the unit the data
actually describes, and a **stable-unit requirement** was added so that changes in
reported production cannot be explained by wells entering or leaving the reporting
entity mid-window.

### 6.5 Cost of the redesign

Sample size fell sharply, because requiring distinct parent and child LUWs plus a
constant well count across thirteen months eliminated most shortlisted candidates.
Signal resolution also fell, for the dilution reason in §5.

This is a genuine limitation of what public Louisiana production data can support. It
was accepted in preference to a more precise-looking result describing a quantity that
was never measured.

---

## 7. Event Windows and Equations

### 7.1 Window definition

| Relative month | Phase | Role |
|---|---|---|
| −6 to −1 | Pre | Baseline trend is fit to these six observations |
| 0 | Event | Child completion month. Excluded from impact; included in well-count QC |
| +1 to +6 | Post | Response window; trend is extrapolated and compared here |

Month 0 is excluded from the impact calculation because it is a partial, transitional
month containing the completion itself, during which the parent unit may be shut in
for offset protection. Including it would contaminate either the baseline or the
response. It is retained in the stability check because well-count changes during the
completion month are exactly what that check exists to catch.

### 7.2 Regression variable

```
x = relative_month + 7
```

giving `x = 1..6` for the pre window, `x = 7` for the event month (fit to neither and
forecast for neither), and `x = 8..13` for the post window. This keeps calendar time
advancing continuously through the event month while excluding it from both
calculations.

### 7.3 Baseline fit

A log-linear (exponential) trend is fit by ordinary least squares to the six pre-event
monthly gas volumes:

```
ln(q) = b + m · x
```

Taking the natural log of an exponential decline yields a straight line, so a linear
fit on `ln(q)` recovers the decline. Reported quantities:

```
monthly rate  = exp(m) − 1        negative = declining, positive = increasing
R²            = corr(x, ln q)²
```

### 7.4 Counterfactual and deviation

```
Expected post gas = Σ  exp(b + m · x)     for x = 8..13
Actual post gas   = Σ  q(x)               for x = 8..13

Deviation = (Actual post gas − Expected post gas) / Expected post gas
```

**Terminology.** This quantity is named *deviation* throughout, and appears as
`six_month_deviation` in the output data. Earlier working versions of the project
called it "impact." The rename is deliberate: the metric measures distance from a
fitted trend, and "impact" would imply an effect attributable to the child
completion, which this design cannot establish.

### 7.5 Terminology caveats

Two terms used here would be read more strongly by a reserves engineer than intended,
so both are scoped explicitly.

**"Counterfactual"** means the projection of the parent unit's own recent trend. It
does not mean an estimate of what the unit would have produced in the absence of the
child completion — that quantity is unobserved and this design cannot recover it.
Every measured deviation is a deviation from a *model*, not from a counterfactual
world (§1.2).

**This is not decline-curve analysis** in the reserves sense. There is no hyperbolic
*b*-factor, no terminal decline rate, no EUR, and no reserves classification. The fit
is a six-point ordinary-least-squares line on `ln(q)` over a multi-well reporting
unit, used to establish a short-horizon baseline. Describing it as DCA would overstate
both its rigor and its scope. Decline-curve analysis is referenced in §6 only as the
*original* design, which was abandoned.

### 7.6 Known properties of the metric

- The metric is a **ratio with the forecast in the denominator**, so it is unbounded and unstable when the fitted baseline projects a small volume.
- The magnitude of the result therefore depends on the fitted slope as well as on actual production. This is not a defect that was discovered after the fact; it is a property of the specification, and it is quantified in the counterfactual-sensitivity diagnostic (§10.2).
- A log-linear fit **imposes** an exponential form on the baseline. Whether an alternative form would fit these units better is untested here and belongs to future work (§13).

### 7.7 Interpretation language

Results are reported as *associated with a deviation from the parent unit's pre-event
production trend*. Causal phrasing is not used. Six months of unit-level production can
move for many reasons other than a nearby completion.

---

## 8. Quality Control

All QC rules were fixed **before** deviations were examined. No event was removed
because its result was inconvenient, and no rule was adjusted after seeing outcomes.

### 8.1 Distinct reporting units

Parent and child must belong to different LUWs. If they shared one, the child's own
production would enter the parent's post-event volume and the measured "response"
would be partly the child well itself.

### 8.2 Stable-unit rule

The parent LUW's reported well count must be **constant and ≥ 1 across all thirteen
months**, month 0 included.

Constant, because a well added to or removed from the reporting unit changes the
reported total for administrative rather than reservoir reasons. At least one,
because a LUW reporting zero producing wells has no meaningful production series.

All 11 events in the final sample pass this check.

### 8.3 Usable pre-event production

Six months of positive reported gas volume, sufficient to fit a baseline. The log
transform requires strictly positive values.

### 8.4 Baseline quality classification

| Quality | R² | Treatment |
|---|---|---|
| Strong | ≥ 0.70 | Primary tier |
| Moderate | 0.40 ≤ R² < 0.70 | Primary tier |
| Weak | < 0.40 | Retained in the exploratory dataset; excluded from the primary tier |

A Weak grade means the pre-event trend was poorly characterized, so the counterfactual
built on it is unreliable — independent of how large the resulting deviation appears.
Weak events are retained for transparency and to show how much the answer moves when
they are included.

Final sample composition: 4 Strong, 3 Moderate, 4 Weak.

**Threshold sensitivity.** Event E09 has R² = 0.7037, marginally above the Strong
threshold, and is the highest-leverage point in the Strong-only group. A threshold of
0.71 would reclassify it and reduce that group to n = 3.

### 8.5 Analysis tier

```
tier = Sensitivity  if quality == Weak or anomaly_flag == Yes
       Primary      otherwise
```

Final composition: 6 Primary, 5 Sensitivity.

---

## 9. Anomaly Treatment

One event carries an operational-anomaly flag: **E04, parent LUW 616864.**

**Observation.** Reported gas at month −1 (September 2023) is 123,112 MCF, against
approximately 921,000 MCF at month −2 and 934,000 MCF at month 0.

**Verification.** The value was cross-checked against the raw SONRIS production export
and matches. It is what the state reports.

**Effect on the calculation.** The depressed month falls inside the baseline fit
window, steepening the fitted trend to −33.5%/month and reducing the six-month
forecast to 360 MMCF against 3,613 MMCF actual, producing a +904.4% deviation.

**Interpretation.** The cause is not identifiable from public data. A shut-in, a
curtailment, and a reporting irregularity are all consistent with the observation.
What can be said is narrower: a deviation of this magnitude, produced by one depressed
month inside a six-point fit window, cannot be read as a production response to the
child completion.

**Treatment.** The event is retained in Group A for transparency and excluded from
Groups B, C, and D. It is never presented as a child-well benefit. Figure 05 documents
it explicitly, because a reader who sees +904% in the dataset is entitled to see why
it is there and why it is flagged.

The flag was assigned on the basis of the pre-event data pattern, not on the basis of
the resulting deviation.

---

## 10. Sensitivity and Diagnostics

### 10.1 Sensitivity groups

Four nested inclusion rules, reported together rather than selecting one:

| Group | Definition | N |
|---|---|---|
| A | All QC-passing events | 11 |
| B | Excluding the LUW 616864 anomaly | 10 |
| C | Strong + Moderate baselines, excluding the anomaly | 6 |
| D | Strong baselines only, excluding the anomaly | 4 |

For each group: N, Pearson r, Spearman ρ, median deviation, mean deviation, count
positive, count negative. Output: `../analysis/final_sensitivity_results.csv`.

**Both Pearson and Spearman are reported.** Pearson measures linear association and is
highly sensitive to a single extreme value; Spearman measures rank association and is
not. At these sample sizes they can and do diverge, and reporting only one would
conceal that.

**p-values are deliberately omitted.** With N between 4 and 11, and with group
membership determined by a quality filter rather than random sampling, a significance
test would imply more inferential weight than this design carries.

### 10.2 Diagnostics

Two robustness checks, output to `../analysis/final_correlation_diagnostics.csv`:

**Leave-one-out stability.** For Groups C and D, the timing correlation is recomputed
with each event removed in turn. This quantifies how much any single observation is
carrying the result — a necessary check at n = 4 to 6.

**Alternative-correlate scan.** The six-month deviation is correlated against several
candidate explanatory variables — timing gap, fitted baseline decline rate, expected
six-month gas, approximate spacing, parent LUW well count, and baseline R² — for
Groups B and C. This tests whether timing is in fact the variable most strongly
associated with the outcome, rather than assuming it.

Both diagnostics are computed by the same script that produces the headline numbers,
so the caution expressed in the written conclusions is reproducible rather than
asserted.

### 10.3 Implementation note

Spearman correlation is computed via pandas' built-in rank correlation, avoiding a
SciPy dependency. Correlations are returned as undefined for groups smaller than three
observations, since a correlation on two points is always exactly ±1 and carries no
information.

---

## 11. Metadata Provenance

Field and operator are recorded as **separate columns by source**. They are not
collapsed into a single generic column, because the sources describe different things
and disagreement between them is not necessarily an error.

| Column | Source | Coverage |
|---|---|---|
| `parent_well_field` | Well-level screening record for the parent well | 11 / 11 |
| `parent_luw_reporting_field` | Field shown on the LUW production report | 6 / 11 |
| `workbook_field` | Value recorded in the project master workbook | 11 / 11 |
| `current_well_operator` | Operator on the well-level screening record | 11 / 11 |
| `production_report_operator` | Reporting organization on the LUW production report | 6 / 11 |

**A blank always means the source does not cover that event.** No value is imputed.
The LUW-level columns are populated only for the six events whose production exports
were retained in the project files.

### 11.1 Known differences

**Well-level vs. LUW-reporting field** — differs for E04 (Brushy Bayou / Ten Mile
Bayou) and E09 (Belle Bower / Bethany Longstreet). A well's field designation and the
field under which its reporting unit files are distinct administrative attributes.
Neither is treated as correct.

**Workbook vs. well-level field** — differs for **E03** (Red River–Bull Bayou /
Oxford), **E06** (Holly / Logansport), and **E10** (Caspiana / Red River–Bull Bayou).
No LUW production report is retained for these three events, so the disagreement
cannot be adjudicated from project files. Both values are preserved and the conflict
is stated in each event's `notes` field. **Neither is labelled wrong.** This is an
open provenance question that does not affect any production calculation.

**Operator vintage** — production reports show Chesapeake Operating (LUW 615665), SWN
Production (616864), and Brix Operating (618131) where the current well-level record
shows Expand Operating. This plausibly reflects asset ownership at different points
in time rather than a data error. The repository does not attempt to verify the
ownership history behind each name, so this is offered as the likely explanation
rather than an established one. Both values are retained.

One analytical consequence follows: the screening step required parent and child to
share an operator, evaluated using the *current* well-level operator. For the events
above, that condition may not have held at the time of the event.

### 11.2 Child LUW coverage

Child LUW codes are available for 7 of 11 events and blank for **E03, E05, E06, and
E10**. They are left blank rather than imputed.

For the seven events where both codes are known, parent and child LUWs are confirmed
distinct. For the remaining four, the distinct-LUW requirement rests on the upstream
screening step that removed same-LUW pairs.

---

## 12. Verification

**Recomputation.** All 11 events were recomputed from the monthly panel and reproduce
the original working workbook to within rounding — largest difference 0.04 percentage
points, on E04.

**Independent cross-check.** 78 of the 143 monthly rows were verified directly against
the raw SONRIS production exports for both gas volume and reported well count, with
zero mismatches. The remaining 65 rows correspond to five events whose production
exports were not retained in the project files and could not be independently verified.

**No hardcoded results.** Every deviation, correlation, and figure is computed at run
time from `data/raw_monthly_events.csv` and `data/event_metadata.csv`. Deleting all
generated outputs and rerunning the script reproduces them identically.

---

## 13. Limitations

Consolidated; see the README for the reader-facing version.

**Data structure**

- LUW/unit-level production, not individual-well production. Parent units contain 1–6 wells; a single-well response is diluted in the reported total.
- Approximate wellbore geometry from simplified straight-line public traces. Reported spacing is not true downhole lateral separation, and no vertical separation between landing targets is available.
- Completion date used as the development-timing proxy.

**Analytical**

- Small exploratory sample: 11 events; 6 Primary; 4 Strong.
- Six-month baseline window with an imposed log-linear form; the metric carries measurable specification sensitivity (§10.2).
- Ratio metric, unbounded when the fitted forecast is small.
- No control group of parent units without nearby child development.
- Geology not controlled; seven field designations in the sample.
- No bottomhole pressure, depletion state, or frac diagnostics.
- No completion design variables: stage spacing, cluster spacing, proppant loading, fluid intensity, pump rate, treating pressure.
- No shut-in, workover, or curtailment history. The stable-unit rule holds well *count* constant but cannot detect changes in operating condition.
- Timing is confounded with parent-unit maturity and vintage in this sample and cannot be separated at n = 6.
- Observational association only. No causal identification.

**Provenance**

- Unresolved workbook-vs-well-level field differences for E03, E06, E10.
- Child LUW unavailable for E03, E05, E06, E10.
- Stage-1 candidate-generation script not preserved.

---

## 14. Future Work

Listed as untested directions, not as corrections to the present results.

**Counterfactual sensitivity testing.** Refit baselines over longer pre-event
histories and test alternative decline formulations, including hyperbolic and Arps
forms, reporting how each event's deviation moves under each specification. Whether
this would change the conclusions here is an open question. Reporting a deviation
alongside its specification sensitivity, rather than as a single number, would make
the metric substantially more interpretable.

**Matched-control design.** Assemble comparable parent units with no nearby child
development over the same calendar window, to absorb price-driven curtailment,
seasonal effects, and ordinary decline-model error.

**Geological stratification.** Restrict to a single field and landing zone, given
sufficient sample, to hold reservoir quality approximately constant.

**Well-level production.** Individually allocated or metered rates, removing the
dilution problem and making the unit of analysis match the physical mechanism.

**Pressure and depletion measurement.** Bottomhole or flowing wellhead pressure on
both wells, plus parent depletion state at the time of child stimulation.

**Completion and geometry detail.** Stage and cluster spacing, proppant and fluid per
foot, pump rate, treating pressure, as-drilled directional surveys, and landing zone.

**Operational history.** Downtime, workovers, choke schedules, compression changes,
and curtailment records, so that unexplained months such as E04's can be resolved
rather than flagged.

**Multivariable analysis.** With adequate sample size and the controls above,
evaluate timing, spacing, depletion, and completion intensity jointly rather than one
variable at a time.
