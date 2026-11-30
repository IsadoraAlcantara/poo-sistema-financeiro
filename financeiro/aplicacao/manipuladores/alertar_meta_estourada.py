from financeiro.aplicacao.barramento_eventos import BarramentoDeEventos
from financeiro.aplicacao.verificar_limite_categoria import VerificarLimiteCategoria
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.eventos import LancamentoRegistrado, MetaAtingida


class AlertarMetaEstourada:
    def __init__(
        self,
        verificar_limite: VerificarLimiteCategoria,
        barramento: BarramentoDeEventos | None = None,
    ) -> None:
        self._verificar_limite = verificar_limite
        self._barramento = barramento
        self.alertas_emitidos: list[str] = []

    def __call__(self, evento: LancamentoRegistrado) -> None:
        categoria = evento.lancamento.categoria
        if not isinstance(categoria, CategoriaDespesa):
            return

        if self._verificar_limite.executar(categoria):
            mensagem = f"Alerta: limite da categoria {categoria.nome} estourado!"
            self.alertas_emitidos.append(mensagem)
            print(mensagem)

            if self._barramento:
                self._barramento.publicar(
                    MetaAtingida(
                        nome_categoria=categoria.nome,
                        gasto_maximo=categoria.gasto_max,
                        total_atual=abs(evento.lancamento.valor),
                    )
                )