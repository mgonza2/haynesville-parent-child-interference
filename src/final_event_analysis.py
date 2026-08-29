"""
Haynesville Parent-Child Interference: Event Study of Parent-Unit Production Response
====================================================================================

Final reproducible analysis script.

WHAT THIS SCRIPT DOES
---------------------
1. Reads two clean input CSVs:
       data/raw_monthly_events.csv  -- monthly gas production for each parent LUW,
                                       already aligned to event time (-6 .. +6)
       data/event_metadata.csv      -- static attributes for each of the 11 events
2. Fits a log-linear (exponential) baseline trend to the six PRE-event months.
3. Forecasts months +1 .. +6 and compares forecast gas to actual gas.
4. Writes  data/final_event_summary.csv
5. Writes  analysis/final_sensitivity_results.csv
6. Writes  figures/01 .. figures/05

WHAT THE NUMBERS MEAN
---------------------
The unit of analysis is the PARENT LUW (Lease/Unit/Well reporting entity), because
Louisiana SONRIS reports production at LUW level, not at individual-well level.
Many LUWs contain several wells. Production is therefore NEVER divided by well count.

    Deviation = (actual 6-month post-event gas - expected 6-month post-event gas)
                / expected 6-month post-event gas

"Expected" means "what the parent unit's own pre-event trend projected". A negative
deviation means the unit produced below its own pre-event trend after the child
completion. This is an ASSOCIATION with a deviation from trend. It does NOT show
that the child well caused the deviation. The metric is named "deviation" rather
than "impact" for exactly that reason.

EVENT-TIME CONVENTION
---------------------
    relative month  -6 .. -1  = Pre    (baseline fit uses these six months)
    relative month   0        = Event  (child completion month; EXCLUDED from deviation)
    relative month  +1 .. +6  = Post   (response window)

The regression x-variable is  x = relative_month + 7,  so:
    Pre  months -6..-1  ->  x = 1..6
    Event month  0      ->  x = 7      (skipped: not fit, not forecast)
    Post months +1..+6  ->  x = 8..13
This keeps calendar time moving through the event month without letting the event
month enter either the fit or the deviation calculation.

HOW TO RUN
----------
    python src/final_event_analysis.py

Run it from the repository root. Only pandas, numpy and matplotlib are required.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # write PNG files without needing a display
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Paths. Everything is relative to the repository root, which is the parent
# directory of the folder holding this script.
# ---------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

RAW_MONTHLY_CSV = ROOT / "data" / "raw_monthly_events.csv"
METADATA_CSV = ROOT / "data" / "event_metadata.csv"

EVENT_SUMMARY_CSV = ROOT / "data" / "final_event_summary.csv"
SENSITIVITY_CSV = ROOT / "analysis" / "final_sensitivity_results.csv"
FIGURE_DIR = ROOT / "figures"

# ---------------------------------------------------------------------------
# Analysis constants
# ---------------------------------------------------------------------------

X_OFFSET = 7           # converts relative month to regression x (see docstring)
N_PRE_MONTHS = 6       # months -6 .. -1
N_POST_MONTHS = 6      # months +1 .. +6

R2_STRONG = 0.70       # baseline quality thresholds
R2_MODERATE = 0.40

ANOMALY_LUW = "616864"     # pre-identified operational anomaly
NEGATIVE_CASE_LUW = "615665"   # clean strong negative case -> figure 03
POSITIVE_CASE_LUW = "617225"   # clean strong positive case -> figure 04

# Plot colours, kept consistent across every figure.
COLOR_STRONG = "#1f4e79"    # dark blue
COLOR_MODERATE = "#2e8b57"  # green
COLOR_WEAK = "#9a9a9a"      # grey
COLOR_ANOMALY = "#c0392b"   # red
COLOR_ACTUAL = "#1f4e79"
COLOR_FORECAST = "#c0392b"

QUALITY_COLORS = {
    "Strong": COLOR_STRONG,
    "Moderate": COLOR_MODERATE,
    "Weak": COLOR_WEAK,
}


# ---------------------------------------------------------------------------
# Step 1: load inputs
# ---------------------------------------------------------------------------

def load_inputs():
    """Read the two input CSVs and do basic shape checks."""
    monthly = pd.read_csv(RAW_MONTHLY_CSV, parse_dates=["calendar_month"])
    # Read metadata as text first so LUW codes and serials keep their exact form,
    # then convert only the genuinely numeric columns back.
    meta = pd.read_csv(METADATA_CSV, dtype=str)
    for column in ("timing_gap_months", "approx_spacing_ft"):
        meta[column] = pd.to_numeric(meta[column])

    # LUW codes are identifiers, not numbers. Keep them as text everywhere.
    monthly["parent_luw"] = monthly["parent_luw"].astype(str)

    # Blank provenance fields mean "this source does not cover this event".
    # Keep them as empty strings so they never look like a missing measurement.
    for column in ("child_luw", "parent_luw_reporting_field", "production_report_operator"):
        meta[column] = meta[column].fillna("")

    # Every event must have exactly 13 monthly rows: 6 pre + 1 event + 6 post.
    counts = monthly.groupby("event_id").size()
    expected_rows = N_PRE_MONTHS + 1 + N_POST_MONTHS
    bad = counts[counts != expected_rows]
    if len(bad) > 0:
        raise ValueError(f"Events without {expected_rows} monthly rows: {list(bad.index)}")

    if len(meta) != counts.shape[0]:
        raise ValueError("Metadata rows and monthly-panel events do not match.")

    return monthly, meta


# ---------------------------------------------------------------------------
# Step 2: baseline fit
# ---------------------------------------------------------------------------

def fit_log_linear_baseline(x, gas):
    """
    Fit ln(gas) = intercept + slope * x by ordinary least squares.

    This is the standard exponential-decline assumption written in a straight-line
    form: taking the natural log of an exponential decline gives a straight line,
    so a simple linear fit on ln(gas) recovers the decline.

    Returns (slope, intercept, r_squared).
    """
    x = np.asarray(x, dtype=float)
    ln_gas = np.log(np.asarray(gas, dtype=float))

    slope, intercept = np.polyfit(x, ln_gas, 1)

    # R-squared of a simple linear fit is the square of the correlation coefficient.
    r_squared = float(np.corrcoef(x, ln_gas)[0, 1] ** 2)

    return float(slope), float(intercept), r_squared


def classify_baseline(r_squared):
    """Turn baseline R-squared into the project's quality label."""
    if r_squared >= R2_STRONG:
        return "Strong"
    if r_squared >= R2_MODERATE:
        return "Moderate"
    return "Weak"


