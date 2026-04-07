from pathlib import Path
from typing import Union

import numpy as np
import pandas as pd


def load_network_table(csv_path: Union[str, Path]) -> pd.DataFrame:
    csv_path = Path(csv_path)
    frame = pd.read_csv(csv_path)
    required = {"From", "To", "Cost"}
    if not required.issubset(frame.columns):
        canonical_required = {"from", "to", "cost_mean"}
        if canonical_required.issubset(frame.columns):
            frame = frame.rename(columns={"from": "From", "to": "To", "cost_mean": "Cost"})
        else:
            missing = sorted(required.difference(frame.columns))
            raise ValueError(f"missing required network columns {missing}: {csv_path}")
    return frame.loc[:, ["From", "To", "Cost"]]


def load_variance_vector(variance_path: Union[str, Path]) -> np.ndarray:
    variance_path = Path(variance_path)
    array = np.load(variance_path)
    if array.ndim == 2:
        return np.diag(array).astype(float)
    return array.reshape(-1).astype(float)


def load_network(csv_path: Union[str, Path]) -> pd.DataFrame:
    return load_network_table(csv_path)
