"""Fixed-address MCP client. Usage: world.py list | call NAME JSON_OBJECT."""

import http.client
import json
import sys


def decode(raw, content_type):
    if "text/event-stream" in content_type:
        for block in raw.decode().replace("\r\n", "\n").split("\n\n"):
            data = "\n".join(
                line[5:].lstrip()
                for line in block.splitlines()
                if line.startswith("data:")
            )
            if data:
                obj = json.loads(data)
                if "result" in obj or "error" in obj:
                    return obj
        raise ValueError("No MCP response event")
    return json.loads(raw)


class World:
    def __init__(self):
        self.session = None
        self.counter = 0
        self.request(
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "deepseek-world-bridge", "version": "1"},
            },
        )
        self.request("notifications/initialized", {}, notification=True)

    def request(self, method, params, notification=False):
        self.counter += 1
        data = {"jsonrpc": "2.0", "method": method, "params": params}
        if not notification:
            data["id"] = self.counter
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": "2024-11-05",
        }
        if self.session:
            headers["Mcp-Session-Id"] = self.session
        connection = http.client.HTTPConnection("world", 8000, timeout=120)
        try:
            connection.request("POST", "/mcp", json.dumps(data), headers)
            response = connection.getresponse()
            raw = response.read(16 * 1024 * 1024 + 1)
            if not 200 <= response.status < 300 or len(raw) > 16 * 1024 * 1024:
                raise RuntimeError("MCP transport failed: HTTP " + str(response.status))
            self.session = response.getheader("Mcp-Session-Id") or self.session
            if notification:
                return None
            value = decode(raw, response.getheader("Content-Type", ""))
            if "error" in value:
                raise RuntimeError(json.dumps(value["error"]))
            return value["result"]
        finally:
            connection.close()


def main():
    if sys.argv[1:] == ["list"]:
        world = World()
        tools, cursor = [], None
        while True:
            result = world.request("tools/list", {"cursor": cursor} if cursor else {})
            tools.extend(result["tools"])
            cursor = result.get("nextCursor")
            if not cursor:
                break
        output = {"tools": tools}
    elif len(sys.argv) == 4 and sys.argv[1] == "call":
        arguments = json.loads(sys.argv[3])
        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be an object")
        output = World().request(
            "tools/call", {"name": sys.argv[2], "arguments": arguments}
        )
    else:
        raise ValueError("Usage: world.py list | call NAME JSON_OBJECT")
    print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    main()
