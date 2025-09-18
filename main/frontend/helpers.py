import pandas as pd
import numpy as np
import json

def top_counts(series, top_n=8):
    vc = series.value_counts().head(top_n)
    return vc.to_dict()

def numeric_summary(series):
    s = series.dropna()
    return {
        "count": int(s.shape[0]),
        "min": float(np.round(s.min(), 2)) if len(s) else None,
        "max": float(np.round(s.max(), 2)) if len(s) else None,
        "mean": float(np.round(s.mean(), 2)) if len(s) else None,
        "median": float(np.round(s.median(), 2)) if len(s) else None,
        "std": float(np.round(s.std(), 2)) if len(s) else None,
    }

def to_matrix_lines(figs_meta):
    """
    figs_meta: list of (row, col, plot_type, fig_name, data_dict)
    returns list[str] like '1,1 - <PLOT_TYPE> - <FIG> - <DATA>'
    """
    lines = []
    for r, c, plot_type, name, data in figs_meta:
        # Keep data small/clean for the chat; stringify as JSON
        compact = json.dumps(data, ensure_ascii=False)
        lines.append(f"{r},{c} - {plot_type} - {name} - {compact}")
    return lines