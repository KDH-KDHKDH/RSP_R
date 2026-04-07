"""SEGAC_R utility package.

Submodules are imported directly throughout the project, for example:

- `from utils.runtime import load_yaml_config`
- `from utils.reporting import kv_line`

This package intentionally avoids eager re-export of heavy modules so importing
one utility does not automatically import all of them.
"""

__all__: list[str] = []
