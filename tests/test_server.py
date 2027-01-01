#!/usr/bin/env python3
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
proc = subprocess.Popen([sys.executable, str(ROOT/"server.py")],
                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
def rpc(id_, method, params=None):
    proc.stdin.write(json.dumps({"jsonrpc":"2.0","id":id_,"method":method,
                                 "params":params or {}})+"\n"); proc.stdin.flush()
    return json.loads(proc.stdout.readline())
init = rpc(1,"initialize",{"protocolVersion":"2024-11-05"})
print("initialize:", init["result"]["serverInfo"])
tools = rpc(2,"tools/list")["result"]["tools"]
print("tools/list:", [t["name"] for t in tools])
def call(id_, name, args):
    r = rpc(id_,"tools/call",{"name":name,"arguments":args})
    return json.loads(r["result"]["content"][0]["text"])
stats = call(3,"catalogue_stats",{})
print("catalogue_stats:", stats["total_services"], stats["by_country"])
assert stats["total_services"] == 56
res = call(4,"search_services",{"query":"invoice","country":"UK","limit":3})
print("search UK+invoice total:", res["total_matching"],
      [s["name"] for s in res["services"]])
assert res["total_matching"] >= 1
one = call(5,"get_service",{"service_id":"pakistan-14"})
print("get_service pakistan-14:", one["found"], one["service"]["name"])
assert one["found"]
missing = call(6,"get_service",{"service_id":"nope"})
assert missing["found"] is False
proc.stdin.close(); proc.wait(timeout=5)
print("ALL TESTS PASSED")