def forecast_gas(slope, intercept, x):
    """Back-transform the fitted line to gas units: gas = exp(intercept + slope*x)."""
    return np.exp(intercept + slope * np.asarray(x, dtype=float))


# ---------------------------------------------------------------------------
# Step 3: analyse one event
# ---------------------------------------------------------------------------

def analyse_event(event_rows):
    """
    Run the full event calculation for a single parent LUW.

    `event_rows` is the 13-month slice of the monthly panel for one event.
    Returns a dict of results plus the fitted trend for plotting.
    """
    rows = event_rows.sort_values("relative_month").copy()
    rows["regression_x"] = rows["relative_month"] + X_OFFSET

    pre = rows[rows["phase"] == "Pre"]
    post = rows[rows["phase"] == "Post"]

    # --- baseline fit on the six pre-event months ---
    slope, intercept, r_squared = fit_log_linear_baseline(
        pre["regression_x"], pre["gas_mcf"]
    )

    # exp(slope) - 1 is the fractional change per month implied by the fit.
    # Negative = declining, positive = increasing.
    monthly_rate = float(np.exp(slope) - 1.0)

    # --- forecast and compare over months +1 .. +6 ---
    expected_gas = float(forecast_gas(slope, intercept, post["regression_x"]).sum())
    actual_gas = float(post["gas_mcf"].sum())
    deviation = (actual_gas - expected_gas) / expected_gas

    # --- stable-unit QC: well count constant and at least 1 across ALL 13 months ---
    wells = rows["well_count"]
    stable = bool(wells.min() == wells.max() and wells.min() >= 1)

    # The fitted trend evaluated at every month in the window, for the figures.
    rows["fitted_trend_mcf"] = forecast_gas(slope, intercept, rows["regression_x"])

    return {
        "event_id": rows["event_id"].iloc[0],
        "parent_luw": rows["parent_luw"].iloc[0],
        "parent_luw_well_count": int(wells.min()),
        "baseline_slope_ln_per_month": slope,
        "baseline_decline_rate_monthly": monthly_rate,
        "baseline_r2": r_squared,
        "baseline_quality": classify_baseline(r_squared),
        "expected_six_month_gas_mcf": expected_gas,
        "actual_six_month_gas_mcf": actual_gas,
        "six_month_deviation": deviation,
        "qc_status": "PASS" if stable else "FAIL",
        "_trace": rows,   # kept for plotting, dropped before writing the CSV
    }


# ---------------------------------------------------------------------------
# Step 4: build the final event summary table
# ---------------------------------------------------------------------------

