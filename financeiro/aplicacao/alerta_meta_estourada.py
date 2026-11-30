from financeiro.aplicacao.observador_lancamento import ObservadorDeLancamento
from financeiro.aplicacao.verificar_limite_categoria import VerificarLimiteCategoria
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.lancamento import Lancamento


class AlertaMetaEstourada(ObservadorDeLancamento):
    def __init__(self, verificar_limite: VerificarLimiteCategoria) -> None:
        self._verificar_limite = verificar_limite
        self.alertas_emitidos: list[str] = []

    def atualizar(self, lancamento: Lancamento) -> None:
        categoria = lancamento.categoria
        if not isinstance(categoria, CategoriaDespesa):
            return

        if self._verificar_limite.executar(categoria):
            mensagem = f"Alerta: limite da categoria {categoria.nome} estourado!"
            self.alertas_emitidos.append(mensagem)
            print(mensagem)