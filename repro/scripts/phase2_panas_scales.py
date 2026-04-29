"""Phase 2 — mixed-design ANOVAs on the six summed PANAS scales (Tables S1–S3)."""
from __future__ import annotations
import sys, json
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import load_wide
from src.anova import mixed_2between_1within, rows_to_df

OUT = Path(__file__).resolve().parents[1] / "results" / "phase2.json"

BLOCKS = {
    "S1_After":    ("PANAS_After_Listen_Pos",  "PANAS_After_Listen_Neg",  "Felt After"),
    "S2_During":   ("PANAS_Felt_During_Pos",   "PANAS_Felt_During_Neg",   "Felt During"),
    "S3_Descript": ("PANAS_Descript_Pos",      "PANAS_Descript_Neg",      "Music Description"),
}

# Targets pulled from the supp PNG screenshots
TARGETS = {
    "S1_After": {
        "Felt After":                          {"SS": 1.520,    "F": 0.041,   "p": 0.841,   "ng2": 4.649e-4},
        "Felt After × Song":                   {"SS": 11.621,   "F": 0.314,   "p": 0.579,   "ng2": 0.004},  # NB: paper labels both "Infra" and "Song" here, will untangle when run
        "Felt After × Infra_Present":          {"SS": 703.965,  "F": 19.009,  "p": 0.001,   "ng2": 0.215},
        "Felt After × Song × Infra_Present":   {"SS": 136.369,  "F": 3.682,   "p": 0.064,   "ng2": 0.042},
        "Within Residuals":                    {"SS": 1148.049, "df": 31,     "MS": 37.034},
        "Song":                                {"SS": 45.502,   "F": 1.340,   "p": 0.256,   "ng2": 0.014},
        "Infra_Present":                       {"SS": 145.320,  "F": 4.280,   "p": 0.047,   "ng2": 0.044},
        "Song × Infra_Present":                {"SS": 25.926,   "F": 0.764,   "p": 0.389,   "ng2": 0.008},
        "Between Residuals":                   {"SS": 1052.437, "df": 31,     "MS": 33.950},
    },
    # I left S2/S3 untargeted for the moment — fill from images on first match.
}


def main() -> None:
    df = load_wide()
    out: dict = {}
    for label, (pos, neg, within_name) in BLOCKS.items():
        long = pd.melt(df, id_vars=["Participant", "Song", "Infra_Present"],
                       value_vars=[pos, neg], var_name="Valence", value_name="Score")
        long["Valence"] = long["Valence"].map({pos: "Pos", neg: "Neg"})
        long["Valence"] = pd.Categorical(long["Valence"], categories=["Pos", "Neg"])

        rows = mixed_2between_1within(long, dv="Score", within="Valence",
                                      between1="Song", between2="Infra_Present")
        tbl = rows_to_df(rows)
        # Rename "Valence" to whatever the supp table calls it for nicer output
        tbl["effect"] = tbl["effect"].str.replace("Valence", within_name)
        print(f"\n=== {label} ({within_name}) ===")
        print(tbl.to_string(index=False, float_format=lambda x: f"{x:.4f}" if isinstance(x, float) else str(x)))
        out[label] = tbl.to_dict(orient="records")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
