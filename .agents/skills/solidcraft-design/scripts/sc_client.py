#!/usr/bin/env python3
"""Minimal stdio MCP client for solidcraft-cli.

Usage: sc_client.py calls.json [outdir]

One headless MCP session (`solidcraft-cli mcp --headless`), so dependent calls share state.
The CLI is $SOLIDCRAFT_CLI, else solidcraft-cli on PATH, else $HERMES_HOME/bin, else the macOS app.
calls.json: [{"tool": "name", "args": {...}}, ...]  -- run in one session, in order.
Text results print; image results are saved as PNGs in outdir.
"""
import base64, json, os, shutil, subprocess, sys

MAC_APP = "/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli"
HOME_BIN = os.path.join(os.environ.get("HERMES_HOME", "/nonexistent"), "bin", "solidcraft-cli")
CLI = next((c for c in (os.environ.get("SOLIDCRAFT_CLI"), shutil.which("solidcraft-cli"), HOME_BIN, MAC_APP)
            if c and os.path.exists(c)), None) or sys.exit("solidcraft-cli not found: set SOLIDCRAFT_CLI or put it on PATH")
calls = json.load(open(sys.argv[1]))
outdir = sys.argv[2] if len(sys.argv) > 2 else "."
os.makedirs(outdir, exist_ok=True)

p = subprocess.Popen([CLI, "mcp", "--headless", "--allow-path", outdir],
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)

def send(msg):
    p.stdin.write(json.dumps(msg) + "\n"); p.stdin.flush()

def recv(want_id):
    while True:
        line = p.stdout.readline()
        if not line:
            raise SystemExit("server closed")
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("id") == want_id:
            return d

send({"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {
    "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "sc", "version": "0"}}})
recv(0)
send({"jsonrpc": "2.0", "method": "notifications/initialized"})

for i, c in enumerate(calls, 1):
    send({"jsonrpc": "2.0", "id": i, "method": "tools/call",
          "params": {"name": c["tool"], "arguments": c.get("args", {})}})
    d = recv(i)
    print(f"### {i}. {c['tool']}")
    if "error" in d:
        print("ERROR", json.dumps(d["error"])[:2000]); continue
    r = d["result"]
    if r.get("isError"):
        print("TOOL ERROR")
    for item in r.get("content", []):
        if item.get("type") == "image":
            path = os.path.join(outdir, c.get("save", f"shot_{i}.png"))
            open(path, "wb").write(base64.b64decode(item["data"]))
            print("image ->", path)
        else:
            print(item.get("text", "")[: int(c.get("max", 3000))])
p.stdin.close(); p.wait(timeout=30)
