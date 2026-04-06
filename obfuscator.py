import base64
import gzip
import re
import textwrap
from io import BytesIO

import discord
from discord.ext import commands


def _extract_code(raw: str) -> str:
    fence = re.search(r"```(?:\w+)?\n([\s\S]*?)```", raw)
    if fence:
        return fence.group(1).strip()
    return raw.strip()


def _obfuscate_python(source: str) -> str:
    payload_bytes = gzip.compress(source.encode("utf-8"))
    payload_b64 = base64.b64encode(payload_bytes).decode("ascii")
    stub = textwrap.dedent(
        f"""\
        # Obfuscated with PhaseBase Python Obfuscator
        import base64
        import gzip

        _payload = "{payload_b64}"
        _code = gzip.decompress(base64.b64decode(_payload)).decode("utf-8")
        exec(_code)
        """
    ).strip()
    return stub


class Obfuscator(commands.Cog):
    """Obfuscation commands."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="obfpy", help="Obfuscate Python code. Usage: !obfpy <code>")
    async def obfpy(self, ctx: commands.Context, *, code: str):
        code = _extract_code(code)
        if not code:
            await ctx.reply("⚠️ Provide some Python code to obfuscate.", mention_author=False)
            return
        if len(code) > 8000:
            await ctx.reply("⚠️ Code too long (max ~8000 chars).", mention_author=False)
            return

        stub = _obfuscate_python(code)
        await ctx.reply(f"Here you go:\n```python\n{stub}\n```", mention_author=False)


async def setup(bot: commands.Bot):
    await bot.add_cog(Obfuscator(bot))
