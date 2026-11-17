from app.agentes.base import rodar_agente
from app.eventos import Emissor
from app.orquestrador import (
    ESPECIALISTAS,
    MENSAGEM_TRANSFERENCIA,
    ORQUESTRADOR_ID,
    conferir,
    rotear,
)


def rodar_conversa(mensagem: str, emissor: Emissor, historico: list[dict] | None = None) -> str:
    emissor.emitir("cliente_chegou", agente=ORQUESTRADOR_ID)
    causa = None
    execucao_resposta = None  # o consumo da recepção, quando o próximo evento é a resposta ao cliente

    try:
        rota = rotear(mensagem, historico)
        if rota["tipo"] == "encaminhar":
            especialista = ESPECIALISTAS[rota["especialista"]]
            emissor.emitir("delegacao", agente=especialista.id, execucao=rota["execucao"])
            resultado = rodar_agente(especialista, mensagem, emissor, historico)
            resposta, status, causa = conferir(resultado, emissor)
        elif rota["tipo"] == "fora_do_escopo":
            resposta, status = rota["texto"], "fora_do_escopo"
            execucao_resposta = rota["execucao"]
        else:
            resposta, status, causa = MENSAGEM_TRANSFERENCIA, "erro", "rota_invalida"
            execucao_resposta = rota["execucao"]

    except Exception as erro:
        print(f"  ERRO: {erro}")
        resposta, status, causa = MENSAGEM_TRANSFERENCIA, "erro", "excecao"

    emissor.emitir("resposta_cliente", agente=ORQUESTRADOR_ID, status=status, causa=causa, execucao=execucao_resposta)
    emissor.emitir("conversa_encerrada")
    return resposta


if __name__ == "__main__":
    perguntas = [
        "Oi, preciso da nota fiscal 1001.",
        "Cadê meu pedido 50002?",
        "Me manda minha nota fiscal?",
        "Qual o horário de funcionamento da loja?",
        "Meu pedido 50001 chegou, mas preciso da nota fiscal dele.",
    ]
    for pergunta in perguntas:
        print(f"\nCLIENTE: {pergunta}")
        emissor = Emissor()
        resposta = rodar_conversa(pergunta, emissor)
        print(f"AGENTE: {resposta}")
        print(f"  ({len(emissor.eventos)} eventos: {[e.tipo for e in emissor.eventos]})")