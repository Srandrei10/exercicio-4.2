# Exercício 4.2 — MCP server local que consome a API (4.1)

**Aluno:** Andrei Rodrigues
**Disciplina:** IDP-TD 2026 — Governo Digital e Transformação de Serviços Públicos

---

## O que este projeto faz

Um **MCP server local** que expõe tools para um agente de IA criar e listar
tarefas, implementadas chamando a **API REST do Exercício 4.1**
(`http://localhost:8000`, repositório
[exercicio-4.1](https://github.com/Srandrei10/exercicio-4.1)). Contrato em
[tutorial_4.2.md](https://github.com/alexlopespereira/idp_governodigital/blob/main/exercicios/tutorial_4.2.md).

```
Agente / LLM ──MCP──▶ servidor_mcp.py ──HTTP──▶ API 4.1
```

## Estrutura

- [servidor_mcp.py](servidor_mcp.py) — MCP server com as tools `criar_tarefa` e `listar_tarefas`
- [cliente_teste.py](cliente_teste.py) — sobe o server via stdio, exercita as tools e imprime o envelope JSON
- [requirements.txt](requirements.txt) — `mcp<2`, `httpx`
- [`.autograde-exercise`](.autograde-exercise) — marcador do autograder (conteúdo: `4.2`)

## Tools expostas

| Tool | Assinatura | O que faz |
|---|---|---|
| `criar_tarefa` | `criar_tarefa(titulo: str) -> dict` | `POST /tarefas` na API e devolve a tarefa criada |
| `listar_tarefas` | `listar_tarefas() -> list` | `GET /tarefas` na API e devolve a lista |

## Como rodar

```bash
# Terminal A — API do 4.1 (reinicie p/ store limpo), no repo do 4.1
uvicorn app.main:app --port 8000

# Terminal B — neste repo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python cliente_teste.py
```

Saída esperada (uma única linha de JSON):

```json
{"tools": ["criar_tarefa", "listar_tarefas"], "criar_resultado": {"id": 1, "titulo": "tarefa via mcp", "concluida": false}, "listar_resultado": [{"id": 1, "titulo": "tarefa via mcp", "concluida": false}]}
```

## Como validar

Com a API do 4.1 no ar e o ambiente virtual deste repo ativado:

```bash
autograde validar 4.2
```

## Decisões de implementação

- **`mcp<2` no `requirements.txt`:** o esqueleto do tutorial usa
  `mcp.server.fastmcp.FastMCP`, que existe na série 1.x do SDK. Na 2.x a classe
  foi renomeada para `MCPServer` e o import do tutorial falha.
- **Logs silenciados no server** (`log_level="ERROR"` e `httpx` em `WARNING`):
  o autograder junta o stderr ao stdout do cliente; qualquer linha de log
  estragaria o envelope JSON.
- **`sys.executable` no cliente:** o server sobe no mesmo Python (e no mesmo
  ambiente virtual) do cliente, sem depender de qual `python` está no PATH.
- **Parsing tolerante do resultado das tools:** o cliente aceita tanto o
  `structuredContent` quanto os blocos de texto, e trata a lista devolvida num
  bloco só ou em um bloco por item, porque isso varia com a versão do SDK.

## Reflexão — o que o MCP abstraiu

O MCP tornou irrelevante **como se fala com a API**: quem chama
`criar_tarefa(titulo)` não precisa saber que existe uma rota `/tarefas`, que o
verbo é POST, que o corpo é JSON nem em que porta a API roda — só o nome da
tool e seus parâmetros.
