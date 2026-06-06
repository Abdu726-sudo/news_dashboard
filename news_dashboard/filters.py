"""
filters.py — Data loading, cleaning, and filtering functions
Online News Popularity Dashboard
"""

import os
import pandas as pd
import numpy as np

# ── Dataset Path (works both locally and on Streamlit Cloud) ──────────────────
DATASET_PATH = os.path.join(os.path.dirname(__file__), "data", "OnlineNewsPopularity_cleaned.csv")

CHANNEL_COLS = {
    "Lifestyle":     "data_channel_is_lifestyle",
    "Entertainment": "data_channel_is_entertainment",
    "Business":      "data_channel_is_bus",
    "Social Media":  "data_channel_is_socmed",
    "Tech":          "data_channel_is_tech",
    "World":         "data_channel_is_world",
}

WEEKDAY_COLS = {
    "Monday":    "weekday_is_monday",
    "Tuesday":   "weekday_is_tuesday",
    "Wednesday": "weekday_is_wednesday",
    "Thursday":  "weekday_is_thursday",
    "Friday":    "weekday_is_friday",
    "Saturday":  "weekday_is_saturday",
    "Sunday":    "weekday_is_sunday",
}


def load_data():
    """Load and clean the dataset."""
    df = pd.read_csv(DATASET_PATH)
    df.columns = df.columns.str.strip()

    if "url" in df.columns:
        df = df.drop(columns=["url"])

    df = df.dropna(subset=["shares"])

    # Derive channel label
    df["channel"] = "Other"
    for label, col in CHANNEL_COLS.items():
        if col in df.columns:
            df.loc[df[col] == 1, "channel"] = label

    # Derive weekday label
    df["weekday"] = "Unknown"
    for label, col in WEEKDAY_COLS.items():
        if col in df.columns:
            df.loc[df[col] == 1, "weekday"] = label

    # Shares bucket
    df["shares_bucket"] = pd.cut(
        df["shares"],
        bins=[0, 1000, 3000, 10000, np.inf],
        labels=["<1K", "1K-3K", "3K-10K", ">10K"],
    )

    # Popularity flag
    df["is_popular"] = (df["shares"] >= 1400).astype(int)

    return df


def apply_filters(df, channels, weekdays, shares_range, keywords_range, search_text):
    """Apply all sidebar filters to the dataframe."""
    filtered = df.copy()

    if channels:
        filtered = filtered[filtered["channel"].isin(channels)]

    if weekdays:
        filtered = filtered[filtered["weekday"].isin(weekdays)]

    filtered = filtered[
        (filtered["shares"] >= shares_range[0]) &
        (filtered["shares"] <= shares_range[1])
    ]

    if "num_keywords" in filtered.columns:
        filtered = filtered[
            (filtered["num_keywords"] >= keywords_range[0]) &
            (filtered["num_keywords"] <= keywords_range[1])
        ]

    if search_text.strip():
        q = search_text.strip().lower()
        mask = (
            filtered["channel"].str.lower().str.contains(q, na=False) |
            filtered["weekday"].str.lower().str.contains(q, na=False) |
            filtered["shares_bucket"].astype(str).str.lower().str.contains(q, na=False)
        )
        filtered = filtered[mask]

    return filtered
