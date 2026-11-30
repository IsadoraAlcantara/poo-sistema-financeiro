from dataclasses import dataclass
from financeiro.dominio.lancamento import Lancamento


@dataclass(frozen=True)
class LancamentoRegistrado:
    id_conta: int
    lancamento: Lancamento


@dataclass(frozen=True)
class MetaAtingida:
    nome_categoria: str
    gasto_maximo: float
    total_atual: float