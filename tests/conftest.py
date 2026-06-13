"""Make the plugin package importable as `ccplugin` in tests."""

import importlib.util
import sys
from pathlib import Path

_PLUGIN_DIR = Path(__file__).resolve().parent.parent


def _load(module_name, filename):
    spec = importlib.util.spec_from_file_location(
        f"ccplugin_{module_name}", _PLUGIN_DIR / filename
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sys.modules[f"ccplugin_{module_name}"] = mod
    return mod
