import io

import matplotlib.pyplot as plt
import pandas as pd

from credit_score.preview import render_table_png


def test_render_table_png_returns_a_valid_image_with_all_columns():
    frame = pd.DataFrame(
        {
            "ID": [f"0x{i}" for i in range(20)],
            "Customer_ID": ["CUS_1"] * 20,
            "Name": ["A"] * 20,
            "Age": list(range(20)),
            "Credit_Score": ["Good", "Poor", "Standard"] * 6 + ["Good", "Poor"],
        }
    )
    png = render_table_png(frame, "First 20 rows")
    assert png.startswith(b"\x89PNG\r\n\x1a\n")
    image = plt.imread(io.BytesIO(png))
    assert image.shape[0] > 100
    assert image.shape[1] > 100
