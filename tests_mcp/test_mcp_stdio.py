"""Real official SDK client/server acceptance over subprocess stdio."""
import asyncio
from contextlib import asynccontextmanager
import json
from pathlib import Path
import subprocess
import sys
import unittest

from mcp import Client, ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

from examples import external_module
from modules import service_health, system_status
from natustack.core import Core, OwnerPolicy
from natustack.transports.mcp_stdio import build_server

ROOT = Path(__file__).resolve().parents[1]
HEALTH = service_health.CAPABILITY
STATUS = system_status.CAPABILITY
CONVERT = external_module.CAPABILITY


@asynccontextmanager
async def session(*args):
    server = StdioServerParameters(command=sys.executable, args=[
        "-m", "natustack.transports.mcp_stdio", *args], cwd=ROOT)
    async with stdio_client(server) as (reader, writer):
        async with ClientSession(reader, writer, read_timeout_seconds=8) as client:
            await client.initialize()
            yield client


class StdioAcceptance(unittest.IsolatedAsyncioTestCase):
    def outcome(self, result, expected):
        payload = result.structured_content
        self.assertEqual(payload, json.loads(result.content[0].text))
        self.assertEqual(set(payload), {"receipt", "data"})
        self.assertEqual(set(payload["receipt"]), {"request_id", "module_id", "capability_id",
                                                  "contract_version", "outcome", "elapsed_ms"})
        self.assertEqual(payload["receipt"]["outcome"], expected)
        self.assertEqual(payload["receipt"]["contract_version"], "1")
        self.assertRegex(payload["receipt"]["request_id"], r"^[0-9a-f]{32}$")
        self.assertEqual(result.is_error, expected != "success")
        if expected != "success":
            self.assertIsNone(payload["data"])
        return payload

    async def test_discovery_and_three_real_calls(self):
        async with session("--allow", HEALTH, "--allow", STATUS, "--allow", CONVERT) as client:
            tools = {t.name: t for t in (await client.list_tools()).tools}
            self.assertEqual(set(tools), {HEALTH, STATUS, CONVERT})
            self.assertEqual(tools[CONVERT].input_schema, {
                "type": "object", "properties": {"celsius": {"type": "integer", "minimum": -40,
                "maximum": 100}}, "required": ["celsius"], "additionalProperties": False})
            self.assertTrue(tools[CONVERT].annotations.read_only_hint)
            self.assertEqual(self.outcome(await client.call_tool(HEALTH, {}), "success")["data"],
                             {"status": "healthy"})
            self.assertEqual(self.outcome(await client.call_tool(STATUS, {}), "success")["data"],
                             {"source": "fixture", "cpu_band": "5-16"})
            self.assertEqual(self.outcome(await client.call_tool(CONVERT, {"celsius": 20}), "success")["data"],
                             {"value": 340})

    async def test_scope_and_unknown_are_denied_without_leak(self):
        async with session("--allow", HEALTH) as client:
            self.assertEqual([t.name for t in (await client.list_tools()).tools], [HEALTH])
            for name in (STATUS, "owner.grant", "missing.capability"):
                receipt = self.outcome(await client.call_tool(name, {}), "denied")["receipt"]
                self.assertIsNone(receipt["module_id"])
                self.assertIsNone(receipt["capability_id"])

    async def test_strict_inputs_and_recovery(self):
        async with session("--allow", CONVERT) as client:
            for args in ({"celsius": True}, {"celsius": 20.0}, {"celsius": 101},
                         {"celsius": 20, "token": "not-a-grant"}, {}):
                self.outcome(await client.call_tool(CONVERT, args), "invalid_input")
            self.outcome(await client.call_tool(CONVERT, {"celsius": 20}), "success")

    async def test_expiry(self):
        async with session("--allow", CONVERT, "--ttl-seconds", "1") as client:
            await asyncio.sleep(1.1)
            self.assertEqual((await client.list_tools()).tools, [])
            self.outcome(await client.call_tool(CONVERT, {"celsius": 20}), "denied")

    async def test_live_opt_in(self):
        if not sys.platform.startswith("linux"):
            self.skipTest("Linux-only local source")
        async with session("--allow", STATUS, "--local-system") as client:
            data = self.outcome(await client.call_tool(STATUS, {}), "success")["data"]
            self.assertEqual(data["source"], "local")
            self.assertIn(data["cpu_band"], system_status.BANDS)

    async def test_owner_lifecycle_in_process_official_client(self):
        policy = OwnerPolicy()
        core = Core(policy)
        core.register(external_module.build())
        token = policy.grant([CONVERT])
        async with Client(build_server(core, token), cache=None) as client:
            self.assertEqual([t.name for t in (await client.list_tools()).tools], [CONVERT])
            core.disable("example.converter")
            self.assertEqual((await client.list_tools()).tools, [])
            self.outcome(await client.call_tool(CONVERT, {"celsius": 20}), "disabled")
            core.enable("example.converter")
            self.outcome(await client.call_tool(CONVERT, {"celsius": 20}), "success")
            core.unregister("example.converter")
            core.register(external_module.build())
            self.assertEqual((await client.list_tools()).tools, [])
            response = await client.call_tool(CONVERT, {"celsius": 20})
            self.outcome(response, "denied")
            self.assertNotIn(token, response.content[0].text)

    def test_launch_requires_explicit_grant(self):
        for args in ([], ["--allow", HEALTH, "--local-system"], ["--allow", "owner.grant"],
                     ["--allow", HEALTH, "--ttl-seconds", "601"]):
            result = subprocess.run([sys.executable, "-m", "natustack.transports.mcp_stdio", *args],
                                    cwd=ROOT, capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")


if __name__ == "__main__":
    unittest.main()
