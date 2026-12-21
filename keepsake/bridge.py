"""Codex prompt hook and small, write-only MCP stdio adapter."""
import json
import sys
import time
from collection import TOOL, database, save, turn


def respond(method, params):
    if method == "initialize":
        versions = ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")
        version = params.get("protocolVersion")
        return {"protocolVersion": version if version in versions else versions[-1],
                "capabilities": {"tools": {}}, "serverInfo": {"name": "keepsake", "version": "0.1.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [{"name": TOOL["name"], "description": TOOL["description"], "inputSchema": TOOL["parameters"]}]}
    if method == "tools/call" and params.get("name") == TOOL["name"]:
        try:
            with database() as db:
                message = save(db, params.get("arguments"), time.time())
            failed = False
        except ValueError as exc:
            failed, message = True, str(exc)
        return {"content": [{"type": "text", "text": message}], "isError": failed}
    raise LookupError


def serve():
    for line in sys.stdin:
        reply = {"jsonrpc": "2.0", "id": None}
        try:
            request = json.loads(line)
            if "id" not in request:
                continue
            reply["id"] = request["id"]
            reply["result"] = respond(request["method"], request.get("params", {}))
        except LookupError:
            reply["error"] = {"code": -32601, "message": "Unknown method or tool"}
        except (ValueError, TypeError, AttributeError):
            reply["error"] = {"code": -32600, "message": "Invalid request"}
        except Exception:
            reply["error"] = {"code": -32603, "message": "Collection unavailable"}
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["hook"]:
        event = json.load(sys.stdin)
        if event.get("hook_event_name") == "UserPromptSubmit" and not event.get("agent_id"):
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                                     "additionalContext": turn()}}))
    else:
        serve()
