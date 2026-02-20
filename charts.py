"""
Care Flow Simulator - Matplotlib chart generation.
"""

from typing import Dict, Any
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def funnel_chart(counts_dict: Dict[str, int]) -> matplotlib.figure.Figure:
    """
    Create a horizontal funnel bar chart of stage counts.

    Args:
        counts_dict: Dict with keys: visitors, consults, approvals, starts, completes

    Returns:
        Matplotlib Figure
    """
    labels = [
        "Website Visitors",
        "Consultations",
        "Insurance Approved",
        "Treatment Started",
        "Treatment Completed",
    ]
    keys = ["visitors", "consults", "approvals", "starts", "completes"]
    counts = [max(0, int(counts_dict.get(k, 0))) for k in keys]

    fig, ax = plt.subplots(figsize=(8, 4))
    colors = plt.rcParams["axes.prop_cycle"].by_key()["color"][:5]
    bars = ax.barh(labels, counts, color=colors)
    ax.set_xlabel("Count")
    ax.set_title("Patient Journey Funnel")
    ax.invert_yaxis()
    for bar, val in zip(bars, counts):
        ax.text(bar.get_width() + max(counts) * 0.01, bar.get_y() + bar.get_height() / 2,
                str(val), va="center", fontsize=9)
    fig.tight_layout()
    return fig


def dropoff_chart(dropoff_dict: Dict[str, float]) -> matplotlib.figure.Figure:
    """
    Create a bar chart of drop-off rates by stage.

    Args:
        dropoff_dict: Dict mapping stage transition labels to drop-off percentage

    Returns:
        Matplotlib Figure
    """
    labels = list(dropoff_dict.keys())
    values = [max(0, min(100, float(dropoff_dict.get(k, 0)))) for k in labels]

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(labels, values)
    ax.set_ylabel("Drop-off Rate (%)")
    ax.set_title("Drop-off by Stage")
    ax.tick_params(axis="x", rotation=20)
    for i, v in enumerate(values):
        ax.text(i, v + 1, f"{v:.1f}%", ha="center", va="bottom", fontsize=9)
    fig.tight_layout()
    return fig