def build_event_summary(monthly, meta):
    """Run every event, join the static metadata, and write the summary CSV."""
    results = []
    traces = {}

    for event_id, event_rows in monthly.groupby("event_id"):
        result = analyse_event(event_rows)
        traces[event_id] = result.pop("_trace")
        results.append(result)

    calc = pd.DataFrame(results)

    summary = meta.merge(calc, on=["event_id", "parent_luw"], how="inner", validate="1:1")

    # An event is Primary only if its baseline is Strong or Moderate AND it carries
    # no anomaly flag. Weak and anomalous events stay in the sensitivity tiers.
    summary["analysis_tier"] = np.where(
        (summary["baseline_quality"] == "Weak") | (summary["anomaly_flag"] == "Yes"),
        "Sensitivity",
        "Primary",
    )
    summary["six_month_deviation_pct"] = summary["six_month_deviation"] * 100.0

    summary = summary.sort_values("timing_gap_months").reset_index(drop=True)

    column_order = [
        "event_id", "parent_serial", "child_serial", "parent_luw", "child_luw",
        # Field and operator are deliberately NOT collapsed into one column each.
        # The well-level screening record, the LUW production-reporting record and
        # the project workbook are three different sources that do not always agree,
        # and the disagreements are informative rather than errors to be picked over.
        # Blank means the source does not cover that event, never an imputed value.
        "parent_well_field", "parent_luw_reporting_field", "workbook_field",
        "current_well_operator", "production_report_operator",
        "parent_well_name", "child_well_name",
        "parent_completion_date", "child_completion_date",
        "timing_gap_months", "approx_spacing_ft", "parent_luw_well_count",
        "baseline_slope_ln_per_month", "baseline_decline_rate_monthly",
        "baseline_r2", "baseline_quality",
        "expected_six_month_gas_mcf", "actual_six_month_gas_mcf",
        "six_month_deviation", "six_month_deviation_pct",
        "qc_status", "anomaly_flag", "analysis_tier", "source_group", "notes",
    ]
    summary = summary[column_order]

    summary.to_csv(EVENT_SUMMARY_CSV, index=False, float_format="%.6f")
    print(f"Wrote {EVENT_SUMMARY_CSV.relative_to(ROOT)}  ({len(summary)} events)")

    return summary, traces


# ---------------------------------------------------------------------------
# Step 5: sensitivity analysis
# ---------------------------------------------------------------------------

def sensitivity_groups(summary):
    """
    Define the four comparison groups.

    The groups are nested filters on baseline quality and the anomaly flag. They are
    defined by rules fixed before the results were seen, not by which events give a
    convenient answer.
    """
    not_anomaly = summary["anomaly_flag"] != "Yes"
    good_baseline = summary["baseline_quality"].isin(["Strong", "Moderate"])
    strong_baseline = summary["baseline_quality"] == "Strong"

    return [
        ("A. All QC-passing events",
         "Every event that passed the stable-unit screen.",
         summary),
        ("B. Excluding LUW 616864 anomaly",
         "Drops the pre-flagged operational-anomaly event.",
         summary[not_anomaly]),
        ("C. Strong + Moderate, excluding anomaly",
         "Primary tier: baseline R-squared >= 0.40 and no anomaly flag.",
         summary[good_baseline & not_anomaly]),
        ("D. Strong baselines only",
         "Baseline R-squared >= 0.70 and no anomaly flag.",
         summary[strong_baseline & not_anomaly]),
    ]


def spearman_corr(a, b):
    """Spearman rank correlation without requiring SciPy."""
    a_rank = pd.Series(a).rank(method="average")
    b_rank = pd.Series(b).rank(method="average")
    return float(a_rank.corr(b_rank, method="pearson"))


def correlation_metrics(group):
    """
    Pearson and Spearman correlation between timing gap and six-month deviation.

    Pearson measures a straight-line relationship. Spearman measures whether the
    ranks move together, so it is far less sensitive to one extreme value. Both are
    reported because with N this small they can disagree sharply.

    Returns NaN when there are fewer than three points, because a correlation on
    two points is meaningless (it is always exactly +/-1).
    """
    timing = group["timing_gap_months"]
    deviation = group["six_month_deviation"]

    if len(group) < 3:
        return np.nan, np.nan

    return (
        float(timing.corr(deviation, method="pearson")),
        spearman_corr(timing, deviation),
    )


