"""Loopback HTTP smoke test. All requests use synthetic repository fixtures."""
import json
import socket
import threading
import time
from urllib.request import ProxyHandler, Request, build_opener

import uvicorn
import yaml

from app import DEFAULT_ROOT, create_app


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("127.0.0.1", 0))
    sock.listen()
    port = sock.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(
        create_app(DEFAULT_ROOT), host="127.0.0.1", port=port,
        log_level="warning", access_log=False,
    ))
    process = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    process.start()
    opener = build_opener(ProxyHandler({}))
    try:
        until = time.monotonic() + 15
        while not server.started and process.is_alive() and time.monotonic() < until:
            time.sleep(0.05)
        if not server.started:
            raise RuntimeError("The loopback REST server did not start.")
        base = f"http://127.0.0.1:{port}"
        with opener.open(base + "/health", timeout=10) as response:
            health = json.load(response)
            assert response.headers["X-EAI-Source-SHA256"] == health["source_sha256"]
            assert response.status == 200
        fixture = yaml.safe_load(
            (DEFAULT_ROOT / "examples/semantic-alignment/meaning-split-valid.yaml").read_text(
                encoding="utf-8"
            )
        )
        fixture["actors"][0]["core_actions"][0]["microstructures"][0]["ai_actions"] = ["AIA-99"]
        payload = json.dumps(fixture).encode("utf-8")
        request = Request(base + "/validate/profile/CP-02", data=payload,
                          headers={"Content-Type": "application/json"})
        with opener.open(request, timeout=10) as response:
            result = json.load(response)
            assert response.status == 200
            assert result["standard_version"] == health["standard_version"]
            assert result["conformance"] == "non_conformant"
            assert "EAI-D026" in {item["code"] for item in result["diagnostics"]}
        print("Loopback HTTP: identity and unresolved AI action rejection verified.")
    finally:
        server.should_exit = True
        process.join(timeout=10)
        sock.close()


if __name__ == "__main__":
    main()
