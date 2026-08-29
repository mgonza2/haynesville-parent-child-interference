# Haynesville Parent–Child Interference Study

A public-data event study of parent-unit production response in De Soto Parish, Louisiana.

---

## Executive Summary

- **Question.** When an operator drills a child well near an existing parent well, is the *timing* between the two developments associated with a measurable change in the parent unit's gas production?
- **Data.** Public Louisiana SONRIS records — monthly gas production, well attributes, and approximate wellbore geometry — for the Haynesville Shale in De Soto Parish.
- **Method.** An event study. For each event, a production trend is fit to the six months before the child completion, extrapolated across the six months after it, and compared against what the parent unit actually produced.
- **Sample.** 11 quality-controlled events, drawn from roughly 280 engineering-screened candidate pairs. Events were excluded by rules fixed before results were examined.
- **Conclusion.** **Timing alone did not show a stable or consistent relationship with parent-unit production deviation in this public-data sample.** Parent units moved in both directions, and the apparent strength of any timing relationship changed substantially depending on which quality filters were applied.

A significant part of this project was a **methodological correction made during data QA** — Louisiana reports production by *reporting unit*, not by individual well, which required redesigning the analysis. See [Critical Methodological Pivot](#critical-methodological-pivot).

---

## Primary Figure

![Timing gap versus six-month production deviation, primary-quality events](figures/02_timing_vs_impact_primary.png)

Six events with **Strong or Moderate baseline fit quality**, excluding one event carrying an operational-anomaly flag. This subset is defined by how well each parent unit's pre-event trend could be characterized and by a data-quality flag — **not** by the size or direction of the result. The full 11-event dataset appears in [Results](#results).

---

## Research Question

> Within a selected De Soto Parish Haynesville sample, is the timing between parent development and nearby child development associated with measurable deviations in parent-unit gas production?

Note the wording. This asks about *association* within *one selected sample*. It does not ask whether child wells cause parent-well damage, and this study is not designed to answer that.

---

## Why Parent–Child Interference Matters

A **parent well** is drilled first and produces into virgin reservoir pressure. As it produces, it draws down pressure and alters the local stress state in the rock around it.

A **child well** — often called an infill well — is drilled later into the same interval nearby. By the time it is completed, the rock it targets may no longer be virgin. Two things can follow:

- **Depletion effects.** The child well may target partially drained rock, so it may underperform relative to the parent.
- **Fracture interaction.** Hydraulic fractures propagate preferentially toward low-pressure regions. A child frac can grow asymmetrically toward the depleted parent, and in some cases connect directly to it. Operators observe these as "frac hits," which can damage parent-well performance, temporarily interrupt it, or occasionally increase it.

Two development variables are within an operator's control and are therefore of direct engineering interest:

- **Spacing** — how far apart the laterals are placed.
- **Timing** — how long the parent produces before the child is completed.

Timing is the variable studied here. The conventional expectation is that a longer gap means more parent depletion and therefore a greater contrast in stress and pressure between the two wells. Whether that translates into a consistent, measurable production signal in public data is the question this project tests.

---

## Study Area & Data

**Haynesville Shale, De Soto Parish, Louisiana.** A dry-gas unconventional play with dense horizontal development, a long enough production history to contain many parent–child sequences, and — importantly for this project — a public regulatory data portal.

All data comes from **Louisiana SONRIS** (Department of Energy and Natural Resources). Two categories of record are used, and the distinction between them matters throughout this study:

| Category | What it describes | Used for |
|---|---|---|
| **Well-level attributes** | Individual well: serial number, operator, field, reservoir, completion date | Candidate screening, timing calculation |
| **Well-level geometry** | Simplified public wellbore traces | Approximate lateral spacing and orientation |
| **LUW-level production** | Monthly gas volumes reported by **Lease/Unit/Well reporting entity** | All production analysis |

A **LUW** is a reporting entity, not a well. A single LUW may contain several producing wells, and its reported volume is their combined total. In the final sample, parent LUWs contain between 1 and 6 wells.

Because these are two different record types maintained for different purposes, their metadata does not always agree — a well's field designation and the field its reporting unit files under can differ. This repository keeps those values in **separate columns by source** rather than collapsing them. See [Metadata Provenance](#metadata-provenance).

---

## Candidate Screening

Candidate parent–child pairs were narrowed through a sequence of engineering filters. Selection at every stage used geometry, timing, and administrative metadata only — **production was never consulted during screening**, so candidate selection could not have been influenced by outcomes.

| Stage | Filter | Script |
|---|---|---|
| 1 | Identify spatially proximate well pairs in the study area | *not retained — see note below* |
| 2 | Timing gap ≥ 6 months; spacing 300–1,500 ft; matching reservoir; lateral orientation within 20° | `refine_candidate_pairs.py` |
| 3 | Same operator; same field where both are known | `tighten_candidate_pairs.py` |
| 4 | Select across timing buckets, preferring consistent geometry and avoiding reuse of wells | `select_balanced_shortlist.py`, `select_replacement_candidates.py` |

Stages 2–4 are archived under [`src/screening_archive/`](src/screening_archive/).

This workflow produced approximately **280 engineering-screened candidate pairs**. From these, shortlists were drawn across timing buckets.

**Production-reporting QA then reduced the usable sample substantially.** Requiring a stable parent LUW well count across the full thirteen-month window, requiring distinct parent and child LUWs, and requiring usable pre-event production eliminated most shortlisted candidates. The original shortlist of 15 event windows yielded 5 that passed. A replacement search added 6 more, for a final sample of **11 events**.

> **Scope of reproducibility.** The final 11-event analysis and figures are reproducible from the included analytical inputs. Earlier candidate-screening scripts are retained under `src/screening_archive/` for methodological transparency, but the complete upstream screening workflow is **not** fully reproducible from this repository, because the initial candidate-generation script and the intermediate source files were not retained. The archived scripts document the filters and thresholds that were applied; they will not run from a fresh clone. See [`src/screening_archive/README.md`](src/screening_archive/README.md).

---

## Critical Methodological Pivot

**This is the most important engineering decision in the project.**

**Original plan.** Perform decline-curve analysis on individual parent wells. Fit a decline to each parent well before the child completion, forecast forward, and measure the difference. This is the textbook approach and it is what the project set out to do.

**QA discovery.** While attaching LUW codes to candidate wells in order to check that parents and children belonged to different reporting units, a structural feature of the data became clear: **Louisiana SONRIS reports production at the LUW level, and a LUW can contain multiple wells.** The monthly volume associated with a "parent well" was in several cases the combined output of several wells sharing a reporting unit.

**Why this mattered.** Treating an aggregated LUW volume as if it were one well's production would have been misleading in two compounding ways:

1. Decline parameters fit to a multi-well aggregate do not describe any individual wellbore.
2. Dividing the total by well count would have been worse, not better — it would have manufactured a plausible-looking per-well number that corresponds to no actual measurement, since wells on a unit are at different ages and rates.

**Decision.** Rather than proceed with an analysis whose central quantity would have been mislabeled, the study was redesigned around the unit the data actually describes. The unit of analysis became the **parent LUW**, and a **stable-unit requirement** was added: the reported well count must be constant and at least one across the entire event window, so that a change in reported production cannot be explained by a well being added to or removed from the reporting unit.

**Consequences, stated plainly.** The redesign cost sample size and resolution. A unit-level signal is diluted — if one well on a six-well unit is affected, the effect on the reported total is proportionally smaller. Some genuine interference may therefore be invisible at this resolution. That is a real limitation of what public Louisiana data can support, and it is preferable to a confidently-presented number describing something that was never measured.

**Production volumes in this repository are never described as individual-well production, and are never divided by well count.**

---

## Event-Study Method

Each event is anchored on the child well's completion date.

```
Months  -6  -5  -4  -3  -2  -1     0     +1  +2  +3  +4  +5  +6
        └───────────────────────┘   │     └───────────────────────┘
          Pre-event baseline      Event         Post-event
          (trend is fit here)   (child      (trend is extrapolated
                                completion)   and compared here)
```

**Baseline.** A log-linear trend is fit to the six pre-event monthly gas volumes:

```
ln(q) = intercept + slope × t
```

Taking the natural log of an exponential decline yields a straight line, so ordinary least squares on `ln(q)` recovers the decline rate. The implied monthly rate is `exp(slope) − 1`.

**Counterfactual.** The fitted trend is extrapolated across months +1 to +6 and summed to give expected cumulative gas.

> **A note on terminology.** "Counterfactual" here means *the projection of the unit's own recent trend*, nothing stronger. Six months of log-linear extrapolation is a short-horizon trend projection, not a calibrated decline forecast and not a reserves estimate. It is also not decline-curve analysis in the reserves-engineering sense — there is no hyperbolic *b*-factor, no terminal decline, no EUR, and the fit is to a multi-well unit rather than a wellbore. The term is used because the metric needs an explicit baseline to measure against, and stating that baseline plainly is better than leaving it implicit.

**Six-month deviation.**

```
Deviation = (Actual post-event cumulative gas − Expected post-event cumulative gas)
            / Expected post-event cumulative gas
```

The metric is deliberately named *deviation*, not *impact*. It measures distance from
a fitted trend, which is not the same thing as an effect. This is the
`six_month_deviation` column in the output data.

**Month 0 is excluded from the impact calculation** — it is a partial, transitional month containing the completion itself. It is still required to satisfy the well-count stability check.

**Interpretation.** A result is read as *associated with a deviation from the parent unit's own pre-event production trend*. It is not evidence that the child completion produced that deviation. Many things other than a child well can move a unit's production over six months.

---

## Quality Control

Every event in the final sample satisfies all of the following:

- **Distinct reporting units.** Parent and child must belong to different LUWs, otherwise the child's own production would enter the parent's post-event volume.
- **Stable well count.** The parent LUW's reported well count is constant and ≥ 1 across all thirteen months, month 0 included.
- **Usable pre-event production.** Six months of positive reported gas, sufficient to fit a baseline.
- **QC decided before results.** Every exclusion rule was fixed before deviations were examined. No event was removed because its result was inconvenient.

**Baseline fit quality** is graded by the R² of the log-linear fit and carried through the entire analysis:

| Quality | R² | Treatment |
|---|---|---|
| Strong | ≥ 0.70 | Primary tier |
| Moderate | 0.40 – 0.70 | Primary tier |
| Weak | < 0.40 | Retained in the exploratory dataset; does not drive conclusions |

A **Weak** grade means the pre-event trend was poorly characterized, so the counterfactual built on it is unreliable — regardless of how large the resulting deviation looks.

**Operational-anomaly flag.** One event (LUW 616864) carries a flag for an isolated depressed month inside its baseline window. It is retained in the full dataset for transparency and excluded from the filtered groups. See [Operational-Anomaly Example](#operational-anomaly-example).

---

## Results

All 11 QC-passing events. Deviation is relative to each unit's own pre-event trend.

| Event | Timing (mo) | Spacing (ft) | Parent LUW | Wells | Baseline R² | Quality | 6-mo deviation | Tier | Flag |
|---|---|---|---|---|---|---|---|---|---|
| E01 | 6.2 | 331 | 615665 | 6 | 0.959 | Strong | −16.8% | Primary | |
| E02 | 9.7 | 1,060 | 618131 | 1 | 0.090 | Weak | −16.8% | Sensitivity | |
| E03 | 10.5 | 725 | 616960 | 6 | 0.605 | Moderate | −11.2% | Primary | |
| E04 | 11.7 | 1,085 | 616864 | 5 | 0.639 | Moderate | +904.4% | Sensitivity | Operational anomaly |
| E05 | 13.3 | 914 | 615402 | 5 | 0.931 | Strong | +15.2% | Primary | |
| E06 | 18.3 | 910 | 616120 | 1 | 0.868 | Strong | +5.9% | Primary | |
| E07 | 20.2 | 762 | 616893 | 4 | 0.371 | Weak | +176.8% | Sensitivity | |
| E08 | 32.1 | 1,006 | 617209 | 2 | 0.221 | Weak | +50.8% | Sensitivity | |
| E09 | 51.5 | 918 | 617225 | 1 | 0.704 | Strong | +145.0% | Primary | |
| E10 | 56.8 | 808 | 617185 | 3 | 0.260 | Weak | −22.1% | Sensitivity | |
| E11 | 109.6 | 876 | 615962 | 4 | 0.508 | Moderate | +54.4% | Primary | |

Full detail, including baseline slopes, expected and actual volumes, metadata provenance, and per-event notes: [`data/final_event_summary.csv`](data/final_event_summary.csv).

The exploratory dataset spans timing gaps from 6 to 110 months and includes four events whose baselines are too poorly fit to interpret confidently. Shown together, and with the anomalous observation identified:

![Timing gap versus six-month production deviation, all 11 events](figures/01_timing_vs_impact_all.png)

The vertical axis is broken so that one very large value does not compress the rest of the sample into a line.

---

## Sensitivity Analysis

Rather than report one correlation, the timing relationship is recomputed under four nested inclusion rules. Both Pearson (linear) and Spearman (rank) correlations are reported, because with a sample this small they can diverge sharply.

| Group | Definition | N | Pearson r | Spearman ρ | Median deviation | Positive | Negative |
|---|---|---|---|---|---|---|---|
| **A** | All QC-passing events | 11 | −0.141 | +0.300 | +15.2% | 7 | 4 |
| **B** | Excluding LUW 616864 anomaly | 10 | +0.235 | +0.442 | +10.6% | 6 | 4 |
| **C** | Strong + Moderate, excluding anomaly | 6 | +0.559 | +0.886 | +10.6% | 4 | 2 |
| **D** | Strong baselines only | 4 | +0.987 | +0.800 | +10.6% | 3 | 1 |

**The most important thing in this table is how much the answer moves.** The Pearson correlation ranges from −0.141 to +0.987 and changes sign, driven entirely by which quality and anomaly rules are applied — not by any change to the underlying data.

**Group C and Group D are not evidence of a timing relationship.** They are small subsets in which the correlation happens to be high, and they are unstable:

- In Group D (n = 4), removing E09 alone moves Pearson from +0.987 to +0.758 and Spearman from +0.800 to +0.500.
- In Group C (n = 6), removing E11 alone moves Pearson from +0.559 to +0.988.

Leave-one-out results for every event in Groups C and D are reproducible in [`analysis/final_correlation_diagnostics.csv`](analysis/final_correlation_diagnostics.csv).

There is also a **confound**. In this sample, longer timing gaps coincide with older, lower-rate parent units (Spearman between timing gap and expected six-month volume within the primary tier: −0.771; between parent completion year and timing gap across all events: −0.602). Long-gap parents are simply older wells. Timing and unit maturity cannot be separated at n = 6.

p-values are deliberately not reported. With N between 4 and 11, and with group membership determined by a quality filter rather than random sampling, a significance test would imply more inferential weight than this design can carry.

---

## Counterfactual Sensitivity

A diagnostic scan compared the six-month deviation against several candidate explanatory variables, not just timing.

Across the ten non-anomalous events:

| Variable | Pearson r | Spearman ρ |
|---|---|---|
| **Fitted pre-event decline rate** | **−0.842** | **−0.915** |
| Expected six-month gas | −0.507 | −0.406 |
| Timing gap | +0.235 | +0.442 |
| Parent LUW well count | −0.201 | −0.167 |
| Approximate spacing | +0.152 | +0.224 |

**Across the non-anomalous events, production deviation was more strongly associated with the fitted pre-event decline rate than with parent–child timing, indicating that the six-month event metric is sensitive to counterfactual specification. This limits how confidently large positive or negative deviations can be attributed to development timing.**

The mechanism is arithmetic and visible in the metric itself: the counterfactual is a six-month extrapolation, so the size of the forecast — and therefore the size of the ratio built on it — moves directly with the fitted slope. Where the fitted baseline is steep, the forecast denominator is small and the resulting percentage is large.

**What this does not establish.** This analysis does not determine what the true counterfactual production would have been. It does not establish that the exponential form is wrong for these units, that any specific deviation is caused by model specification, or that an alternative decline model would produce different conclusions. The association between fitted slope and deviation is measured; its cause is not identified. Testing alternative decline formulations and longer pre-event histories is [future work](#what-i-would-do-with-proprietary-data).

---

## Case Studies

### Clean negative case — LUW 615665

![Event E01, LUW 615665](figures/03_negative_case_615665.png)

A six-well parent unit with the best-characterized baseline in the sample (R² = 0.959) and the **tightest spacing** (331 ft) at a **6.2-month** timing gap. Actual production over the following six months came in **16.8% below** the trend the unit had been holding.

This is the single most defensible observation in the study. The baseline is well behaved, the unit is stable, and the divergence begins near the event month. It is consistent with the conventional parent–child interference expectation — and it is one observation.

### Contrasting positive case — LUW 617225

![Event E09, LUW 617225](figures/04_positive_case_617225.png)

A single-well parent unit at a **51.5-month** timing gap and 918 ft spacing, also Strong (R² = 0.704), producing **145.0% above** its extrapolated baseline.

The two cases together are the clearest statement of the study's result: **parent-unit responses in this sample are heterogeneous.** They differ in direction and magnitude, and the difference is not explained by timing alone. E09 also illustrates the counterfactual sensitivity discussed above — its steep fitted baseline (−15.0%/month) projects the unit toward 27 MMCF/month while actual production flattens near 110, with no visible trend break at month 0.

### Operational-Anomaly Example

![Event E04, LUW 616864](figures/05_anomaly_case_616864.png)

LUW 616864 reports **123,112 MCF in month −1**, against roughly 921,000 MCF the month before and 934,000 MCF the month after. That one depressed month falls inside the baseline fit window, steepening the fitted trend to −33.5%/month and driving the six-month forecast down to 360 MMCF against 3,613 MMCF actual — a **+904%** deviation.

The value was verified against the raw SONRIS export, so it is what the state reports. Its cause is not identifiable from public data; a shut-in, a curtailment, or a reporting irregularity are all consistent with it.

**This is not a child-well benefit and is never presented as one.** It is an example of how a single unexplained operational month inside a short fit window propagates into a very large deviation — and of why the operational-anomaly flag and the baseline quality grades exist.

---

## Engineering Interpretation

**Timing alone did not show a stable or consistent relationship with parent-unit production deviation in this public-data sample.**

Three observations support that:

1. Parent units deviated in both directions. Among the ten non-anomalous events, 6 were above their baseline and 4 below.
2. The strength and sign of the timing correlation depended on which inclusion rules were applied, ranging from −0.141 to +0.987.
3. Where a correlation did appear, it was confounded with parent-unit maturity and accompanied by a stronger association with the fitted baseline slope.

**This is not a finding that timing does not matter.** A small public-data sample failing to isolate a relationship is weak evidence about the physical mechanism. Parent–child interference is well documented in the industry literature using data this study does not have.

Uncontrolled variables that plausibly contribute to the observed heterogeneity include **depletion state** at the time of child stimulation, **geology** across seven different fields, **spacing**, **completion design**, and **operating conditions** such as choke management, compression, shut-ins, and curtailment. None of these were measured here, and none is claimed as a demonstrated cause.

---

## Limitations

**Data structure**

- Production is reported at **LUW/unit level**, not individual-well level. Parent units here contain 1 to 6 wells, so a single-well response is diluted in the reported total.
- Wellbore geometry is **approximate**, using simplified straight-line public traces. Reported spacing is not true downhole lateral separation, and no vertical separation between landing targets is available.
- **Completion date is a proxy** for development timing. Actual frac timing, flowback schedule, and offset shut-in timing are not public.

**Analytical**

- **Small exploratory sample**: 11 events, 6 in the primary tier, 4 with Strong baselines.
- **Six-month counterfactual.** A short window, fit with a log-linear form. As shown in [Counterfactual Sensitivity](#counterfactual-sensitivity), the metric carries meaningful specification sensitivity.
- The impact metric is a **ratio with the forecast in the denominator**, so it is unbounded when the forecast is small.
- **Geology is not controlled.** Events span seven fields with differing reservoir quality and depth.
- **No bottomhole pressure or depletion measurement** on either parent or child.
- **No completion design detail** — no stage spacing, cluster spacing, proppant loading, fluid intensity, pump rate, or treating pressure.
- **No shut-in, workover, or curtailment history.** The stable-unit screen holds well *count* constant but cannot detect changes in operating condition.
- **Observational association only.** No causal identification.

**Metadata provenance**

Field and operator are recorded as **separate columns by source**, because the sources describe different things and disagreement between them is not necessarily an error. A blank always means the source does not cover that event; no value is imputed.

| Column | Source | Coverage |
|---|---|---|
| `parent_well_field` | Well-level screening record | 11 / 11 |
| `parent_luw_reporting_field` | Field shown on the LUW production report | 6 / 11 |
| `workbook_field` | Value recorded in the project master workbook | 11 / 11 |
| `current_well_operator` | Well-level screening record | 11 / 11 |
| `production_report_operator` | Reporting organization on the LUW production report | 6 / 11 |

- **Well-level vs. LUW-reporting field** differ for E04 and E09. A well's field designation and the field its reporting unit files under are distinct attributes; neither is treated as correct.
- **Workbook vs. well-level field** differ for **E03, E06, and E10**. No LUW production report is retained for these three events, so the disagreement cannot be adjudicated from project files. **Both values are preserved and neither is labelled wrong.** This is an open provenance question. It does not affect any production calculation.
- **Operator names differ between sources** — production reports show Chesapeake, SWN Production, and Brix Operating where the current well-level record shows Expand Operating. This plausibly reflects asset ownership at different points in time rather than a data error, though the repository does not attempt to verify the ownership history. Both values are retained. One analytical consequence: the screening step enforced same-operator pairs using the *current* operator, so that condition may not have held at the time of the event.

---

## What I Would Do With Proprietary Data

Public data cannot resolve the questions this analysis raises. A stronger study would need:

**Well-level production.** Individually allocated or metered rates rather than LUW aggregates. This is the single largest constraint — it removes the dilution problem and makes the unit of analysis match the physical mechanism.

**Pressure data.** Bottomhole or reliable flowing wellhead pressure on both wells, and **parent depletion state at the time of child stimulation**. Interference is fundamentally a pressure-communication phenomenon; without pressure the study infers a pressure effect from a rate signal with many competing causes.

**Completion design.** Stage spacing, cluster spacing, proppant per foot, fluid per foot, pump rate, treating pressure, and diverter usage for both wells. Completion designs changed materially across the 2015–2024 span of this sample, so a timing effect cannot currently be separated from a completion-intensity effect.

**As-drilled directional surveys.** True three-dimensional lateral separation and **landing zone**, rather than straight-line surface-to-bottomhole approximations. Vertical separation between targets is likely as important as lateral spacing and is entirely absent here.

**Rock properties and frac diagnostics.** Petrophysical and geomechanical logs, plus microseismic, tracer, or pressure-interference testing to establish whether communication actually occurred rather than inferring it from a production curve.

**Operational history.** Downtime, workovers, choke schedules, compression changes, and curtailment records. Event E04 shows that one unexplained operational month can produce a +904% result; without these logs, large deviations remain ambiguous.

**Longer production histories and a matched-control design.** Enough events within a single field and landing zone to hold geology roughly constant, plus a control group of comparable parent units with *no* nearby child development over the same calendar window. Controls would absorb price-driven curtailment, seasonal effects, and ordinary decline-model error.

**Decline-model sensitivity testing.** Refit baselines over longer pre-event histories, test alternative decline formulations including hyperbolic and Arps forms, and report how each event's deviation moves under each specification. Reporting a deviation alongside its specification sensitivity — rather than as a single number — would make the metric substantially more interpretable. Whether this would change the conclusions here is an open question.

**Multivariable analysis.** With adequate sample size and the controls above, timing, spacing, depletion, and completion intensity could be evaluated jointly rather than one variable at a time.

---

## Repository Structure

```
haynesville-parent-child-interference/
├── README.md
├── LICENSE                    MIT for code; SONRIS data attributed to its source agency
├── requirements.txt
├── .gitignore
│
├── data/
│   ├── raw_monthly_events.csv       Monthly panel: 143 rows, 11 events × 13 months
│   ├── event_metadata.csv           Static per-event attributes and provenance columns
│   └── final_event_summary.csv      Generated. All computed results, 11 events
│
├── analysis/
│   ├── Haynesville_Parent_Child_Master_Analysis.xlsx    Original working workbook
│   ├── final_findings.md                                Full written findings
│   ├── final_sensitivity_results.csv                    Generated. Four groups
│   └── final_correlation_diagnostics.csv                Generated. Robustness checks
│
├── figures/                   Generated. Five publication figures
│
├── src/
│   ├── final_event_analysis.py      The reproducible final analysis
│   └── screening_archive/           Methodological record; NOT required to
│       ├── README.md                reproduce the final analysis, and will
│       ├── refine_candidate_pairs.py        not run from a fresh clone
│       ├── tighten_candidate_pairs.py
│       ├── select_balanced_shortlist.py
│       └── select_replacement_candidates.py
│
└── docs/
    └── methodology.md         Detailed technical methodology
```

`data/raw_monthly_events.csv` and `data/event_metadata.csv` are **inputs**. Everything else marked "Generated" is produced by `src/final_event_analysis.py`.

**Scope of reproducibility.** The final analysis, sensitivity calculations, diagnostics, and all five figures regenerate from the inputs above. The upstream candidate-screening workflow does not — see [Candidate Screening](#candidate-screening) and [`src/screening_archive/README.md`](src/screening_archive/README.md).

---

## Reproducing the Analysis

From the repository root:

```bash
pip install -r requirements.txt
python src/final_event_analysis.py
```

This regenerates, overwriting in place:

- `data/final_event_summary.csv`
- `analysis/final_sensitivity_results.csv`
- `analysis/final_correlation_diagnostics.csv`
- all five figures in `figures/`

It also prints the event table, the sensitivity table, and both robustness diagnostics to the console, so the results can be checked without opening a file.

No result value is hardcoded anywhere. Every deviation, correlation, and figure is computed from the monthly panel at run time. Requires Python 3.9+, pandas, numpy, and matplotlib.

**What this does not cover.** This command reproduces the final 11-event analysis only. It does not reproduce the candidate-screening workflow that produced those 11 events — see [Candidate Screening](#candidate-screening). Nothing in `src/screening_archive/` needs to be run first, and nothing in it will run from a fresh clone.

---

## Data Sources

All underlying data is public record from the **Louisiana Department of Energy and Natural Resources**, accessed through the SONRIS system.

| Source | URL |
|---|---|
| SONRIS portal | https://sonris.com/ |
| Well attributes (SONRIS GIS Layer 4) | https://sonris-gis.dnr.la.gov/arcgis/rest/services/DNRSvc/OC/MapServer/4 |
| Wellbore geometry (SONRIS GIS Layer 10) | https://sonris-gis.dnr.la.gov/arcgis/rest/services/DNRSvc/OC/MapServer/10 |
| Ad-hoc report guide | https://www.dnr.louisiana.gov/assets/OC/SONRIS/adhocV3.pdf |
| LUW reporting guide | https://www.dnr.louisiana.gov/assets/OC/SONRIS/DataEntry/LUW5.pdf |

This project is independent. It is not affiliated with, reviewed by, or endorsed by the State of Louisiana or any of its agencies, or by any operator named in the data.

---

## About This Project

An independent undergraduate petroleum-engineering project, motivated by conversations with a practicing reservoir engineer about parent–child interference and by an interest in working through a real field-development question using data that is actually available rather than a textbook dataset.

The goal was a transparent, reproducible analysis — not a peer-reviewed field-development study. Its most useful outcome may be the methodological one: discovering during QA that the data described something other than what the original plan assumed, and redesigning the analysis around what the data actually measures.

Corrections and methodological criticism are welcome.

---

## Further Reading in This Repository

- [`docs/methodology.md`](docs/methodology.md) — detailed technical methodology, equations, QC rules, and definitions
- [`analysis/final_findings.md`](analysis/final_findings.md) — full written findings, key results, limitations, and future work
