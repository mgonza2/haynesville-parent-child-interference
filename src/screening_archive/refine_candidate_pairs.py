import csv
import json
import math

PAIRS_FILE = "candidate_parent_child_pairs.csv"
WELLBORES_FILE = "haynesville_wellbores_desoto_2015_2024_clean.geojson"
OUTPUT_FILE = "refined_parent_child_pairs.csv"

MIN_SPACING_FT = 300
MAX_SPACING_FT = 1500
MIN_TIMING_MONTHS = 6
MAX_ANGLE_DIFF = 20


# -------------------------------------------------
# Load wellbore geometry
# -------------------------------------------------

with open(WELLBORES_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

wellbores = {}

for feature in data["features"]:
    serial = int(feature["properties"]["WELL_SERIAL_NUM"])
    coords = feature["geometry"]["coordinates"]

    if coords and len(coords) >= 2:
        wellbores[serial] = coords


# -------------------------------------------------
# Calculate lateral orientation
# -------------------------------------------------

def orientation(coords):
    """
    Returns the plan-view orientation of a simplified wellbore
    between 0 and 180 degrees.
    """

    x1, y1 = coords[0]
    x2, y2 = coords[-1]

    angle = math.degrees(math.atan2(y2 - y1, x2 - x1))

    return angle % 180


def angle_difference(angle1, angle2):
    """
    Returns smallest difference between two line orientations.
    Parallel lines pointing opposite directions still count
    as parallel.
    """

    diff = abs(angle1 - angle2)

    return min(diff, 180 - diff)


# -------------------------------------------------
# Read candidate pairs
# -------------------------------------------------

with open(PAIRS_FILE, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    pairs = list(reader)

print(f"Original candidate pairs: {len(pairs)}")


refined = []

for pair in pairs:

    parent_serial = int(pair["parent_serial"])
    child_serial = int(pair["child_serial"])

    spacing = float(pair["approx_spacing_ft"])
    timing = float(pair["timing_gap_months"])

    # -------------------------
    # Filter 1: timing
    # -------------------------

    if timing < MIN_TIMING_MONTHS:
        continue

    # -------------------------
    # Filter 2: spacing
    # -------------------------

    if spacing < MIN_SPACING_FT or spacing > MAX_SPACING_FT:
        continue

    # -------------------------
    # Filter 3: reservoir
    # -------------------------

    parent_res = pair["parent_reservoir"].strip().upper()
    child_res = pair["child_reservoir"].strip().upper()

    # If both are known, require them to match
    if parent_res and child_res:
        if parent_res != child_res:
            continue

    # -------------------------
    # Filter 4: parallelism
    # -------------------------

    if parent_serial not in wellbores or child_serial not in wellbores:
        continue

    parent_angle = orientation(wellbores[parent_serial])
    child_angle = orientation(wellbores[child_serial])

    angle_diff = angle_difference(parent_angle, child_angle)

    if angle_diff > MAX_ANGLE_DIFF:
        continue

    pair["parent_orientation_deg"] = round(parent_angle, 1)
    pair["child_orientation_deg"] = round(child_angle, 1)
    pair["orientation_difference_deg"] = round(angle_diff, 1)

    refined.append(pair)


# -------------------------------------------------
# Save
# -------------------------------------------------

if refined:

    fieldnames = list(refined[0].keys())

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(refined)


print("\n--- REFINEMENT SUMMARY ---")
print(f"Original candidate pairs: {len(pairs)}")
print(f"Pairs after engineering filters: {len(refined)}")

if refined:

    spacings = [float(x["approx_spacing_ft"]) for x in refined]
    timings = [float(x["timing_gap_months"]) for x in refined]
    angles = [float(x["orientation_difference_deg"]) for x in refined]

    print(f"Minimum spacing: {min(spacings):.1f} ft")
    print(f"Maximum spacing: {max(spacings):.1f} ft")
    print(f"Minimum timing gap: {min(timings):.1f} months")
    print(f"Maximum timing gap: {max(timings):.1f} months")
    print(f"Maximum orientation difference: {max(angles):.1f} degrees")

print(f"\nSaved: {OUTPUT_FILE}")