"""Testa o servidor MCP da Sala dos Agentes como um cliente MCP de verdade.

Sobe o servidor por stdio (o mesmo jeito que o Claude Desktop ou o MCP Inspector usam),
lista as ferramentas e roda casos com resultado esperado.

Rodar (na raiz do projeto, com a .venv ativa):  py -m scripts.testar_mcp
"""

import json
import sys

import anyio
from mcp.client.client import Client, StdioServerParameters

# (ferramenta, argumentos, status esperado)
CASOS = [
    ("buscar_nota", {"numero": "1001"}, "ok"),
    ("buscar_nota", {"pedido": "50003"}, "ok"),  # nota cancelada: segunda_via_disponivel = false
    ("buscar_nota", {}, "erro"),  # sem número nem pedido
    ("consultar_pedido", {"numero": "50002"}, "ok"),
    ("consultar_pedido", {"numero": "99999"}, "nao_encontrado"),
]


async def main() -> int:
    servidor = StdioServerParameters(command=sys.executable, args=["-m", "app.servidor_mcp"])
    falhas = 0

    async with Client(servidor) as cliente:
        ferramentas = await cliente.list_tools()
        nomes = [f.name for f in ferramentas.tools]
        print(f"Ferramentas expostas: {', '.join(nomes)}\n")

        for nome, argumentos, esperado in CASOS:
            if nome not in nomes:
                print(f"FALHOU  {nome} {argumentos} -> ferramenta não exposta")
                falhas += 1
                continue

            resultado = await cliente.call_tool(nome, argumentos)
            resposta = json.loads(resultado.content[0].text)
            status = resposta.get("status")
            marca = "ok     " if status == esperado else "FALHOU "
            if status != esperado:
                falhas += 1
            extra = ""
            if nome == "buscar_nota" and "nota" in resposta:
                extra = f" (segunda_via_disponivel={resposta['nota']['segunda_via_disponivel']})"
            print(f"{marca} {nome} {argumentos} -> status={status} (esperado {esperado}){extra}")

    print(f"\n{len(CASOS) - falhas}/{len(CASOS)} casos passaram")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(anyio.run(main))
