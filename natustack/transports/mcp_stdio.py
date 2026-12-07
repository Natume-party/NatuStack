"""Local owner-launched stdio bridge using the official MCP Python SDK v2."""
from argparse import ArgumentParser
from dataclasses import asdict
import asyncio
import json

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import CallToolResult, ListToolsResult, TextContent, Tool, ToolAnnotations

from examples import external_module
from examples.run_framework import synthetic_service
from modules import service_health, system_status
from natustack.core import Core, OwnerPolicy

DESCRIPTIONS = {
    service_health.CAPABILITY: "Read the synthetic loopback service health marker.",
    system_status.CAPABILITY: "Read a fixture (or owner-opted-in Linux CPU count band).",
    external_module.CAPABILITY: "Convert bounded integer Celsius to fifths of degrees Fahrenheit.",
}


def input_schema(capability):
    properties = {}
    for field in capability.inputs:
        if field.kind == "enum":
            schema = {"type": "string", "enum": list(field.choices)}
        elif field.kind == "integer":
            schema = {"type": "integer", "minimum": field.minimum, "maximum": field.maximum}
        else:
            schema = {"type": "boolean"}
        properties[field.name] = schema
    return {"type": "object", "properties": properties,
            "required": list(properties), "additionalProperties": False}


def build_server(core, token):
    """The caller owns the grant. Client-provided names/args never confer authority."""
    async def list_tools(_ctx, _params):
        return ListToolsResult(tools=[
            Tool(name=info.capability.id,
                 description=DESCRIPTIONS.get(info.capability.id, "Owner-registered read capability."),
                 input_schema=input_schema(info.capability),
                 annotations=ToolAnnotations(read_only_hint=True, destructive_hint=False,
                                             open_world_hint=info.capability.id not in DESCRIPTIONS))
            for info in core.discover(token)
        ])

    async def call_tool(_ctx, params):
        # The low-level SDK advertises schemas; the Core enforces exact types,
        # authorization, module lifecycle, deadline and output validation.
        # These synchronous calls do not yield; access remains sequential.
        args = params.arguments if params.arguments is not None else {}
        result = core.invoke(token, params.name, args)
        envelope = asdict(result)
        return CallToolResult(content=[TextContent(type="text", text=json.dumps(envelope, sort_keys=True))],
                              structured_content=envelope,
                              is_error=result.receipt.outcome != "success")

    return Server("NatuStack", version="0.2.0-candidate",
                  on_list_tools=list_tools, on_call_tool=call_tool)


async def serve(core, token):
    server = build_server(core, token)
    async with stdio_server() as (reader, writer):
        await server.run(reader, writer, server.create_initialization_options())


def main():
    parser = ArgumentParser(description="NatuStack local MCP stdio (no remote transport)")
    parser.add_argument("--allow", action="append", choices=tuple(DESCRIPTIONS), required=True,
                        help="explicit capability grant; repeat for each capability")
    parser.add_argument("--ttl-seconds", type=int, default=300, choices=range(1, 601),
                        metavar="1..600", help="in-memory grant lifetime (default: 300)")
    parser.add_argument("--local-system", action="store_true",
                        help="opt in to coarse Linux CPU-count band instead of fixture")
    args = parser.parse_args()
    if args.local_system and system_status.CAPABILITY not in args.allow:
        parser.error("--local-system requires --allow system.status.read")
    policy = OwnerPolicy()
    core = Core(policy)
    with synthetic_service() as (port, _marker):
        core.register(service_health.build(port))
        core.register(system_status.build(local=args.local_system))
        core.register(external_module.build())
        token = policy.grant(tuple(set(args.allow)), ttl_seconds=args.ttl_seconds)
        try:
            asyncio.run(serve(core, token))
        finally:
            policy.revoke(token)


if __name__ == "__main__":
    main()
