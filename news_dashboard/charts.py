"""
charts.py — Chart / visualization functions (10 required chart types)
Online News Popularity Dashboard
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import numpy as np
import pandas as pd

# ── Consistent color palette ─────────────────────────────────────────────────
PALETTE      = "coolwarm"
BAR_COLOR    = "#4C72B0"
ACCENT       = "#DD8452"
BG_COLOR     = "#0f1117"
TEXT_COLOR   = "#fafafa"
GRID_COLOR   = "#2a2d3e"

CHANNEL_COLORS = {
    "Tech":          "#4C72B0",
    "Entertainment": "#DD8452",
    "Business":      "#55A868",
    "World":         "#C44E52",
    "Social Media":  "#8172B2",
    "Lifestyle":     "#937860",
    "Other":         "#64B5CD",
}

def _style_fig(fig, ax_or_axes=None):
    """Apply dark theme to a figure."""
    fig.patch.set_facecolor(BG_COLOR)
    axes = ax_or_axes if ax_or_axes is not None else fig.get_axes()
    if not isinstance(axes, (list, np.ndarray)):
        axes = [axes]
    for ax in axes:
        ax.set_facecolor(BG_COLOR)
        ax.tick_params(colors=TEXT_COLOR)
        ax.xaxis.label.set_color(TEXT_COLOR)
        ax.yaxis.label.set_color(TEXT_COLOR)
        ax.title.set_color(TEXT_COLOR)
        for spine in ax.spines.values():
            spine.set_edgecolor(GRID_COLOR)
        ax.grid(color=GRID_COLOR, linestyle="--", linewidth=0.5)


# ── 1. Pie Chart ─────────────────────────────────────────────────────────────
def pie_chart(df):
    counts = df["channel"].value_counts()
    colors = [CHANNEL_COLORS.get(c, "#888") for c in counts.index]
    fig, ax = plt.subplots(figsize=(6, 5))
    wedges, texts, autotexts = ax.pie(
        counts.values,
        labels=counts.index,
        autopct="%1.1f%%",
        colors=colors,
        startangle=140,
        textprops={"color": TEXT_COLOR, "fontsize": 9},
    )
    for at in autotexts:
        at.set_color(TEXT_COLOR)
    ax.set_title("Article Distribution by Channel", color=TEXT_COLOR, fontsize=13, pad=12)
    _style_fig(fig, ax)
    ax.set_facecolor(BG_COLOR)
    plt.tight_layout()
    return fig


# ── 2. Histogram ─────────────────────────────────────────────────────────────
def histogram(df, column="shares", bins=50):
    plot_data = df[column].clip(upper=df[column].quantile(0.98))
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(plot_data, bins=bins, color=BAR_COLOR, edgecolor=BG_COLOR, alpha=0.85)
    ax.set_title(f"Distribution of {column.replace('_',' ').title()}", color=TEXT_COLOR, fontsize=13)
    ax.set_xlabel(column.replace("_", " ").title(), color=TEXT_COLOR)
    ax.set_ylabel("Frequency", color=TEXT_COLOR)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    _style_fig(fig, ax)
    plt.tight_layout()
    return fig


# ── 3. Line Chart ────────────────────────────────────────────────────────────
def line_chart(df):
    """Average shares by timedelta (article age in days)."""
    if "timedelta" not in df.columns:
        return None
    td = df.groupby(df["timedelta"].astype(int) // 30)["shares"].mean().reset_index()
    td.columns = ["Month_Bin", "avg_shares"]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(td["Month_Bin"], td["avg_shares"], color=ACCENT, linewidth=2, marker="o", markersize=4)
    ax.fill_between(td["Month_Bin"], td["avg_shares"], alpha=0.15, color=ACCENT)
    ax.set_title("Avg Shares vs Article Age (30-day bins)", color=TEXT_COLOR, fontsize=13)
    ax.set_xlabel("Article Age (months)", color=TEXT_COLOR)
    ax.set_ylabel("Avg Shares", color=TEXT_COLOR)
    _style_fig(fig, ax)
    plt.tight_layout()
    return fig


# ── 4. Bar Chart ─────────────────────────────────────────────────────────────
def bar_chart(df):
    """Avg shares by day of week."""
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    avg = df.groupby("weekday")["shares"].mean().reindex(order).dropna()
    colors = [BAR_COLOR if d not in ("Saturday", "Sunday") else ACCENT for d in avg.index]
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.bar(avg.index, avg.values, color=colors, edgecolor=BG_COLOR)
    ax.set_title("Average Shares by Day of Week", color=TEXT_COLOR, fontsize=13)
    ax.set_xlabel("Day of Week", color=TEXT_COLOR)
    ax.set_ylabel("Avg Shares", color=TEXT_COLOR)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    # value labels
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 20, f"{int(h):,}",
                ha="center", va="bottom", fontsize=8, color=TEXT_COLOR)
    _style_fig(fig, ax)
    plt.tight_layout()
    return fig


# ── 5. Scatter Plot ──────────────────────────────────────────────────────────
def scatter_plot(df):
    """Shares vs n_tokens_content."""
    sample = df[["n_tokens_content", "shares", "channel"]].dropna().sample(
        min(2000, len(df)), random_state=42
    )
    fig, ax = plt.subplots(figsize=(7, 5))
    for ch, grp in sample.groupby("channel"):
        ax.scatter(
            grp["n_tokens_content"],
            grp["shares"].clip(upper=grp["shares"].quantile(0.97)),
            s=12, alpha=0.5,
            color=CHANNEL_COLORS.get(ch, "#888"),
            label=ch,
        )
    ax.set_title("Content Length vs Shares (by Channel)", color=TEXT_COLOR, fontsize=13)
    ax.set_xlabel("Number of Tokens in Content", color=TEXT_COLOR)
    ax.set_ylabel("Shares (clipped at 97th pct)", color=TEXT_COLOR)
    ax.legend(fontsize=8, facecolor=BG_COLOR, labelcolor=TEXT_COLOR, framealpha=0.6)
    _style_fig(fig, ax)
    plt.tight_layout()
    return fig


# ── 6. Box Plot ──────────────────────────────────────────────────────────────
def box_plot(df):
    """Shares distribution per channel."""
    order = df.groupby("channel")["shares"].median().sort_values(ascending=False).index.tolist()
    clipped = df.copy()
    clipped["shares"] = clipped["shares"].clip(upper=clipped["shares"].quantile(0.95))
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.boxplot(
        data=clipped, x="channel", y="shares",
        order=order, palette=list(CHANNEL_COLORS.values()),
        ax=ax, linewidth=0.8, fliersize=2,
    )
    ax.set_title("Shares Distribution per Channel (95th pct cap)", color=TEXT_COLOR, fontsize=13)
    ax.set_xlabel("Channel", color=TEXT_COLOR)
    ax.set_ylabel("Shares", color=TEXT_COLOR)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    _style_fig(fig, ax)
    plt.tight_layout()
    return fig


# ── 7. Heatmap ───────────────────────────────────────────────────────────────
def heatmap(df):
    """Correlation heatmap of key numerical features."""
    cols = [
        "n_tokens_title", "n_tokens_content", "num_hrefs", "num_imgs",
        "num_videos", "num_keywords", "global_subjectivity",
        "global_sentiment_polarity", "avg_positive_polarity",
        "avg_negative_polarity", "shares",
    ]
    cols = [c for c in cols if c in df.columns]
    corr = df[cols].corr()
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(
        corr, annot=True, fmt=".2f", cmap="coolwarm",
        ax=ax, linewidths=0.4, linecolor=BG_COLOR,
        annot_kws={"size": 8, "color": "white"},
        cbar_kws={"shrink": 0.8},
    )
    ax.set_title("Feature Correlation Heatmap", color=TEXT_COLOR, fontsize=13, pad=12)
    ax.tick_params(axis="x", rotation=45, colors=TEXT_COLOR)
    ax.tick_params(axis="y", rotation=0, colors=TEXT_COLOR)
    _style_fig(fig, ax)
    plt.tight_layout()
    return fig


# ── 8. Area Chart ────────────────────────────────────────────────────────────
def area_chart(df):
    """Cumulative article count over timedelta."""
    if "timedelta" not in df.columns:
        return None
    td = df.groupby(df["timedelta"].astype(int)).size().reset_index(name="count")
    td = td.sort_values("timedelta")
    td["cumulative"] = td["count"].cumsum()
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.fill_between(td["timedelta"], td["cumulative"], alpha=0.4, color=BAR_COLOR)
    ax.plot(td["timedelta"], td["cumulative"], color=BAR_COLOR, linewidth=1.5)
    ax.set_title("Cumulative Articles Published Over Time", color=TEXT_COLOR, fontsize=13)
    ax.set_xlabel("Article Age (days)", color=TEXT_COLOR)
    ax.set_ylabel("Cumulative Count", color=TEXT_COLOR)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    _style_fig(fig, ax)
    plt.tight_layout()
    return fig


# ── 9. Count Plot ────────────────────────────────────────────────────────────
def count_plot(df):
    """Frequency of articles per channel."""
    order = df["channel"].value_counts().index.tolist()
    colors = [CHANNEL_COLORS.get(c, "#888") for c in order]
    fig, ax = plt.subplots(figsize=(8, 4))
    counts = df["channel"].value_counts().reindex(order)
    bars = ax.bar(counts.index, counts.values, color=colors, edgecolor=BG_COLOR)
    ax.set_title("Article Count per Channel", color=TEXT_COLOR, fontsize=13)
    ax.set_xlabel("Channel", color=TEXT_COLOR)
    ax.set_ylabel("Count", color=TEXT_COLOR)
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 30, f"{int(h):,}",
                ha="center", va="bottom", fontsize=9, color=TEXT_COLOR)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    _style_fig(fig, ax)
    plt.tight_layout()
    return fig


# ── 10. Violin Plot ──────────────────────────────────────────────────────────
def violin_plot(df):
    """Shares distribution (violin) for popular vs non-popular articles."""
    clipped = df.copy()
    clipped["shares"] = clipped["shares"].clip(upper=clipped["shares"].quantile(0.95))
    clipped["Popularity"] = clipped["is_popular"].map({1: "Popular (≥1400)", 0: "Not Popular"})
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.violinplot(
        data=clipped, x="channel", y="shares", hue="Popularity",
        split=False, palette=[BAR_COLOR, ACCENT],
        ax=ax, linewidth=0.8, inner="quartile",
    )
    ax.set_title("Shares Violin Plot by Channel & Popularity", color=TEXT_COLOR, fontsize=13)
    ax.set_xlabel("Channel", color=TEXT_COLOR)
    ax.set_ylabel("Shares (95th pct cap)", color=TEXT_COLOR)
    ax.tick_params(axis="x", rotation=30)
    ax.legend(facecolor=BG_COLOR, labelcolor=TEXT_COLOR, fontsize=8)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    _style_fig(fig, ax)
    plt.tight_layout()
    return fig
