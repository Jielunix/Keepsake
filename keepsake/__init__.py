"""Hermes plugin entry point."""
import json

from .collection import TOOLS, dispatch, turn


def register(ctx):
    def discover(user_message="", platform="", parent_session_id="", **kwargs):
        if platform in ("cli", "local", "") and not parent_session_id:
            return turn(user_message, 'hermes')

    def handler(name):
        def submit(args, **kwargs):
            try:
                return json.dumps({"result": dispatch("hermes", name, args)}, ensure_ascii=False)
            except ValueError as exc:
                return json.dumps({"error": str(exc)})
        return submit

    ctx.register_hook("pre_llm_call", discover)
    for tool in TOOLS:
        ctx.register_tool(name=tool["name"], toolset="keepsake", schema=tool, handler=handler(tool["name"]),
                          default_platforms=("cli",))
