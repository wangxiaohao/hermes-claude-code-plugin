"""claude-code plugin — registration."""

from . import schemas, tools


def register(ctx):
    ctx.register_tool(
        name="claude_code",
        toolset="claude_code",
        schema=schemas.CLAUDE_CODE,
        handler=tools.claude_code,
    )
