"""Serve one read-only MCP fixture tool. No Gitea or model credentials are needed."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = {
    "name": "read_fixture_marker",
    "description": "Read the marker from the fixture service.",
    "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        method = request["method"]
        if "id" not in request:
            self.send_response(202)
            self.end_headers()
            return

        reply = {"jsonrpc": "2.0", "id": request["id"]}
        if method == "initialize":
            reply["result"] = {
                "protocolVersion": "2025-03-26",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "harness-fixture", "version": "1"},
            }
        elif method == "tools/list":
            reply["result"] = {"tools": [TOOL]}
        elif method == "tools/call" and request["params"]["name"] == TOOL["name"]:
            print("fixture tool invoked", flush=True)
            reply["result"] = {
                "content": [{"type": "text", "text": "MCP_OK_7164"}],
            }
        else:
            reply["error"] = {"code": -32601, "message": "Method not found"}

        data = json.dumps(reply).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
