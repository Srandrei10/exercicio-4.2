"""Cliente de teste do MCP server — Exercício 4.2.

Sobe o servidor_mcp.py via stdio, lista as tools, chama criar_tarefa e
listar_tarefas e imprime no stdout UM envelope JSON (e nada mais):

    {"tools": [...], "criar_resultado": {...}, "listar_resultado": [...]}
"""

import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVIDOR = str(Path(__file__).resolve().parent / "servidor_mcp.py")


def _textos(resultado) -> list:
    """Decodifica cada bloco de texto do resultado como JSON."""
    return [json.loads(c.text) for c in resultado.content if getattr(c, "text", None)]


def _como_objeto(resultado) -> dict:
    """Extrai um dict do resultado de uma tool, qualquer que seja a versão do SDK."""
    if resultado.isError:
        raise RuntimeError(f"tool falhou: {resultado.content}")
    estruturado = getattr(resultado, "structuredContent", None)
    if isinstance(estruturado, dict) and "result" not in estruturado:
        return estruturado
    if isinstance(estruturado, dict) and isinstance(estruturado.get("result"), dict):
        return estruturado["result"]
    return _textos(resultado)[0]


def _como_lista(resultado) -> list:
    """Extrai uma lista do resultado de uma tool, qualquer que seja a versão do SDK."""
    if resultado.isError:
        raise RuntimeError(f"tool falhou: {resultado.content}")
    estruturado = getattr(resultado, "structuredContent", None)
    if isinstance(estruturado, dict) and isinstance(estruturado.get("result"), list):
        return estruturado["result"]
    itens = _textos(resultado)
    # Algumas versões devolvem a lista inteira num bloco só; outras, um bloco por item.
    if len(itens) == 1 and isinstance(itens[0], list):
        return itens[0]
    return itens


async def main() -> dict:
    # sys.executable garante que o server rode no mesmo Python (e venv) do cliente.
    params = StdioServerParameters(command=sys.executable, args=[SERVIDOR])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            nomes = [t.name for t in tools.tools]

            criar = await session.call_tool("criar_tarefa", {"titulo": "tarefa via mcp"})
            listar = await session.call_tool("listar_tarefas", {})

            return {
                "tools": nomes,
                "criar_resultado": _como_objeto(criar),
                "listar_resultado": _como_lista(listar),
            }


if __name__ == "__main__":
    print(json.dumps(asyncio.run(main()), ensure_ascii=False))
