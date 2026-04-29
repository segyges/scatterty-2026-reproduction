"""Phase 3 — item-level 2x2 between-subjects ANOVAs on every PANAS item.

The paper's main Table 1 reports four significant infrasound effects:
  PANAS_Interest_After       F(1,31)=4.410   p=0.044   η²=0.121  ↓
  PANAS_Descript_Interesting F(1,31)=4.290   p=0.047   η²=0.118  ↓
  PANAS_Descript_Sad         F(1,31)=11.078  p=0.002   η²=0.253  ↑
  PANAS_During_Irritable     F(1,31)=4.176   p=0.049   η²=0.096  ↑

(NB: paper's main Table 1 footnote references "Supplementary Tables S10–S13"
but the supplementary file actually only contains Tables 1–9 — those references
appear to be stale. We run all items and check the four headline values plus
the prose claim that "no further effects were found" on the other items.)
"""
from __future__ import annotations
import sys, json
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import load_wide, PANAS_AFTER_ITEMS, PANAS_DESCRIPT_ITEMS, PANAS_DURING_ITEMS
from src.anova import two_by_two_between

OUT = Path(__file__).resolve().parents[1] / "results" / "phase3.json"

TARGETS = {
    "PANAS_Interest_After":       {"F": 4.410,  "p": 0.044, "ng2": 0.121, "dir": "down"},
    "PANAS_Descript_Interesting": {"F": 4.290,  "p": 0.047, "ng2": 0.118, "dir": "down"},
    "PANAS_Descript_Sad":         {"F": 11.078, "p": 0.002, "ng2": 0.253, "dir": "up"},
    "PANAS_During_Irritable":     {"F": 4.176,  "p": 0.049, "ng2": 0.096, "dir": "up"},
}


def run_item(df: pd.DataFrame, item: str) -> dict:
    rows = two_by_two_between(df, dv=item)
    # Find the Infra_Present row
    infra = next(r for r in rows if r.name == "Infra_Present")
    song = next(r for r in rows if r.name == "Song")
    inter = next(r for r in rows if r.name.startswith("Song ×"))
    res = next(r for r in rows if r.name == "Residual")

    # Direction of infrasound effect: compare On vs Off marginal means
    on_mean = df.loc[df["Infra_Present"] == "On", item].mean()
    off_mean = df.loc[df["Infra_Present"] == "Off", item].mean()
    direction = "up" if on_mean > off_mean else "down"

    return {
        "item": item,
        "infra_F": infra.F, "infra_p": infra.p, "infra_ng2": infra.ng2,
        "song_F": song.F, "song_p": song.p, "song_ng2": song.ng2,
        "inter_F": inter.F, "inter_p": inter.p, "inter_ng2": inter.ng2,
        "df_resid": res.df,
        "on_mean": on_mean, "off_mean": off_mean, "direction": direction,
    }


def main() -> None:
    df = load_wide()
    blocks = {
        "After listening (PANAS standard items)": PANAS_AFTER_ITEMS,
        "Music description (custom 9-pt)":         PANAS_DESCRIPT_ITEMS,
        "Felt during clip (custom 9-pt)":          PANAS_DURING_ITEMS,
    }
    all_results: list[dict] = []
    for block_name, items in blocks.items():
        print(f"\n=== {block_name} ===")
        rows = [run_item(df, it) for it in items]
        for r in rows:
            sig = "*" if r["infra_p"] < 0.05 else " "
            print(f"  {sig} {r['item']:<32}  F={r['infra_F']:7.3f}  p={r['infra_p']:.4f}  η²={r['infra_ng2']:.4f}  ({r['direction']})")
        all_results.extend(rows)

    # Verify headline targets
    print("\n=== Headline target check ===")
    print(f"  {'item':<32}  {'F (ours)':>8}  {'F (paper)':>9}   {'p (ours)':>8}  {'p (paper)':>9}   {'η² (ours)':>9}  {'η² (paper)':>10}  match?")
    for item, tgt in TARGETS.items():
        r = next(x for x in all_results if x["item"] == item)
        f_ok = abs(r["infra_F"] - tgt["F"]) < 0.01
        p_ok = abs(r["infra_p"] - tgt["p"]) < 0.001
        ng_ok = abs(r["infra_ng2"] - tgt["ng2"]) < 0.001
        match = "yes" if (f_ok and p_ok and ng_ok and r["direction"] == tgt["dir"]) else "NO"
        print(f"  {item:<32}  {r['infra_F']:8.3f}  {tgt['F']:9.3f}   {r['infra_p']:8.4f}  {tgt['p']:9.3f}   {r['infra_ng2']:9.4f}  {tgt['ng2']:10.3f}  {match}")

    # Sanity: count of significant items
    n_sig = sum(1 for r in all_results if r["infra_p"] < 0.05)
    print(f"\nTotal items with p<0.05 for infrasound main effect: {n_sig}")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(all_results, indent=2, default=str))


if __name__ == "__main__":
    main()
