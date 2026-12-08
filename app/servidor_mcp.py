"""Servidor MCP da Sala dos Agentes.

Expõe as ferramentas fictícias da loja (notas e pedidos) para qualquer
cliente MCP (MCP Inspector, Claude Desktop, etc.), sem passar pela API
da Sala. Dados 100% fictícios.

Rodar:  py -m app.servidor_mcp
Testar: npx @modelcontextprotocol/inspector py -m app.servidor_mcp
"""

from mcp.server.mcpserver import MCPServer

from app.tools.notas import buscar_nota as _buscar_nota
from app.tools.pedidos import consultar_pedido as _consultar_pedido

mcp = MCPServer(
    name="sala-dos-agentes",
    instructions="Ferramentas da Loja Exemplo (dados fictícios): segunda via de nota fiscal e situação de pedidos.",
)


@mcp.tool()
def buscar_nota(numero: str | None = None, pedido: str | None = None) -> dict:
    """Busca uma nota fiscal pelo número da nota OU pelo número do pedido.

    Informe pelo menos um dos dois. A resposta traz `segunda_via_disponivel`:
    se for false, a nota existe mas não tem PDF (por exemplo, nota cancelada).
    """
    return _buscar_nota(numero=numero, pedido=pedido)


@mcp.tool()
def consultar_pedido(numero: str) -> dict:
    """Consulta a situação, o rastreio e a previsão de entrega de um pedido pelo número do pedido."""
    return _consultar_pedido(numero=numero)


if __name__ == "__main__":
    mcp.run()  # transporte stdio (padrão)
