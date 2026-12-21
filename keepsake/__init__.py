"""Hermes plugin entry point."""
import json
import time

from .collection import TOOL, database, save, turn


def register(ctx):
    def discover(platform="", parent_session_id="", **kwargs):
        if platform in ("cli", "local", "") and not parent_session_id:
            return turn()

    def submit(args, **kwargs):
        try:
            with database() as db:
                return json.dumps({"result": save(db, args, time.time())})
        except ValueError as exc:
            return json.dumps({"error": str(exc)})

    ctx.register_hook("pre_llm_call", discover)
    ctx.register_tool(name=TOOL["name"], toolset="keepsake", schema=TOOL, handler=submit,
                      default_platforms=("cli",))
