"""Reproduce the local MCP reference end to end, without an AI account."""
import asyncio
import json
from pathlib import Path
import sys

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

ROOT = Path(__file__).resolve().parents[1]


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


async def run():
    launch = StdioServerParameters(
        command=sys.executable, cwd=ROOT, args=[
            "-m", "natustack.transports.mcp_stdio",
            "--allow", "service.health.read", "--allow", "example.temperature.convert",
        ])
    async with stdio_client(launch) as (reader, writer):
        async with ClientSession(reader, writer, read_timeout_seconds=8) as client:
            info = await client.initialize()
            require(info.server_info.name == "NatuStack", "unexpected server")
            require(info.server_info.version == "0.2.0", "unexpected server version")
            names = sorted(tool.name for tool in (await client.list_tools()).tools)
            require(names == ["example.temperature.convert", "service.health.read"],
                    "scoped discovery mismatch")
            print(json.dumps({"server_version": info.server_info.version,
                              "protocol_version": info.protocol_version, "tools": names}))
            for name, params, expected, data in [
                ("service.health.read", {}, "success", {"status": "healthy"}),
                ("example.temperature.convert", {"celsius": 20}, "success", {"value": 340}),
                ("system.status.read", {}, "denied", None),
                ("example.temperature.convert", {"celsius": True}, "invalid_input", None),
            ]:
                result = await client.call_tool(name, params)
                payload = result.structured_content
                require(isinstance(payload, dict), "missing structured result")
                require(payload["receipt"]["outcome"] == expected, "unexpected outcome")
                require(payload["data"] == data, "unexpected result data")
                require(result.is_error == (expected != "success"), "bad protocol error flag")
                print(json.dumps({"tool": name, "outcome": expected, "data": data,
                                  "request_id": payload["receipt"]["request_id"]}))
    print("MCP DEMO PASS (synthetic local stdio; no production or remote access claim)")


if __name__ == "__main__":
    asyncio.run(run())
