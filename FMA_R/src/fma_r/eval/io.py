from pathlib import Path
from typing import Union

import numpy as np
import pandas as pd


def load_network_table(csv_path: Union[str, Path]) -> pd.DataFrame:
    csv_path = Path(csv_path)
    return pd.read_csv(csv_path, usecols=["From", "To", "Cost"])


def load_variance_vector(variance_path: Union[str, Path]) -> np.ndarray:
    variance_path = Path(variance_path)
    array = np.load(variance_path)
    if array.ndim == 2:
        return np.diag(array).astype(float)
    return array.reshape(-1).astype(float)


def load_network(csv_path: Union[str, Path]) -> pd.DataFrame:
    return load_network_table(csv_path)
