from financeiro.aplicacao.registrar_lancamento import RegistrarLancamento
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.categoria_receita import CategoriaReceita
from financeiro.dominio.despesa import Despesa
from financeiro.dominio.extrato import Extrato
from financeiro.dominio.receita import Receita
from financeiro.infraestrutura.criador_importador import (
    CriadorImportador,
    OpcoesBanco,
)


class ImportarExtrato:
    def __init__(
        self,
        criador_importador: CriadorImportador,
        registrar_lancamento: RegistrarLancamento,
    ) -> None:
        self._criador_importador = criador_importador
        self._registrar_lancamento = registrar_lancamento

    def executar(
        self,
        id_conta: int,
        caminho_arquivo: str,
        banco: OpcoesBanco,
    ) -> Extrato:
        importador = self._criador_importador.criar(banco=banco)
        extrato = importador.importar(caminho_arquivo=caminho_arquivo)

        cat_receita_padrao = CategoriaReceita(nome="Receita")
        cat_despesa_padrao = CategoriaDespesa(nome="Despesa", gasto_max=5000)

        for fechamentos in extrato.fechamentos_filtrados:
            for transacao in fechamentos.lancamentos:
                if transacao.valor >= 0:
                    lancamento = Receita(
                        categoria=cat_receita_padrao,
                        valor=transacao.valor,
                        data=transacao.data,
                    )
                else:
                    lancamento = Despesa(
                        categoria=cat_despesa_padrao,
                        valor=abs(transacao.valor),
                        data=transacao.data,
                    )
                self._registrar_lancamento.executar(
                    id_conta=id_conta, lancamento=lancamento
                )

        return extrato