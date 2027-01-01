#!/usr/bin/env python3
"""Minimal MCP server (stdio, JSON-RPC 2.0) with zero dependencies.

Implements the MCP methods a client needs to discover and call tools:
initialize, notifications/initialized, ping, tools/list, tools/call.
Run:  python3 server.py        (speaks MCP on stdin/stdout)
Test: python3 tests/test_server.py
"""
import json
import sys

from services_core import load_services, search_services, get_service, catalogue_stats

SERVICES = load_services()

TOOLS = [
    {"name": "search_services",
     "description": "Search NationsDocs clerical document drafting services by keyword and country (USA, UK, Canada, Pakistan). Returns stated prices and order page. Not legal advice.",
     "inputSchema": {"type": "object", "properties": {
        "query": {"type": "string", "description": "e.g. invoice, tenancy, resume, translation"},
        "country": {"type": "string", "description": "USA, UK, Canada or Pakistan"},
        "limit": {"type": "integer", "minimum": 1, "maximum": 56, "default": 10}}}},
    {"name": "get_service",
     "description": "Get one NationsDocs service by id, e.g. uk-4 or pakistan-14.",
     "inputSchema": {"type": "object", "properties": {"service_id": {"type": "string"}}, "required": ["service_id"]}},
    {"name": "catalogue_stats",
     "description": "Counts of NationsDocs services by country and currency.",
     "inputSchema": {"type": "object", "properties": {}}},
]


def call_tool(name, args):
    args = args or {}
    if name == "search_services":
        return search_services(SERVICES, **{k: args[k] for k in ("query","country","limit") if k in args})
    if name == "get_service":
        return get_service(SERVICES, str(args.get("service_id", "")))
    if name == "catalogue_stats":
        return catalogue_stats(SERVICES)
    raise ValueError(f"Unknown tool: {name}")


def handle(msg):
    method = msg.get("method", "")
    msg_id = msg.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {
            "protocolVersion": msg.get("params", {}).get("protocolVersion", "2024-11-05"),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "nationsdocs-agent-service", "version": "0.1.0"},
        }}
    if method.startswith("notifications/"):
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = msg.get("params", {})
        try:
            result = call_tool(params.get("name"), params.get("arguments"))
            return {"jsonrpc": "2.0", "id": msg_id, "result": {
                "content": [{"type": "text", "text": json.dumps(result, indent=2)}],
                "isError": False,
            }}
        except Exception as exc:  # report as tool error, keep server alive
            return {"jsonrpc": "2.0", "id": msg_id, "result": {
                "content": [{"type": "text", "text": f"Error: {exc}"}],
                "isError": True,
            }}
    return {"jsonrpc": "2.0", "id": msg_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            response = handle(json.loads(line))
        except Exception as exc:
            response = {"jsonrpc": "2.0", "id": None,
                        "error": {"code": -32700, "message": str(exc)}}
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
