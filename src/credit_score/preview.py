"""High-resolution preview images for 20-row, all-column tables."""

from __future__ import annotations

import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from credit_score import config  # noqa: E402


def render_table_png(
    frame: pd.DataFrame,
    title: str,
    *,
    max_rows: int = 20,
    watermark: str = config.TEAM_WATERMARK,
    dpi: int = 180,
) -> bytes:
    """Render a compact table image so screenshots can show every column."""
    subset = frame.head(max_rows)
    if subset.empty:
        subset = pd.DataFrame({"(empty)": ["no rows"]})

    columns = [str(column) for column in subset.columns]
    cells = subset.astype("string").fillna("").to_numpy()
    width = min(44, max(12, 8 + len(columns) * 0.72))
    height = max(4, 2.5 + len(subset) * 0.28)

    figure, axis = plt.subplots(figsize=(width, height))
    axis.axis("off")
    table = axis.table(
        cellText=cells,
        colLabels=columns,
        loc="center",
        cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(5)
    table.scale(1.0, 1.35)
    figure.suptitle(title, fontsize=10, y=0.98)
    figure.text(0.99, 0.01, watermark, ha="right", va="bottom", fontsize=6, alpha=0.45)

    buffer = io.BytesIO()
    figure.savefig(buffer, format="png", dpi=dpi, bbox_inches="tight", pad_inches=0.15)
    plt.close(figure)
    return buffer.getvalue()
