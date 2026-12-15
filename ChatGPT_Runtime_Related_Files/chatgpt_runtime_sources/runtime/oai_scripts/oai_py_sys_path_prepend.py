"""
Update `sys.path` to prioritize looking for python libs in other paths
http://go/docs-link/cua-chrome-dynamic-pyvenv-libs
"""

import sys

# last path wins
PREPEND_PATH_LIST = [
    # add Python hooks for global and user customization
    "/opt/python-hooks",
    #
    # more public directory for dynamic libraries `/opt/pyvenv-libs`
    # these are added dynamically to the container at runtime
    # e.g. HivePythonToolConfig generates a python library and uploads it to this path
    "/opt/pyvenv-libs",
    #
    # override libraries, e.g. `oai_agent`, `hive_client`, etc.
    # we use this to ensure the latest code in monorepo is included in container
    # http://go/docs-link/cua-chrome-oai-agent-docker-dependencies
    "/opt/pyvenv-overrides",
]

for path in PREPEND_PATH_LIST:
    if path not in sys.path:
        sys.path.insert(0, path)