def run_sensitivity(summary):
    """Compute the sensitivity table and write it to analysis/."""
    rows = []

    for name, description, group in sensitivity_groups(summary):
        pearson, spearman = correlation_metrics(group)
        deviations = group["six_month_deviation"]

        rows.append({
            "group": name,
            "definition": description,
            "n": int(len(group)),
            "pearson_r_timing_vs_deviation": pearson,
            "spearman_rho_timing_vs_deviation": spearman,
            "median_deviation": float(deviations.median()),
            "median_deviation_pct": float(deviations.median() * 100.0),
            "mean_deviation": float(deviations.mean()),
            "mean_deviation_pct": float(deviations.mean() * 100.0),
            "n_positive": int((deviations > 0).sum()),
            "n_negative": int((deviations < 0).sum()),
            "events": " ".join(sorted(group["event_id"])),
        })

    table = pd.DataFrame(rows)
    table.to_csv(SENSITIVITY_CSV, index=False, float_format="%.4f")
    print(f"Wrote {SENSITIVITY_CSV.relative_to(ROOT)}  ({len(table)} groups)")

    return table


# ---------------------------------------------------------------------------
# Step 5b: correlation diagnostics
#
# These are robustness checks, not additional results. Two questions:
#   1. How much does each correlation move if one single event is removed?
#      With N of 4 to 6, one point can carry the whole answer.
#   2. Is timing actually the variable most strongly associated with the
#      deviation, or is something else a better explanation?
# ---------------------------------------------------------------------------

CANDIDATE_CORRELATES = [
    "timing_gap_months",
    "baseline_decline_rate_monthly",
    "expected_six_month_gas_mcf",
    "approx_spacing_ft",
    "parent_luw_well_count",
    "baseline_r2",
]


def run_diagnostics(summary):
    """Leave-one-out stability plus a scan of alternative correlates."""
    rows = []

    checked_groups = [
        (name, group) for name, _, group in sensitivity_groups(summary)
        if name.startswith(("C.", "D."))
    ]

    # --- 1. leave-one-out stability ---
    for name, group in checked_groups:
        pearson, spearman = correlation_metrics(group)
        rows.append({"check": "leave_one_out", "group": name, "removed_event": "(none)",
                     "variable": "timing_gap_months", "n": len(group),
                     "pearson_r": pearson, "spearman_rho": spearman})

        for event_id in group["event_id"]:
            reduced = group[group["event_id"] != event_id]
            pearson, spearman = correlation_metrics(reduced)
            rows.append({"check": "leave_one_out", "group": name, "removed_event": event_id,
                         "variable": "timing_gap_months", "n": len(reduced),
                         "pearson_r": pearson, "spearman_rho": spearman})

    # --- 2. alternative correlates of the deviation ---
    scan_groups = [
        ("B. Excluding LUW 616864 anomaly", summary[summary["anomaly_flag"] != "Yes"]),
        ("C. Strong + Moderate, excluding anomaly",
         summary[summary["analysis_tier"] == "Primary"]),
    ]

    for name, group in scan_groups:
        for variable in CANDIDATE_CORRELATES:
            rows.append({
                "check": "alternative_correlate", "group": name, "removed_event": "(none)",
                "variable": variable, "n": len(group),
                "pearson_r": float(group[variable].corr(group["six_month_deviation"])),
                "spearman_rho": spearman_corr(
                    group[variable], group["six_month_deviation"]),
            })

    table = pd.DataFrame(rows)
    path = ROOT / "analysis" / "final_correlation_diagnostics.csv"
    table.to_csv(path, index=False, float_format="%.4f")
    print(f"Wrote {path.relative_to(ROOT)}  ({len(table)} checks)")

    return table


# ---------------------------------------------------------------------------
# Step 6: figures
# ---------------------------------------------------------------------------

