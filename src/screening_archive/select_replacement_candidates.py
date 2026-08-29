import csv
import requests
from collections import Counter, defaultdict
from datetime import datetime

INPUT_FILE = "tightened_parent_child_pairs.csv"
OUTPUT_FILE = "replacement_candidate_shortlist.csv"

# Events already used in the first shortlist.
# We do not want to accidentally select the same parent-child events again.
EXCLUDE_PARENT_SERIALS = {
    "250079", "250080", "252191", "252190",
    "249296", "250730", "251242", "252859",
    "250020", "250156", "248987", "248862",
    "248986", "250631", "251331", "249668"
}

# Keep this small enough that production screening stays manageable.
TARGET_PER_BUCKET = 4

TIMING_BUCKETS = [
    ("6-12 months", 6, 12),
    ("12-24 months", 12, 24),
    ("24-36 months", 24, 36),
    ("36+ months", 36, 999),
]

LAYER4_URL = (
    "https://sonris-gis.dnr.la.gov/arcgis/rest/services/"
    "DNRSvc/OC/MapServer/4/query"
)


def timing_bucket(months):
    months = float(months)

    for name, low, high in TIMING_BUCKETS:
        if low <= months < high:
            return name

    return None


def get_luw_info(serial_numbers):
    """
    Query SONRIS Layer 4 for LUW information for all candidate wells.
    Returns:
        {well_serial: {"luw": ..., "luw_name": ..., "luw_type": ...}}
    """

    results = {}

    serial_numbers = sorted(set(serial_numbers))

    # ArcGIS queries are safer in batches.
    batch_size = 100

    for i in range(0, len(serial_numbers), batch_size):
        batch = serial_numbers[i:i + batch_size]

        where = "WELL_SERIAL_NUM IN ({})".format(
            ",".join(batch)
        )

        params = {
            "where": where,
            "outFields": (
                "WELL_SERIAL_NUM,LUW_CODE,LUW_NAME,LUW_TYPE_CODE"
            ),
            "returnGeometry": "false",
            "f": "json",
        }

        r = requests.get(LAYER4_URL, params=params, timeout=60)
        r.raise_for_status()

        data = r.json()

        if "error" in data:
            raise RuntimeError(data["error"])

        for feature in data.get("features", []):
            a = feature["attributes"]

            serial = str(a.get("WELL_SERIAL_NUM", "")).strip()

            results[serial] = {
                "luw": str(a.get("LUW_CODE", "") or "").strip(),
                "luw_name": str(a.get("LUW_NAME", "") or "").strip(),
                "luw_type": str(a.get("LUW_TYPE_CODE", "") or "").strip(),
            }

    return results


# ---------------------------------------------------------
# 1. Load the 280 engineering-screened pairs
# ---------------------------------------------------------

with open(INPUT_FILE, "r", encoding="utf-8-sig") as f:
    pairs = list(csv.DictReader(f))

print(f"Loaded {len(pairs)} tightened candidate pairs.")


# ---------------------------------------------------------
# 2. Remove parents already used in original shortlist
# ---------------------------------------------------------

pairs = [
    p for p in pairs
    if str(p["parent_serial"]).strip() not in EXCLUDE_PARENT_SERIALS
]

print(f"After removing previously studied parents: {len(pairs)}")


# ---------------------------------------------------------
# 3. Get LUW codes for every remaining parent and child
# ---------------------------------------------------------

serials = set()

for p in pairs:
    serials.add(str(p["parent_serial"]).strip())
    serials.add(str(p["child_serial"]).strip())

print(f"Querying LUW information for {len(serials)} wells...")

luw_info = get_luw_info(serials)


# ---------------------------------------------------------
# 4. Attach LUW data and remove same-LUW pairs
# ---------------------------------------------------------

eligible = []

