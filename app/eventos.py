from datetime import datetime, timezone
from typing import Callable, Literal, Optional
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

TipoEvento = Literal[
    "cliente_chegou",
    "delegacao",
    "ferramenta",
    "resposta_agente",
    "conferencia",
    "resposta_cliente",
    "conversa_encerrada",
    "transferencia",
]
StatusEvento = Literal["ok", "erro", "nao_encontrado", "fora_do_escopo"]
Causa = Literal[
    "ferramenta_desconhecida",
    "limite_voltas",
    "excecao",
    "rota_invalida",
    "conferencia_reprovada",
    "outro",
]
Moeda = Literal["BRL", "USD"]


class Tokens(BaseModel):
    model_config = ConfigDict(extra="forbid")

    entrada: int = Field(ge=0)
    saida: int = Field(ge=0)


class Dinheiro(BaseModel):
    model_config = ConfigDict(extra="forbid")

    valor: float = Field(ge=0)
    moeda: Moeda


class Execucao(BaseModel):
    """Consumo de um passo que chamou o modelo. Espelho do ExecucaoSchema.partial() do front, sem o harness."""

    model_config = ConfigDict(extra="forbid")

    modelo: Optional[str] = None
    tokens: Optional[Tokens] = None
    custo_estimado: Optional[Dinheiro] = Field(default=None, alias="custoEstimado")


class EventoSala(BaseModel):
    """Espelho do EventoSala do front (packages/schema/src/eventos.ts)."""

    id: str
    andar_id: str = Field(alias="andarId")
    sala_id: str = Field(alias="salaId")
    ambiente: Literal["producao", "homolog", "demo"]
    ts: str
    conversa: str
    tipo: TipoEvento
    para_sala: Optional[str] = Field(default=None, alias="paraSala")  # só na transferencia
    agente: Optional[str] = None
    ferramenta: Optional[str] = None
    status: Optional[StatusEvento] = None
    duracao_ms: Optional[int] = Field(default=None, alias="duracaoMs")
    caso_id: Optional[str] = Field(default=None, alias="casoId")
    execucao: Optional[Execucao] = None  # só quando o passo chamou o modelo
    funcao: Optional[str] = None  # só no tipo "ferramenta"
    causa: Optional[Causa] = None  # só com status "erro"


def imprimir_evento(evento: EventoSala) -> None:
    print("  EVENTO", evento.model_dump_json(by_alias=True, exclude_none=True))


class Emissor:
    def __init__(
        self,
        andar_id: str = "modelo",
        sala_id: str = "sala",
        ambiente: str = "demo",
        destino: Callable[[EventoSala], None] = imprimir_evento,
        conversa: Optional[str] = None,
    ):
        self.andar_id = andar_id
        self.sala_id = sala_id
        self.ambiente = ambiente
        self.destino = destino
        self.conversa = conversa or uuid4().hex[:12]
        self.eventos: list[EventoSala] = []

    def emitir(
        self,
        tipo: TipoEvento,
        agente: Optional[str] = None,
        ferramenta: Optional[str] = None,
        status: Optional[StatusEvento] = None,
        duracao_ms: Optional[int] = None,
        para_sala: Optional[str] = None,
        caso_id: Optional[str] = None,
        execucao: Optional[Execucao] = None,
        funcao: Optional[str] = None,
        causa: Optional[Causa] = None,
    ) -> EventoSala:
        evento = EventoSala(
            id=uuid4().hex,
            andarId=self.andar_id,
            salaId=self.sala_id,
            ambiente=self.ambiente,
            ts=datetime.now(timezone.utc).isoformat(),
            conversa=self.conversa,
            tipo=tipo,
            paraSala=para_sala,
            agente=agente,
            ferramenta=ferramenta,
            status=status,
            duracaoMs=duracao_ms,
            casoId=caso_id,
            execucao=execucao,
            funcao=funcao,
            causa=causa,
        )
        self.eventos.append(evento)
        self.destino(evento)
        return evento