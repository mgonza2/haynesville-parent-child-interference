import csv
from collections import Counter

INPUT_FILE = "tightened_parent_child_pairs.csv"
OUTPUT_FILE = "balanced_shortlist_parent_child_pairs.csv"

TARGET_PER_OPERATOR_PER_BUCKET = 3

COMSTOCK = "COMSTOCK OIL & GAS--LA, LLC"
EXPAND = "EXPAND OPERATING LLC"


def get_bucket(months):
    months = float(months)

    if months < 12:
        return "6-12 months"
    elif months < 24:
        return "12-24 months"
    elif months < 36:
        return "24-36 months"
    else:
        return "36+ months"


# -----------------------------
# Load candidates
# -----------------------------

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    pairs = list(csv.DictReader(f))

for pair in pairs:
    pair["timing_bucket"] = get_bucket(
        pair["timing_gap_months"]
    )


# -----------------------------
# Score geometry quality
# -----------------------------

def pair_score(pair):

    spacing = float(pair["approx_spacing_ft"])
    angle = float(pair["orientation_difference_deg"])

    # Prefer spacing near 900 ft
    spacing_penalty = abs(spacing - 900)

    # Prefer nearly parallel laterals
    angle_penalty = angle * 20

    return spacing_penalty + angle_penalty


# -----------------------------
# Build balanced shortlist
# -----------------------------

buckets = [
    "6-12 months",
    "12-24 months",
    "24-36 months",
    "36+ months"
]

operators = [
    COMSTOCK,
    EXPAND
]

selected = []

# Avoid reusing the same well where possible
used_wells = set()

for bucket in buckets:

    for operator in operators:

        candidates = [
            pair for pair in pairs
            if pair["timing_bucket"] == bucket
            and pair["parent_operator"] == operator
            and pair["child_operator"] == operator
        ]

        candidates = sorted(
            candidates,
            key=pair_score
        )

        group_selected = []

        # First pass: completely unique wells
        for pair in candidates:

            parent = pair["parent_serial"]
            child = pair["child_serial"]

            if parent in used_wells:
                continue

            if child in used_wells:
                continue

            group_selected.append(pair)

            used_wells.add(parent)
            used_wells.add(child)

            if len(group_selected) == TARGET_PER_OPERATOR_PER_BUCKET:
                break

        # Backup pass if necessary
        if len(group_selected) < TARGET_PER_OPERATOR_PER_BUCKET:

            for pair in candidates:

                if pair in group_selected:
                    continue

                parent = pair["parent_serial"]
                child = pair["child_serial"]

                # Still avoid using same exact parent/child wells
                if parent in used_wells or child in used_wells:
                    continue

                group_selected.append(pair)

                used_wells.add(parent)
                used_wells.add(child)

                if len(group_selected) == TARGET_PER_OPERATOR_PER_BUCKET:
                    break

        selected.extend(group_selected)


# -----------------------------
# Save
# -----------------------------

if selected:

    fieldnames = list(selected[0].keys())

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(selected)


# -----------------------------
# Summary
# -----------------------------

print("\n--- BALANCED SHORTLIST SUMMARY ---")

print(f"Pairs selected: {len(selected)}")

bucket_counts = Counter(
    pair["timing_bucket"]
    for pair in selected
)

operator_counts = Counter(
    pair["parent_operator"]
    for pair in selected
)

print("\nTiming buckets:")
for bucket in buckets:
    print(
        f"{bucket}: "
        f"{bucket_counts.get(bucket, 0)}"
    )

print("\nOperators:")
for operator in operators:
    print(
        f"{operator}: "
        f"{operator_counts.get(operator, 0)}"
    )

print("\nSelected pairs:")

for pair in selected:

    print(
        f'{pair["timing_bucket"]:12} | '
        f'{pair["parent_operator"]:30} | '
        f'{pair["parent_serial"]} -> '
        f'{pair["child_serial"]} | '
        f'{pair["timing_gap_months"]} months | '
        f'{pair["approx_spacing_ft"]} ft'
    )

print(f"\nSaved: {OUTPUT_FILE}")