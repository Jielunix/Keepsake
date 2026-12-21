"""Hermes plugin entry point."""
import json

from . import scanner, history
from .collection import TOOLS, dispatch, turn, database, digest, forget_source


def register(ctx):
    workers = {}

    def shutdown():
        for worker in workers.values():
            worker.set()
        workers.clear()

    if hasattr(ctx, "on_unload"):
        ctx.on_unload(shutdown)

    def opened(platform="", **kwargs):
        profile = history.profile("hermes")
        if profile not in workers and platform in ("cli", "local", ""):
            workers[profile] = scanner.start("hermes")

    def deleted(session_id="", reason="", deleted_ids=None, **kwargs):
        if reason == "delete":
            with database("hermes") as db:
                for sid in deleted_ids or [session_id]:
                    if isinstance(sid, str) and sid:
                        forget_source(db, digest(sid))

    def discover(user_message="", platform="", parent_session_id="", **kwargs):
        if platform in ("cli", "local", "") and not parent_session_id:
            opened(platform)
            return turn(user_message, 'hermes', kwargs.get('session_id'))

    def handler(name):
        def submit(args, **kwargs):
            try:
                return json.dumps({"result": dispatch("hermes", name, args)}, ensure_ascii=False)
            except ValueError as exc:
                return json.dumps({"error": str(exc)})
        return submit

    ctx.register_hook("on_session_open", opened)
    ctx.register_hook("on_session_delete", deleted)
    ctx.register_hook("pre_llm_call", discover)
    for tool in TOOLS:
        ctx.register_tool(name=tool["name"], toolset="keepsake", schema=tool, handler=handler(tool["name"]),
                          default_platforms=("cli",))
