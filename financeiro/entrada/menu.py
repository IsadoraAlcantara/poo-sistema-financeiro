from collections.abc import Callable
import pytest

from financeiro.composicao import Aplicacao
from financeiro.dominio.categoria import Categoria
from financeiro.dominio.categoria_despesa import CategoriaDespesa
from financeiro.dominio.categoria_receita import CategoriaReceita
from financeiro.dominio.conta import Conta
from financeiro.dominio.despesa import Despesa
from financeiro.dominio.receita import Receita
from financeiro.dominio.criador_importador import OpcoesBanco
from financeiro.aplicacao.exportar_extrato import ExportarExtratoCasoDeUso
from financeiro.dominio.exportador_extrato import ExportadorExtrato
from financeiro.dominio.extrato import Extrato
from financeiro.dominio.fechamento import Fechamento
from financeiro.composicao import montar_aplicacao

OPCOES = """
=== SISTEMA FINANCEIRO ===
1. Criar conta
2. Obter conta
3. Criar categoria
4. Editar limite de categoria
5. Registrar lançamento
6. Consultar lançamentos
7. Verificar limite de categoria
8. Fechar período
9. Importar extrato
10. Exportar extrato
0. Sair
"""


class Menu:
    """Menu de terminal: traduz o que a pessoa digita em chamadas aos casos de uso.

    `entrada` e `saida` chegam de fora, como qualquer outra dependência:
    nos testes, uma sessão roteirizada; no terminal, `input` e `print`.
    """

    def __init__(
        self,
        app: Aplicacao,
        entrada: Callable[[str], str] = input,
        saida: Callable[[str], None] = print,
    ) -> None:
        self._app = app
        self._entrada = entrada
        self._saida = saida
        self._categorias: dict[str, Categoria] = {}
        self._acoes: dict[str, Callable[[], None]] = {
            "1": self._criar_conta,
            "2": self._obter_conta,
            "3": self._criar_categoria,
            "4": self._editar_categoria,
            "5": self._registrar_lancamento,
            "6": self._consultar_lancamentos,
            "7": self._verificar_limite,
            "8": self._fechar_periodo,
            "9": self._importar_extrato,
            "10": self._exportar_extrato,
        }

    def executar(self) -> None:
        while True:
            self._saida(OPCOES)
            opcao = self._entrada("Opção: ").strip()
            if opcao == "0":
                self._saida("Até logo.")
                return
            acao = self._acoes.get(opcao)
            if acao is None:
                self._saida("Opção inválida.")
                continue
            self._executar_com_seguranca(acao)

    def _executar_com_seguranca(self, acao: Callable[[], None]) -> None:
        """Traduz as exceções do sistema para mensagens amigáveis no terminal."""
        try:
            acao()
        except ValueError as erro:
            self._saida(f"[Dados inválidos] {erro}")
        except KeyError as erro:
            self._saida(f"[Não encontrado] Registro inexistente: {erro}")
        except FileNotFoundError:
            self._saida("[Arquivo não encontrado] Verifique o caminho informado.")
        except Exception as erro:
            self._saida(f"[Erro na operação] Não foi possível concluir: {erro}")

    def _criar_conta(self) -> None:
        conta = Conta()
        self._app.gerenciar_conta.criar(conta)
        self._saida(f"Conta criada com sucesso! ID: {conta.id}")

    def _obter_conta(self) -> None:
        id_conta = int(self._entrada("ID da conta: ").strip())
        conta = self._app.gerenciar_conta.obter(id_conta)
        if conta is None:
            raise KeyError(f"Conta '{id_conta}'")
        self._saida(f"Conta: {conta.id} | Saldo atual: R$ {conta.saldo:.2f}")

    def _criar_categoria(self) -> None:
        tipo = self._entrada("Tipo (R = Receita / D = Despesa): ").strip().upper()
        nome = self._entrada("Nome da categoria: ").strip().upper()

        if not nome:
            raise ValueError("O nome da categoria não pode ser vazio.")

        if tipo == "R":
            self._categorias[nome] = CategoriaReceita(nome=nome)
        elif tipo == "D":
            gasto_max = int(self._entrada("Gasto máximo permitido: "))
            self._categorias[nome] = CategoriaDespesa(nome=nome, gasto_max=gasto_max)
        else:
            raise ValueError("Tipo inválido. Digite 'R' para Receita ou 'D' para Despesa.")

        self._saida(f"Categoria '{nome}' cadastrada na sessão.")

    def _editar_categoria(self) -> None:
        nome = self._entrada("Nome da categoria de despesa: ").strip().upper()
        categoria = self._categorias.get(nome)

        if categoria is None:
            raise KeyError(f"Categoria '{nome}'")
        if not isinstance(categoria, CategoriaDespesa):
            raise ValueError(f"A categoria '{nome}' é de receita e não possui limite.")

        novo_max = int(self._entrada("Novo gasto máximo: "))
        categoria.alterar_gasto_max(novo_max)
        self._saida(f"Limite da categoria '{nome}' atualizado para {categoria.gasto_max}.")

    def _registrar_lancamento(self) -> None:
        id_conta = int(self._entrada("ID da conta: ").strip())
        nome_cat = self._entrada("Nome da categoria: ").strip().upper()
        categoria = self._categorias.get(nome_cat)

        if categoria is None:
            raise KeyError(f"Categoria '{nome_cat}' (crie-a na opção 3 primeiro)")

        valor = float(self._entrada("Valor do lançamento: "))
        data = self._entrada("Data (AAAA-MM-DD): ").strip()

        if isinstance(categoria, CategoriaReceita):
            lancamento = Receita(categoria, valor, data)
        else:
            lancamento = Despesa(categoria, valor, data)

        self._app.registrar_lancamento.executar(id_conta=id_conta, lancamento=lancamento)
        self._saida("Lançamento registrado com sucesso.")

    def _consultar_lancamentos(self) -> None:
        lancamentos = self._app.consultar_lancamentos.listar_abertos()
        if not lancamentos:
            self._saida("Nenhum lançamento encontrado para esta conta.")
            return
        for lanc in lancamentos:
            self._saida(f" - {lanc.data} | {lanc.categoria.nome}: R$ {lanc.valor:.2f}")

    def _verificar_limite(self) -> None:
        nome_cat = self._entrada("Nome da categoria de despesa: ").strip().upper()
        categoria = self._categorias.get(nome_cat)

        if not isinstance(categoria, CategoriaDespesa):
            raise KeyError(f"Categoria de despesa '{nome_cat}'")

        estourou = self._app.verificar_limite_categoria.executar(categoria)
        total_lancamentos = self._app.consultar_lancamentos.calcular_total_por_categoria(categoria)
        status = "ESTOURADO" if estourou else "Dentro do limite"
        self._saida(f"Categoria '{categoria.nome}' (Limite: {categoria.gasto_max}) -> {status}")

    def _fechar_periodo(self) -> None:
        id_conta = int(self._entrada("ID da conta: ").strip())
        periodo = self._entrada("Período (AAAA-MM): ").strip()
        fechamento = self._app.fechar_periodo.executar(id_conta=id_conta, periodo=periodo)
        self._fechamentos = []
        self._fechamentos.append(fechamento)
        self._saida(
            f"Período {periodo} fechado | Saldo consolidado: R$ {fechamento.saldo_final_consolidado:.2f}"
        )

    def _importar_extrato(self) -> None:
        id_conta = int(self._entrada("ID da conta: ").strip())
        caminho = self._entrada("Caminho do arquivo de extrato: ").strip()
        self._app.importar_extrato.executar(id_conta=id_conta, caminho_arquivo=caminho, banco=OpcoesBanco.INTER)
        self._saida("Extrato importado com sucesso.")

    def _exportar_extrato(self) -> None:
        if not self._fechamentos:
            self._saida("[Aviso] Nenhum período foi fechado nesta sessão. Feche um período (opção 8) antes de exportar.")
            return

        data_inicio = self._entrada("Data inicial (AAAA-MM-DD): ").strip()
        data_fim = self._entrada("Data final (AAAA-MM-DD): ").strip()
        caminho = self._entrada("Nome/caminho do arquivo de destino: ").strip()

        extrato = Extrato(
            data_inicio=data_inicio,
            data_fim=data_fim,
            fechamentos_totais=self._fechamentos,
        )
        self._app.exportar_extrato.executar(extrato=extrato, nome_arquivo=caminho)
        self._saida(f"Extrato exportado para '{caminho}'.")