"""Simula os erros dos agentes com um modelo falso (sem chamar a API) e mostra a causa de cada evento."""
from types import SimpleNamespace as Obj

import app.agentes.base as base
from app.agentes.notas import AGENTE_NOTAS
from app.conversa import rodar_conversa
from app.eventos import Emissor

USO = Obj(input_tokens=10, output_tokens=5)
ROTA_NOTAS = [Obj(type="tool_use", name="encaminhar", input={"especialista": "notas", "motivo": "teste"}, id="r1")]


def ferramenta(nome, entrada):
    return Obj(stop_reason="tool_use", usage=USO, content=[Obj(type="tool_use", name=nome, input=entrada, id="t1")])


def texto(t):
    return Obj(stop_reason="end_turn", usage=USO, content=[Obj(type="text", text=t)])


def simular(nome, rota, respostas_do_especialista):
    fila = iter(respostas_do_especialista)

    def criar(**parametros):
        if "tool_choice" in parametros:  # é a recepção
            return Obj(stop_reason="tool_use", usage=USO, content=rota)
        return next(fila)  # é o especialista

    base.cliente.messages.create = criar
    eventos = []
    rodar_conversa("teste", Emissor(destino=eventos.append))
    print(f"\n{nome}")
    for e in eventos:
        if e.status in ("erro", "nao_encontrado"):
            print(f"  {e.tipo:18} status={e.status:14} causa={e.causa}  ferramenta={e.ferramenta}  funcao={e.funcao}")


if __name__ == "__main__":
    simular("1. ferramenta que não existe", ROTA_NOTAS, [ferramenta("apagar_tudo", {}), texto("ok")])

    original = AGENTE_NOTAS.executores["buscar_nota"]
    AGENTE_NOTAS.executores["buscar_nota"] = lambda **k: 1 / 0
    simular("2. ferramenta com exceção", ROTA_NOTAS, [ferramenta("buscar_nota", {"numero": "1001"}), texto("ok")])
    AGENTE_NOTAS.executores["buscar_nota"] = original

    simular("3. limite de voltas", ROTA_NOTAS, [ferramenta("buscar_nota", {"numero": "1001"})] * 5)
    simular("4. resposta vazia", ROTA_NOTAS, [texto("   ")])
    simular("5. rota inválida", [Obj(type="text", text="sem ferramenta")], [])