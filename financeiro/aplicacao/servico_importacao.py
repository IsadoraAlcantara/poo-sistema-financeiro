# from financeiro.conta import Conta
from financeiro.aplicacao.servico_lancamento import ServicoLancamento

from financeiro.infraestrutura.criador_importador import (
    CriadorImportador,
    OpcoesBanco,
)
from financeiro.dominio.extrato import Extrato
from financeiro.dominio.receita import Receita
from financeiro.dominio.despesa import Despesa
from financeiro.dominio.categoria_receita import CategoriaReceita
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.exportador_extrato import (
    ExportadorExtrato,
)
from financeiro.infraestrutura.exportadores import (
    ExportadorCSV
)

class ServicoImportacao:

    def __init__(self, criador_importador: CriadorImportador) -> None:
        self._criador_importador = criador_importador

    def importar_para_conta(
        self,
        id_conta: int,
        caminho_arquivo: str,
        banco: OpcoesBanco,
        servico_lancamento: ServicoLancamento,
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
                servico_lancamento.registrar_lancamento(
                    id_conta=id_conta, lancamento=lancamento
                )

        return extrato

    def exportar_extrato(
        self, extrato: Extrato, nome_arquivo: str, exportador: ExportadorExtrato
    ):
        exportador.exportar(extrato=extrato, nome_arquivo=nome_arquivo)


if __name__ == "__main__":
    from financeiro.infraestrutura.leitor import Leitor
    from financeiro.dominio.conta import Conta
    from financeiro.infraestrutura.repositorio_lancamento_memoria import RepositorioLancamentoMemoria
    from financeiro.infraestrutura.repositorio_conta_memoria import RepositorioContaMemoria

    leitor = Leitor()
    criador_importador = CriadorImportador(leitor=leitor)

    repo_lancamento = RepositorioLancamentoMemoria()
    repo_conta = RepositorioContaMemoria()

    servico_importacao = ServicoImportacao(criador_importador=criador_importador)
    servico_lancamento = ServicoLancamento(repo_lancamento=repo_lancamento, repo_conta=repo_conta)

    conta = Conta()
    conta.atribuir_id(1)
    repo_conta.adicionar(conta)
    

    print("\n" + "=" * 50)
    print("ESTADO INICIAL DA CONTA")
    print("=" * 50)
    print(
        f"Total de lançamentos processados : {len(servico_lancamento.listar_lancamentos_abertos())}"
    )
    print(f"Saldo consolidado da conta       : R$ {conta.saldo:.2f}")
    print("=" * 50 + "\n")

    extrato = servico_importacao.importar_para_conta(
        id_conta=1,
        servico_lancamento=servico_lancamento,
        caminho_arquivo="extrato_outubro.csv",
        banco=OpcoesBanco.INTER,
    )

    print("\n" + "=" * 50)
    print("TRANSAÇÕES BRUTAS (DTO)")
    print("=" * 50)
    for f in extrato.fechamentos_filtrados:
        for t in f.lancamentos:
            print(
                f"Categoria: {t.categoria:<20} | Data: {t.data} | Valor: R$ {t.valor:.2f}"
            )

    print("\n" + "=" * 50)
    print("ESTADO FINAL DA CONTA")
    print("=" * 50)
    print(
        f"Total de lançamentos processados : {len(servico_lancamento.listar_lancamentos_abertos())}"
    )
    print(f"Saldo consolidado da conta       : R$ {conta.saldo:.2f}")
    for lancamento in servico_lancamento.listar_lancamentos_abertos():
        print(
            f"Categoria: {lancamento.categoria.nome:<20} | Data: {lancamento.data} | Valor: R$ {lancamento.valor:.2f}"
        )
    print("=" * 50)

    print("\n" + "=" * 50)
    print("EXPORTAÇÃO DO EXTRATO")
    print("=" * 50)
    print(
        servico_importacao.exportar_extrato(
            extrato=extrato, nome_arquivo="transacoes", exportador=ExportadorCSV()
        )
    )
    print("=" * 50)
