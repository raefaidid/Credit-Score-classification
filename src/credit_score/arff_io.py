"""ARFF import/export with a validation round-trip."""

from __future__ import annotations

from pathlib import Path

import arff
import pandas as pd
from pandas.api.types import is_numeric_dtype


def _attribute_spec(series: pd.Series) -> str | list[str]:
    if is_numeric_dtype(series):
        return "NUMERIC"
    values = sorted({str(value) for value in series.dropna().unique()})
    return values or ["(missing)"]


def frame_to_arff(frame: pd.DataFrame, relation: str) -> str:
    attributes = [(str(column), _attribute_spec(frame[column])) for column in frame.columns]
    records: list[list[object]] = []
    for values in frame.itertuples(index=False, name=None):
        record: list[object] = []
        for column, value in zip(frame.columns, values, strict=True):
            if pd.isna(value):
                record.append(None)
            elif is_numeric_dtype(frame[column]):
                record.append(float(value))
            else:
                record.append(str(value))
        records.append(record)
    return arff.dumps({"relation": relation, "attributes": attributes, "data": records})


def write_arff(frame: pd.DataFrame, path: Path | str, relation: str) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(frame_to_arff(frame, relation), encoding="utf-8")
    validate_arff(destination)
    return destination


def read_arff(path: Path | str) -> pd.DataFrame:
    with Path(path).open(encoding="utf-8") as handle:
        payload = arff.load(handle)
    columns = [name for name, _ in payload["attributes"]]
    frame = pd.DataFrame(payload["data"], columns=columns)
    for name, spec in payload["attributes"]:
        if str(spec).upper() == "NUMERIC":
            frame[name] = pd.to_numeric(frame[name], errors="coerce")
        else:
            frame[name] = frame[name].astype("string")
    return frame


def validate_arff(path: Path | str) -> bool:
    frame = read_arff(path)
    if frame.empty:
        raise ValueError(f"ARFF file has no rows: {path}")
    return True