for p in pairs:
    parent_serial = str(p["parent_serial"]).strip()
    child_serial = str(p["child_serial"]).strip()

    parent_info = luw_info.get(parent_serial, {})
    child_info = luw_info.get(child_serial, {})

    parent_luw = parent_info.get("luw", "")
    child_luw = child_info.get("luw", "")

    if not parent_luw or not child_luw:
        continue

    # Same-LUW parent-child events are unusable for this study.
    if parent_luw == child_luw:
        continue

    p = dict(p)

    p["parent_luw"] = parent_luw
    p["child_luw"] = child_luw
    p["parent_luw_name"] = parent_info.get("luw_name", "")
    p["child_luw_name"] = child_info.get("luw_name", "")

    bucket = timing_bucket(p["timing_gap_months"])

    if bucket is None:
        continue

    p["timing_bucket"] = bucket

    eligible.append(p)

print(f"Different-LUW replacement candidates: {len(eligible)}")


# ---------------------------------------------------------
# 5. Rank geometry
#
# Prefer:
# - spacing close to ~900 ft
# - smaller orientation difference
#
# This does NOT mean 900 ft is 'optimal.'
# It just keeps our replacement sample geometrically comparable
# to the first shortlist.
# ---------------------------------------------------------

for p in eligible:
    spacing = float(p["approx_spacing_ft"])

    orientation = 0.0
    if "orientation_difference_deg" in p:
        try:
            orientation = float(p["orientation_difference_deg"])
        except:
            orientation = 0.0

    spacing_penalty = abs(spacing - 900.0) / 900.0
    orientation_penalty = orientation / 20.0

    p["_score"] = spacing_penalty + 0.35 * orientation_penalty


# ---------------------------------------------------------
# 6. Select replacements across timing buckets
#
# Rules:
# - avoid reusing the same parent
# - avoid reusing the same child
# - avoid repeatedly selecting the same parent LUW
# - preserve timing diversity
# ---------------------------------------------------------

selected = []

used_parents = set()
used_children = set()
used_parent_luws = set()

for bucket_name, _, _ in TIMING_BUCKETS:

    bucket_pairs = [
        p for p in eligible
        if p["timing_bucket"] == bucket_name
    ]

    bucket_pairs.sort(key=lambda x: x["_score"])

    count = 0

    for p in bucket_pairs:

        parent = str(p["parent_serial"]).strip()
        child = str(p["child_serial"]).strip()
        parent_luw = p["parent_luw"]

        if parent in used_parents:
            continue

        if child in used_children:
            continue

        if parent_luw in used_parent_luws:
            continue

        selected.append(p)

        used_parents.add(parent)
        used_children.add(child)
        used_parent_luws.add(parent_luw)

        count += 1

        if count >= TARGET_PER_BUCKET:
            break


# ---------------------------------------------------------
# 7. Save shortlist
# ---------------------------------------------------------

for p in selected:
    p.pop("_score", None)

if selected:

    fieldnames = list(selected[0].keys())

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(selected)


# ---------------------------------------------------------
# 8. Print summary
# ---------------------------------------------------------

print("\n--- REPLACEMENT SHORTLIST ---")
print(f"Replacement events selected: {len(selected)}")

bucket_counts = Counter(
    p["timing_bucket"]
    for p in selected
)

print("\nTiming buckets:")
for bucket, count in bucket_counts.items():
    print(f"{bucket}: {count}")

operator_counts = Counter(
    p["parent_operator"]
    for p in selected
)

print("\nParent operators:")
for operator, count in operator_counts.most_common():
    print(f"{operator}: {count}")

print("\nSelected events:")

for p in selected:
    print(
        f"{p['timing_bucket']:12} | "
        f"{p['parent_serial']} -> {p['child_serial']} | "
        f"LUW {p['parent_luw']} -> {p['child_luw']} | "
        f"{float(p['timing_gap_months']):.1f} months | "
        f"{float(p['approx_spacing_ft']):.0f} ft"
    )

print(f"\nSaved: {OUTPUT_FILE}")