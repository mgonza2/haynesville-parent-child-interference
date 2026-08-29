import csv

INPUT_FILE = "refined_parent_child_pairs.csv"
OUTPUT_FILE = "tightened_parent_child_pairs.csv"

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    pairs = list(reader)

tightened = []

for pair in pairs:

    parent_operator = pair["parent_operator"].strip().upper()
    child_operator = pair["child_operator"].strip().upper()

    parent_field = pair["field_name_parent"].strip().upper()
    child_field = pair["field_name_child"].strip().upper()

    # Require same operator
    if parent_operator != child_operator:
        continue

    # Require same field when both are known
    if parent_field and child_field:
        if parent_field != child_field:
            continue

    tightened.append(pair)

if tightened:
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=tightened[0].keys()
        )
        writer.writeheader()
        writer.writerows(tightened)

print("\n--- TIGHTENING SUMMARY ---")
print(f"Pairs before operator/field filter: {len(pairs)}")
print(f"Pairs after operator/field filter: {len(tightened)}")

# Count unique parents and children
parents = {x["parent_serial"] for x in tightened}
children = {x["child_serial"] for x in tightened}

print(f"Unique parent wells: {len(parents)}")
print(f"Unique child wells: {len(children)}")

print(f"\nSaved: {OUTPUT_FILE}")