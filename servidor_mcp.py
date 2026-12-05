"""MCP server local da TODO list — Exercício 4.2.

Expõe duas tools que chamam a API REST do Exercício 4.1 (http://localhost:8000):
- criar_tarefa(titulo)  -> POST /tarefas
- listar_tarefas()      -> GET  /tarefas

Transporte: stdio. Nada é impresso no stdout além do protocolo MCP.
"""

import logging

import httpx
from mcp.server.fastmcp import FastMCP

API = "http://localhost:8000"
# Só erros no stderr: o autograder junta stderr ao stdout do cliente de teste,
# e qualquer linha de log estragaria o envelope JSON.
mcp = FastMCP("tarefas-mcp", log_level="ERROR")
logging.getLogger("httpx").setLevel(logging.WARNING)


@mcp.tool()
def criar_tarefa(titulo: str) -> dict:
    """Cria uma tarefa na API e devolve o objeto criado."""
    resp = httpx.post(f"{API}/tarefas", json={"titulo": titulo}, timeout=10)
    resp.raise_for_status()
    return resp.json()


@mcp.tool()
def listar_tarefas() -> list:
    """Lista todas as tarefas cadastradas na API."""
    resp = httpx.get(f"{API}/tarefas", timeout=10)
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    mcp.run()  # transporte stdio por padrão
