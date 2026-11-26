"""SpendGuard dashboard backend — FastAPI router at /api/plugins/hermes-spendguard/.

Read-only: it serves the local ledger's view of spend vs budgets. Opening
the tab never calls a model and never touches a provider.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import JSONResponse

router = APIRouter()

_PLUGIN_ROOT = Path(__file__).parent.parent


def _load_core() -> None:
    """Load the plugin's `spendguard` core package from its folder WITHOUT
    touching sys.path. Putting the plugin root on sys.path (let alone
    first) would let the plugin's top-level modules (tools.py, hooks.py,
    commands.py, schemas.py) shadow Hermes core packages of the same
    name; loading by file location leaves the global import namespace
    exactly as it was."""
    if "spendguard" in sys.modules:
        return
    pkg_dir = _PLUGIN_ROOT / "spendguard"
    spec = importlib.util.spec_from_file_location(
        "spendguard", pkg_dir / "__init__.py",
        submodule_search_locations=[str(pkg_dir)])
    module = importlib.util.module_from_spec(spec)
    sys.modules["spendguard"] = module
    spec.loader.exec_module(module)


_load_core()

from spendguard import config as cfg_mod  # noqa: E402
from spendguard import guard as guard_mod  # noqa: E402
from spendguard.ledger import Ledger, day_bounds, month_bounds  # noqa: E402
from spendguard.paths import config_path, db_path  # noqa: E402


@router.get("/status")
def status():
    cfg = cfg_mod.load_config(config_path())
    ledger = Ledger(db_path())
    try:
        st = guard_mod.evaluate(cfg, ledger)
        now = datetime.now().astimezone()
        d0, d1 = day_bounds(now)
        m0, m1 = month_bounds(now)
        return JSONResponse({
            "ok": True,
            "status": st,
            "day_by_model": ledger.by_model(d0, d1),
            "month_by_model": ledger.by_model(m0, m1),
            "recent": ledger.recent(12),
        })
    finally:
        ledger.close()