def style_axes(ax):
    """Plain white-background engineering styling used by every figure."""
    ax.set_facecolor("white")
    ax.grid(True, color="#d9d9d9", linewidth=0.6, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#4d4d4d")


def figure_01_all_events(summary):
    """
    Figure 01: timing gap vs six-month deviation, all 11 QC-passing events.

    The anomaly event sits near +900% while everything else sits between -25% and
    +180%. Plotting them on one linear axis would flatten the real sample into a
    line, so the axis is broken: a narrow upper panel holds the anomaly and the
    lower panel holds the rest at a readable scale.
    """
    fig, (ax_top, ax_bot) = plt.subplots(
        2, 1, figsize=(9.0, 6.4), sharex=True,
        gridspec_kw={"height_ratios": [1, 4], "hspace": 0.06},
    )
    fig.patch.set_facecolor("white")

    normal = summary[summary["anomaly_flag"] != "Yes"]
    anomaly = summary[summary["anomaly_flag"] == "Yes"]

    for ax in (ax_top, ax_bot):
        style_axes(ax)
        ax.axhline(0, color="#4d4d4d", linewidth=1.1, linestyle="--", zorder=1)

        for quality in ("Strong", "Moderate", "Weak"):
            subset = normal[normal["baseline_quality"] == quality]
            ax.scatter(
                subset["timing_gap_months"], subset["six_month_deviation_pct"],
                s=95, c=QUALITY_COLORS[quality], edgecolors="white", linewidths=1.2,
                label=f"{quality} baseline (n={len(subset)})", zorder=3,
            )

        ax.scatter(
            anomaly["timing_gap_months"], anomaly["six_month_deviation_pct"],
            s=190, facecolors="none", edgecolors=COLOR_ANOMALY,
            linewidths=2.2, marker="o",
            label="Operational anomaly (LUW 616864)", zorder=4,
        )

    # Upper panel: only the anomaly. Lower panel: the rest of the sample.
    anomaly_pct = float(anomaly["six_month_deviation_pct"].iloc[0])
    ax_top.set_ylim(anomaly_pct - 60, anomaly_pct + 60)
    ax_bot.set_ylim(-60, 220)

    ax_top.spines["bottom"].set_visible(False)
    ax_top.tick_params(bottom=False)

    # Diagonal tick marks showing the axis break.
    break_kw = dict(marker=[(-1, -0.6), (1, 0.6)], markersize=9, linestyle="none",
                    color="#4d4d4d", mec="#4d4d4d", mew=1.2, clip_on=False)
    ax_top.plot([0, 1], [0, 0], transform=ax_top.transAxes, **break_kw)
    ax_bot.plot([0, 1], [1, 1], transform=ax_bot.transAxes, **break_kw)

    ax_top.annotate(
        f"LUW 616864: {anomaly_pct:+.0f}%\n(operational-anomaly flag)",
        xy=(float(anomaly["timing_gap_months"].iloc[0]), anomaly_pct),
        xytext=(24, anomaly_pct - 20),
        fontsize=9, color=COLOR_ANOMALY,
        arrowprops=dict(arrowstyle="->", color=COLOR_ANOMALY, linewidth=1.1),
    )

    ax_bot.set_xlabel("Timing gap, parent completion to child completion (months)", fontsize=11)
    ax_bot.set_ylabel("Six-month deviation from pre-event trend (%)", fontsize=11)
    ax_bot.yaxis.set_label_coords(-0.075, 0.65)
    ax_bot.set_xlim(0, 118)

    ax_top.set_title(
        "Timing gap vs. parent-unit six-month production deviation\n"
        "All 11 QC-passing stable-unit events, Haynesville Shale (public SONRIS data)",
        fontsize=12.5, fontweight="bold", pad=14, loc="left",
    )

    handles, labels = ax_bot.get_legend_handles_labels()
    ax_bot.legend(handles, labels, loc="upper right", frameon=True,
                  framealpha=1.0, edgecolor="#bfbfbf", fontsize=9)

    ax_bot.text(
        0.0, -0.17,
        "Deviation is relative to each unit's own pre-event trend. Association only; "
        "no causal effect of child completion is implied.",
        transform=ax_bot.transAxes, fontsize=8.5, color="#595959",
    )

    fig.savefig(FIGURE_DIR / "01_timing_vs_impact_all.png", dpi=200,
                bbox_inches="tight", facecolor="white")
    plt.close(fig)


def figure_02_primary(summary):
    """Figure 02: primary-quality subset only (Strong + Moderate, anomaly removed)."""
    primary = summary[summary["analysis_tier"] == "Primary"].sort_values("timing_gap_months")

    fig, ax = plt.subplots(figsize=(9.0, 6.0))
    fig.patch.set_facecolor("white")
    style_axes(ax)

    ax.axhline(0, color="#4d4d4d", linewidth=1.1, linestyle="--", zorder=1)

    for quality in ("Strong", "Moderate"):
        subset = primary[primary["baseline_quality"] == quality]
        ax.scatter(
            subset["timing_gap_months"], subset["six_month_deviation_pct"],
            s=120, c=QUALITY_COLORS[quality], edgecolors="white", linewidths=1.3,
            label=f"{quality} baseline (n={len(subset)})", zorder=3,
        )

    ax.set_xlabel("Timing gap, parent completion to child completion (months)", fontsize=11)
    ax.set_ylabel("Six-month deviation from pre-event trend (%)", fontsize=11)
    ax.set_xlim(-4, 128)
    ax.set_ylim(-45, 185)

    # Four of the six events sit in a tight cluster below 20 months, so each point
    # carries only its short event ID. The key box below maps every ID to its
    # parent LUW, which keeps the plot area readable at report size.
    # Collision checks are done in display (pixel) coordinates, which is exact and
    # avoids guessing how wide a label is in months or percent.
    fig.canvas.draw()
    marker_px = [
        ax.transData.transform((x, y))
        for x, y in zip(primary["timing_gap_months"], primary["six_month_deviation_pct"])
    ]
    LABEL_W, LABEL_H, PAD = 30.0, 13.0, 9.0   # pixels
    candidate_offsets = [(9, 4), (-34, -14), (-34, 4), (9, -14)]
    placed_px = []

    def clear_of(box, others, pad):
        bx0, by0, bx1, by1 = box
        return all(
            bx1 + pad < ox0 or ox1 + pad < bx0 or by1 + pad < oy0 or oy1 + pad < by0
            for ox0, oy0, ox1, oy1 in others
        )

    for _, row in primary.iterrows():
        px, py = ax.transData.transform(
            (row["timing_gap_months"], row["six_month_deviation_pct"]))

        chosen = candidate_offsets[0]
        for dx, dy in candidate_offsets:
            box = (px + dx, py + dy, px + dx + LABEL_W, py + dy + LABEL_H)
            markers = [(mx - 7, my - 7, mx + 7, my + 7) for mx, my in marker_px]
            if clear_of(box, markers, 1.0) and clear_of(box, placed_px, PAD):
                chosen = (dx, dy)
                break

        dx, dy = chosen
        placed_px.append((px + dx, py + dy, px + dx + LABEL_W, py + dy + LABEL_H))

        ax.annotate(
            row["event_id"],
            xy=(row["timing_gap_months"], row["six_month_deviation_pct"]),
            xytext=(dx, dy), textcoords="offset points",
            fontsize=9.5, color="#333333", fontweight="bold",
        )

    key_lines = [
        f"{row['event_id']}   LUW {row['parent_luw']}   "
        f"{row['timing_gap_months']:>6.1f} mo   {row['six_month_deviation_pct']:>+6.1f}%"
        for _, row in primary.iterrows()
    ]
    ax.text(
        0.44, 0.44, "\n".join(key_lines),
        transform=ax.transAxes, fontsize=8.5, va="top", ha="left",
        family="DejaVu Sans Mono", color="#333333",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="white",
                  edgecolor="#bfbfbf", linewidth=0.9),
    )

    ax.set_title(
        "Primary-quality events: timing gap vs. six-month deviation",
        fontsize=13, fontweight="bold", pad=26, loc="left",
    )
    ax.text(
        0.0, 1.025,
        "Strong and Moderate baselines only; operational-anomaly event excluded",
        transform=ax.transAxes, fontsize=9.5, color="#595959",
    )
    ax.legend(loc="upper left", frameon=True, framealpha=1.0,
              edgecolor="#bfbfbf", fontsize=9)

    ax.text(
        0.0, -0.185,
        "Points are parent LUWs, not individual wells. Association only; "
        "no causal effect of child completion is implied.\n"
        "Spearman $\\rho$ = +0.89 within this subset, but the relationship is not stable "
        "across inclusion rules (n=4 to 11: Pearson r ranges $-$0.14 to +0.99).",
        transform=ax.transAxes, fontsize=8.5, color="#595959",
    )

    fig.savefig(FIGURE_DIR / "02_timing_vs_impact_primary.png", dpi=200,
                bbox_inches="tight", facecolor="white")
    plt.close(fig)


