"""Data loading and tidy reshaping for the Scatterty et al. reproduction."""
from __future__ import annotations
from pathlib import Path
import pandas as pd

CSV_PATH = Path(__file__).resolve().parents[2] / "data sheet 1.csv"


def load_wide() -> pd.DataFrame:
    """Load the published CSV in its original wide format."""
    df = pd.read_csv(CSV_PATH)
    # Strip BOM if present
    df.columns = [c.lstrip("﻿") for c in df.columns]
    # Categorical condition variables — order matters for downstream encoding.
    df["Song"] = pd.Categorical(df["Song"], categories=["Calming", "Unsettling"])
    df["Infra_Present"] = pd.Categorical(df["Infra_Present"], categories=["Off", "On"])
    df["Thought_Infra_On"] = pd.Categorical(df["Thought_Infra_On"], categories=["No", "Yes"])
    return df


def load_cortisol_long(df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Long-format cortisol frame with one row per (subject, time)."""
    if df is None:
        df = load_wide()
    keep = ["Participant", "Song", "Infra_Present", "Thought_Infra_On"]
    long = pd.melt(
        df,
        id_vars=keep,
        value_vars=["Cortisol_Before", "Cortisol_After"],
        var_name="Time",
        value_name="Cortisol",
    )
    long["Time"] = long["Time"].map({"Cortisol_Before": "Before", "Cortisol_After": "After"})
    long["Time"] = pd.Categorical(long["Time"], categories=["Before", "After"])
    return long


# PANAS item groupings — used by the item-level ANOVA loop in Phase 3
PANAS_AFTER_ITEMS = [
    "PANAS_Interest_After", "PANAS_Distress_After", "PANAS_Excited_After",
    "PANAS_Upset_After", "PANAS_Strong_After", "PANAS_Guilty_After",
    "PANAS_Scared_After", "PANAS_Hostile_After", "PANAS_Enthus_After",
    "PANAS_Proud_After", "PANAS_Irritable_After", "PANAS_Alert_After",
    "PANAS_Ashamed_After", "PANAS_Inspired_After", "PANAS_Nervous_After",
    "PANAS_Determined_After", "PANAS_Attentive_After", "PANAS_Jittery_After",
    "PANAS_Active_After", "PANAS_Afraid_After",
]

PANAS_DESCRIPT_ITEMS = [
    "PANAS_Descript_Happy", "PANAS_Descript_Relax", "PANAS_Descript_Scary",
    "PANAS_Descript_Calming", "PANAS_Descript_Intense", "PANAS_Descript_Serious",
    "PANAS_Descript_Amusing", "PANAS_Descript_Anxiety_Prov",
    "PANAS_Descript_Interesting", "PANAS_Descript_Suspenseful",
    "PANAS_Descript_Funny", "PANAS_Descript_Boring", "PANAS_Descript_Silly",
    "PANAS_Descript_Sad",
]

PANAS_DURING_ITEMS = [
    "PANAS_During_Happy", "PANAS_During_Calm", "PANAS_During_Relaxed",
    "PANAS_During_Bored", "PANAS_During_Excited", "PANAS_During_Scared",
    "PANAS_During_Sad", "PANAS_During_Good", "PANAS_During_Bad",
    "PANAS_During_Comfortable", "PANAS_During_Irritable", "PANAS_During_Upset",
]

PANAS_SCALES = [
    "PANAS_After_Listen_Pos", "PANAS_After_Listen_Neg",
    "PANAS_Felt_During_Pos", "PANAS_Felt_During_Neg",
    "PANAS_Descript_Pos", "PANAS_Descript_Neg",
]
