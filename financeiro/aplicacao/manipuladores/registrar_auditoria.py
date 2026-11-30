from financeiro.dominio.eventos import LancamentoRegistrado


class RegistrarAuditoria:
    def __init__(self) -> None:
        self.registros: list[str] = []

    def __call__(self, evento: LancamentoRegistrado) -> None:
        lancamento = evento.lancamento
        entrada = (
            f"[AUDITORIA] Conta={evento.id_conta} | "
            f"Categoria={lancamento.categoria.nome} | "
            f"Valor={lancamento.valor} | Data={lancamento.data}"
        )
        self.registros.append(entrada)