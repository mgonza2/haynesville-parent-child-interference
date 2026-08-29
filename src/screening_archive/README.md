# Screening Archive

These scripts are retained for methodological transparency and document later stages of the candidate-screening workflow used in this project.

They are not required to reproduce the final 11-event analysis and are not expected to run from a fresh clone because the original stage-1 candidate-generation script and intermediate screening inputs were not retained.

The fully reproducible portion of this repository begins with:

- `data/raw_monthly_events.csv`
- `data/event_metadata.csv`
- `src/final_event_analysis.py`

Run the final analysis from the repository root with:

```text
python src/final_event_analysis.py
```

Archived scripts:

- `refine_candidate_pairs.py`
- `tighten_candidate_pairs.py`
- `select_balanced_shortlist.py`
- `select_replacement_candidates.py`

See `docs/methodology.md` for the complete screening methodology and reproducibility limitations.
