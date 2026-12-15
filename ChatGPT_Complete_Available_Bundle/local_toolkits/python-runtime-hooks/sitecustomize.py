# CUA_DD_INIT_ARTIFACT_TOOL_V2_RECORD_OPERATIONS - add artifact tool operations callback patch
import importlib

importlib.import_module("artifact_tool.patches.record_artifact_tool_operations")
# CUA_DD_PYTHON_TOOL_WARM_SPREADSHEET_RUNTIME - warm spreadsheet runtime in jupyter kernels
import importlib
import os
import sys
import traceback

if os.getenv("OAI_IS_JUPYTER_KERNEL", "").strip().lower() in {"1", "true", "yes", "on"}:
    try:
        importlib.import_module("artifact_tool.patches.warm_spreadsheet_runtime_on_startup")
    except Exception:
        print(
            "artifact_tool_v2.startup: failed to import "
            "artifact_tool.patches.warm_spreadsheet_runtime_on_startup",
            file=sys.stderr,
        )
        traceback.print_exc()
