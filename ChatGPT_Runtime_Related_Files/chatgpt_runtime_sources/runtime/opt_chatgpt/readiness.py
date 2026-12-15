"""Check ChatGPT image readiness using only the isolated system Python's stdlib."""

import http.client
import json
import socket
import xmlrpc.client
from contextlib import closing
from dataclasses import dataclass


@dataclass(frozen=True)
class Process:
    state: str
    exit_status: int


def main() -> None:
    # These image-owned setup scripts exit 42 after completing (or being disabled).
    # RUNNING is insufficient: artifact_tool_v2 may still be writing Python hooks.
    initializers = (
        "apply_patch",
        "artifact_tool_v2",
        "caas_package_mirror",
        "certs",
        "policy_merge",
    )
    with closing(http.client.HTTPConnection("localhost", timeout=2)) as supervisor:
        supervisor.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        supervisor.sock.settimeout(2)
        supervisor.sock.connect("/var/run/supervisor.sock")
        supervisor.request(
            "POST",
            "/RPC2",
            xmlrpc.client.dumps((), methodname="supervisor.getAllProcessInfo").encode(),
            {"Content-Type": "text/xml"},
        )
        response = supervisor.getresponse()
        if response.status != 200:
            raise RuntimeError("Supervisor is unavailable")
        process_info = xmlrpc.client.loads(response.read())[0][0]
    processes = {
        info["name"]: Process(state=info["statename"], exit_status=info["exitstatus"])
        for info in process_info
    }
    for name in initializers:
        process = processes.get(name)
        if process is None or process.state != "EXITED" or process.exit_status != 42:
            raise RuntimeError(f"Image initialization is incomplete: {name}")
    python_tool = processes.get("python_tool")
    if python_tool is None or python_tool.state != "RUNNING":
        raise RuntimeError("python_tool is not running")

    # HTTP 200 alone also covers dead/restarting kernels. Use the kernel state,
    # and connect directly to loopback so proxy configuration cannot affect this.
    # The ChatGPT unified image moves Jupyter from the base image's 6379 to 8080.
    with closing(http.client.HTTPConnection("127.0.0.1", 8080, timeout=2)) as jupyter:
        jupyter.request("GET", "/status")
        response = jupyter.getresponse()
        if response.status != 200 or json.loads(response.read()).get("kernel_status") != "running":
            raise RuntimeError("Jupyter kernel is not ready")


if __name__ == "__main__":
    main()
