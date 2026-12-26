import os

from google import genai
from mcp.server.fastmcp import FastMCP

from core import run_agents

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
SECRET = os.environ["MCP_SECRET"]
if len(SECRET) < 32:
    raise SystemExit("MCP_SECRET en az 32 karakter olmalı.")

client = genai.Client()  # GEMINI_API_KEY ortam değişkeninden okunur
mcp = FastMCP(
    "subagents",
    host="0.0.0.0",
    port=int(os.environ.get("PORT", "8000")),
    streamable_http_path=f"/{SECRET}/mcp",
    stateless_http=True,
)


async def generate(prompt):
    r = await client.aio.models.generate_content(model=MODEL, contents=prompt)
    return r.text


@mcp.tool()
async def spawn_agents(tasks: list[str], context: str = "") -> list[dict]:
    """En fazla 5 bağımsız görevi paralel Gemini alt ajanlarına dağıtır."""
    return await run_agents(tasks, generate, context)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
