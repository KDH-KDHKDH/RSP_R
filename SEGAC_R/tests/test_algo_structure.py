from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
for path in [SRC_ROOT, PROJECT_ROOT]:
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))


from segac_r.algo import EVFAStats, EarlyStopController, ExtendedVFA, GeneralizedAC, GeneralizedPG, OffExtendedVFA, OffGeneralizedPG
from segac_r.algo.segac_trainer import EarlyStopController as PackageEarlyStopController
from segac_r.algo.segac_trainer import GeneralizedAC as PackageGeneralizedAC


def test_package_algo_exports_real_implementations() -> None:
    assert ExtendedVFA.__module__ == "segac_r.algo.EVFA"
    assert OffExtendedVFA.__module__ == "segac_r.algo.EVFA"
    assert GeneralizedPG.__module__ == "segac_r.algo.GPG"
    assert OffGeneralizedPG.__module__ == "segac_r.algo.GPG"
    assert EVFAStats.__module__ == "segac_r.algo.EVFA"
    assert GeneralizedAC is PackageGeneralizedAC
    assert EarlyStopController is PackageEarlyStopController


def test_root_algo_compatibility_wrappers_point_to_package_modules() -> None:
    from algo.EVFA import ExtendedVFA as LegacyExtendedVFA
    from algo.GPG import GeneralizedPG as LegacyGeneralizedPG
    from algo.segac_trainer import GeneralizedAC as LegacyGeneralizedAC

    assert LegacyExtendedVFA is ExtendedVFA
    assert LegacyGeneralizedPG is GeneralizedPG
    assert LegacyGeneralizedAC is GeneralizedAC