def plot_event_trace(summary, traces, parent_luw, filename, headline, subtitle,
                     legend_loc="lower left", highlight_month=None, highlight_text=""):
    """
    Shared plotting routine for the single-event figures (03, 04, 05).

    Shows actual monthly LUW gas across months -6 .. +6, the fitted pre-event
    baseline trend extended through the post window as the counterfactual, and a
    marker at the event month.
    """
    row = summary[summary["parent_luw"] == parent_luw].iloc[0]
    trace = traces[row["event_id"]].sort_values("relative_month")

    fig, ax = plt.subplots(figsize=(9.0, 5.8))
    fig.patch.set_facecolor("white")
    style_axes(ax)

    months = trace["relative_month"].to_numpy()
    actual = trace["gas_mcf"].to_numpy() / 1000.0        # MMCF for readability
    fitted = trace["fitted_trend_mcf"].to_numpy() / 1000.0

    # Shade the six-month response window that feeds the deviation calculation.
    ax.axvspan(0.5, 6.5, color="#f0f4f8", zorder=0)

    ax.plot(months, actual, marker="o", markersize=6.5, linewidth=2.0,
            color=COLOR_ACTUAL, label="Actual LUW gas", zorder=3)
    ax.plot(months, fitted, linestyle="--", linewidth=2.0,
            color=COLOR_FORECAST,
            label="Pre-event trend, extended (counterfactual)", zorder=3)

    # Distinguish the six months that were actually fit from the extrapolation.
    pre_mask = trace["phase"].to_numpy() == "Pre"
    ax.plot(months[pre_mask], fitted[pre_mask], linewidth=3.0,
            color=COLOR_FORECAST, alpha=0.35, zorder=2,
            label="Baseline fit window (months -6 to -1)")

    ax.axvline(0, color="#4d4d4d", linewidth=1.4, linestyle="-", zorder=2)

    # Label the event line vertically so it cannot collide with the data, the
    # legend or the statistics box. get_xaxis_transform() means x is in data
    # units and y is a fraction of the axes height.
    ax.text(
        0.16, 0.97, "Month 0: child completion (excluded)",
        transform=ax.get_xaxis_transform(), rotation=90,
        va="top", ha="left", fontsize=8.5, color="#4d4d4d", zorder=5,
    )

    # Optional callout for a specific month, used by the anomaly figure.
    if highlight_month is not None:
        highlight = trace[trace["relative_month"] == highlight_month].iloc[0]
        hy = highlight["gas_mcf"] / 1000.0
        ax.scatter([highlight_month], [hy], s=170, facecolors="none",
                   edgecolors=COLOR_ANOMALY, linewidths=2.2, zorder=5)
        y_low, y_high = ax.get_ylim()
        ax.annotate(
            highlight_text, xy=(highlight_month, hy),
            xytext=(-5.9, y_low + 0.16 * (y_high - y_low)),
            fontsize=9, color=COLOR_ANOMALY, va="center",
            arrowprops=dict(arrowstyle="->", color=COLOR_ANOMALY, linewidth=1.2),
            zorder=5,
        )

    ax.set_xticks(range(-6, 7))
    ax.set_xlabel("Months relative to child completion", fontsize=11)
    ax.set_ylabel("Parent LUW gas production (MMCF/month)", fontsize=11)
    ax.set_xlim(-6.6, 6.6)

    # Reserve enough room above the axes for however many subtitle lines there are.
    subtitle_lines = subtitle.count("\n") + 1
    ax.set_title(headline, fontsize=12.5, fontweight="bold",
                 pad=12 * subtitle_lines + 14, loc="left")
    ax.text(0.0, 1.015, subtitle, transform=ax.transAxes,
            fontsize=9.5, color="#595959", va="bottom")

    summary_text = (
        f"Baseline R$^2$ = {row['baseline_r2']:.3f} ({row['baseline_quality']})\n"
        f"Baseline rate = {row['baseline_decline_rate_monthly'] * 100:+.1f}%/month\n"
        f"Expected +1..+6 = {row['expected_six_month_gas_mcf'] / 1000:,.0f} MMCF\n"
        f"Actual   +1..+6 = {row['actual_six_month_gas_mcf'] / 1000:,.0f} MMCF\n"
        f"Deviation = {row['six_month_deviation_pct']:+.1f}%"
    )
    ax.text(
        0.985, 0.965, summary_text, transform=ax.transAxes,
        fontsize=9, va="top", ha="right", family="DejaVu Sans Mono",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="white",
                  edgecolor="#bfbfbf", linewidth=0.9),
    )

    ax.legend(loc=legend_loc, frameon=True, framealpha=1.0,
              edgecolor="#bfbfbf", fontsize=9)

    fig.savefig(FIGURE_DIR / filename, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def make_figures(summary, traces):
    """Generate all final figures."""
    FIGURE_DIR.mkdir(exist_ok=True)

    figure_01_all_events(summary)
    figure_02_primary(summary)

    def well_phrase(row):
        n = int(row["parent_luw_well_count"])
        return f"{n} well{'' if n == 1 else 's'} reported on the unit throughout"

    neg = summary[summary["parent_luw"] == NEGATIVE_CASE_LUW].iloc[0]
    plot_event_trace(
        summary, traces, NEGATIVE_CASE_LUW, "03_negative_case_615665.png",
        f"{neg['event_id']} - LUW {NEGATIVE_CASE_LUW}: production below the pre-event trend",
        f"Strong baseline  |  timing gap {neg['timing_gap_months']:.1f} months  |  "
        f"{well_phrase(neg)}",
        legend_loc="lower left",
    )

    pos = summary[summary["parent_luw"] == POSITIVE_CASE_LUW].iloc[0]
    plot_event_trace(
        summary, traces, POSITIVE_CASE_LUW, "04_positive_case_617225.png",
        f"{pos['event_id']} - LUW {POSITIVE_CASE_LUW}: production above the pre-event trend",
        f"Strong baseline  |  timing gap {pos['timing_gap_months']:.1f} months  |  "
        f"{well_phrase(pos)}",
        legend_loc="lower left",
    )

    ano = summary[summary["parent_luw"] == ANOMALY_LUW].iloc[0]
    plot_event_trace(
        summary, traces, ANOMALY_LUW, "05_anomaly_case_616864.png",
        f"{ano['event_id']} - LUW {ANOMALY_LUW}: why the operational-anomaly flag matters",
        "One depressed pre-event month steepens the fitted baseline and lowers the\n"
        "counterfactual, so the deviation reflects the baseline fit as much as production.",
        legend_loc="center right",
        highlight_month=-1,
        highlight_text="Month -1 reports only\n123,112 MCF, against\n~921,000 MCF at month -2",
    )

    print(f"Wrote 5 figures to {FIGURE_DIR.relative_to(ROOT)}/")


# ---------------------------------------------------------------------------
# Step 7: console report
# ---------------------------------------------------------------------------

def print_report(summary, sensitivity):
    """Print the key tables so the run can be checked without opening any file."""
    print("\n" + "=" * 78)
    print("FINAL EVENT SUMMARY (sorted by timing gap)")
    print("=" * 78)
    view = summary[[
        "event_id", "parent_luw", "timing_gap_months", "parent_luw_well_count",
        "baseline_r2", "baseline_quality", "six_month_deviation_pct",
        "qc_status", "anomaly_flag", "analysis_tier",
    ]].copy()
    view.columns = ["Event", "LUW", "Timing", "Wells", "R2", "Quality",
                    "Deviation%", "QC", "Anomaly", "Tier"]
    print(view.to_string(index=False, float_format=lambda v: f"{v:.3f}"))

    print("\n" + "=" * 78)
    print("SENSITIVITY ANALYSIS")
    print("=" * 78)
    view = sensitivity[[
        "group", "n", "pearson_r_timing_vs_deviation",
        "spearman_rho_timing_vs_deviation", "median_deviation_pct",
        "n_positive", "n_negative",
    ]].copy()
    view.columns = ["Group", "N", "Pearson r", "Spearman rho",
                    "Median dev %", "Positive", "Negative"]
    print(view.to_string(index=False, float_format=lambda v: f"{v:.3f}"))

    print("\nCorrelations are descriptive. With N between 4 and 11 they are unstable,")
    print("and p-values are deliberately not reported for this exploratory sample.")


def print_diagnostics(diagnostics):
    """Print the robustness checks that support the written conclusion."""
    print("\n" + "=" * 78)
    print("DIAGNOSTIC 1: leave-one-out stability of the timing correlation")
    print("=" * 78)
    loo = diagnostics[diagnostics["check"] == "leave_one_out"]
    for group in loo["group"].unique():
        print(f"\n{group}")
        view = loo[loo["group"] == group][["removed_event", "n", "pearson_r", "spearman_rho"]]
        view.columns = ["Removed", "N", "Pearson r", "Spearman rho"]
        print(view.to_string(index=False, float_format=lambda v: f"{v:+.3f}"))

    print("\n" + "=" * 78)
    print("DIAGNOSTIC 2: what else is the deviation associated with?")
    print("=" * 78)
    scan = diagnostics[diagnostics["check"] == "alternative_correlate"]
    for group in scan["group"].unique():
        print(f"\n{group}  (n={scan[scan['group'] == group]['n'].iloc[0]})")
        view = scan[scan["group"] == group][["variable", "pearson_r", "spearman_rho"]]
        view.columns = ["Variable", "Pearson r", "Spearman rho"]
        print(view.to_string(index=False, float_format=lambda v: f"{v:+.3f}"))


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    monthly, meta = load_inputs()

    summary, traces = build_event_summary(monthly, meta)

    # Every event in the final dataset should already have passed QC upstream.
    failures = summary[summary["qc_status"] != "PASS"]
    if len(failures) > 0:
        print(f"WARNING: {len(failures)} event(s) failed the stable-unit check: "
              f"{list(failures['event_id'])}")

    sensitivity = run_sensitivity(summary)
    diagnostics = run_diagnostics(summary)
    make_figures(summary, traces)

    print_report(summary, sensitivity)
    print_diagnostics(diagnostics)


if __name__ == "__main__":
    main()
