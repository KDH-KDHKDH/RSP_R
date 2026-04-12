"""Algorithm package for SEGAC_R."""

from segac_r.algo.EVFA import EVFAStats, ExtendedVFA, OffExtendedVFA
from segac_r.algo.GPG import GeneralizedPG, OffGeneralizedPG
from segac_r.algo.segac_trainer import EarlyStopController, GeneralizedAC

__all__ = [
    "EVFAStats",
    "ExtendedVFA",
    "OffExtendedVFA",
    "GeneralizedPG",
    "OffGeneralizedPG",
    "EarlyStopController",
    "GeneralizedAC",
]
