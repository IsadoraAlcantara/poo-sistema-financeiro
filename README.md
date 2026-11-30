# Sistema Financeiro - Decisões de Projeto

### 1. No Fechamento, os lançamentos originais foram copiados ou referenciados? Por quê?

**Resposta:**  
Os lançamentos foram copiados para manter a integridade dos dados. Quando os lançamentos são limpados da classe Conta os dados não são perdidos. O fechamento atua como o histórico de um período.

---

### 2. Conciliacao virou uma classe própria ou um método de Fechamento? Por quê?

**Resposta:**  
A Conciliacao foi implementada como uma classe própria, pois dessa maneira conciliacao pode atuar de forma independente de fechamento, podendo ser reutilizado em outros momentos para confeir se os dados informados conferem com a realidade.

---

### 3. O que acontece quando não há lançamentos no período, ou quando a conciliação não bate?

**Resposta:**

#### Cenário 1: Sem lançamentos no período

Caso a busca por intervalo de datas não encontre nenhum fechamento correspondente, o extrato é gerado com valores zerados. O sistema foi desenvolvido dessa maneira para que, se o usuário não realizar nenhum lançamento em determinado período, não haja lacunas no histórico.

#### Cenário 2: Conciliação com divergência
* **Na classe Conciliacao:** Ao identificar diferença entre os totais, a classe interrompe a execução do código e gera um erro.
* **No classe Extrato:** O extrato verifica se existe pendências e retorna True ou False, sinalizando a existência de divergências entre os totais sem parar a execução.

---

### 4. Uma Aplicacao guarda a estratégia como atributo, ou ela é passada como parâmetro na hora de calcular o rendimento?

**Resposta:**  
A aplicação guarda a estratégia como atributo, pois a estratégia é algo intrínseco de uma aplicação. Apenas faz sentido uma aplicação financeira existir se ela possuir uma estratégia vinculada.

---

### 5. As interfaces são separadas ou são mesmo conceito com nomes diferentes?

**Resposta:**  
As interfaces criadas para aplicações financeiras possuem a mesma estratégia, pois conceitualmente executam as mesmas funcionalidades.

---

### 6. Qual método foi selecionado?

**Resposta:**  

#### Leitor: Simple Factory

Foi escolhido o método simple factory porque a única informação que diferencia um leitor do outro era o formato, não existindo uma hierarquia de classes criadoras, apenas um método central responsável por fabricar a estratégia de leitura correta. Dessa forma, podendo ser resolvido com ifs.

#### Importador: Simple Factory

Para escolher de qual banco um arquivo foi importado, foi utilizado simple factory, já que apenas um dado diferencia o banco de origem.

#### Exportador: Factory Method

Foi decidido a utilização de factory method, pois cada tipo de exportação possui uma família própria de documentos com comportamentos e estrutura de dados distintos.

---

### 7. Nos seus serviços, o que é injetado e o que ainda é criado internamente? Por quê?

**Resposta:**  

#### Injetado: 

A classe ServicoImportacao recebe o CriadorImportador via Injeção de Dependência no construtor. Da mesma forma, o CriadorImportador recebe o Leitor, e o ImportadorBanco recebe a sua dependência de leitura. Essas dependências representam serviços com comportamento de negócio e infraestrutura. Injetá-los é fundamental para manter o baixo acoplamento, permitir a manutenção de código.

#### Criado internamente:
As classes Extrato, Fechamento, Receita, Despesa e ExtratoBrutoDTO são instanciados diretamente dentro do fluxo de execução. Esses objetos são entidades de domínio e não serviços. Eles representam o estado da aplicação. Tentar injetar entidades de domínio via construtor inflaria a arquitetura sem benefício prático.

---

### 8. Onde está sua raiz de composição?
A raiz de composição se encontra no arquivo servico_importacao

---

### 9. Que colaborador você conseguiria substituir hoje sem editar nenhum serviço?
É possível substituir o Leitor e o ExportadorExtrato, já que o ServicoImportacao e os importadores dependem apenas de interfaces abstratas. Caso sejam adicionadas novas classes a interface Leitor ou ExportadorExtrato, o ServicoImportacao funcionará sem necessidade de alterar código já testado.

---

### 10. Que consultas o seu repositório oferece além de obter e listar? Por que elas fazem parte do contrato?
O repositório oferece as operações: adicionar, atualizar, obter e listar, elas fazem parte do contrato para garantir que todas as implementações de persistência usem esses métodos.

---

### 11. O que você decidiu não persistir nesta etapa e por quê?

Nesta etapa, optou-se por não persistir em tabelas próprias do banco de dados:
* **Histórico de extratos:** São projeções temporárias calculadas sob demanda a partir dos lançamentos e fechamentos já persistidos. Persistir o relatório duplicaria dados derivados e criaria risco de inconsistência caso um lançamento fosse corrigido.
* **Categoria com tabela relacional própria:** As categorias CategoriaDespesa e CategoriaReceita, com nome, tipo e gasto_max são persistidas diretamente como atributos junto ao registro do lançamento. Como o foco desta etapa é validar o fluxo principal de contas, lançamentos e fechamento de período, manter a categoria embutida simplifica o esquema SQLite sem perder nenhuma regra de validação de limite de gastos.

---

### 12. Houve algum teste que passava em memória e falhou no SQLite? O que isso revelou?

Sim. Nos testes parametrizados entre Memoria e SQLite, surgiram diferenças que mostraram a existência de acoplamento no código:
* **Identidade e atribuição de ID:** Em memória, o objeto Conta ou Lancamento passado para adicionar() era a própria referência alterada ou mantida na lista. Já no SQLite, o registro é reconstruído em uma nova instância Python ao ser lido com obter() ou listar(). Isso exigiu padronizar a atribuição de ID (atribuir_id) e garantir que entidades reconstruídas do banco mantivessem o mesmo id e estado.
* **Comparação de objeto e reconstrução de tipos:** Em memória, i.categoria == categoria comparava objetos que existiam apenas em memória retornando true na validação; no SQLite, ao reconstruir Despesa ou Receita, a comparação falharia por identidade de referência, pois eram considerandos objetos distintos. Dessa forma, foi necessário fazer a comparação usando os atributos da categoria (nome, gasto_max).

---

### 13. Quantas violações de dependência seu teste de arquitetura encontrou na primeira vez? Como você as resolveu?

O teste automatizado de arquitetura (`test_arquitetura.py`, via `ast`) identificou **2 violações** de dependência cruzando camadas de dentro para fora:

1. **`dominio` importando `infraestrutura` (`importador_banco.py` → `infraestrutura.leitor`):**
   * *Problema:* A classe abstrata `ImportadorBanco` (no domínio) importava `Leitor` e `OpcoesFormatoExtrato` diretamente da pasta `infraestrutura`, além de manter classes concretas de leitura/parsers (`FormatoCSV`, `FormatoJSON`, `FormatoOFX`) e bancos específicos (`ImportadorBancoInter`) dentro do domínio.
   * *Solução:* Criamos a interface abstrata `Leitor(ABC)` e o enum `OpcoesFormatoExtrato` dentro de `financeiro/dominio/leitor.py` (na camada de quem usa) e movemos a implementação concreta (`LeitorArquivo`), os parsers de formato e os importadores específicos de cada banco para `financeiro/infraestrutura/`.

2. **`aplicacao` importando `infraestrutura` (`importar_extrato.py` → `infraestrutura.criador_importador`):**
   * *Problema:* O caso de uso `ImportarExtrato` (na aplicação) importava `CriadorImportador` e `OpcoesBanco` diretamente de `financeiro/infraestrutura/criador_importador.py`.
   * *Solução:* Extraímos o contrato abstrato `CriadorImportador(ABC)` e `OpcoesBanco` para `financeiro/dominio/criador_importador.py` e mantivemos a fábrica concreta `CriadorImportadorBancos` em `financeiro/infraestrutura/criador_importador.py`, passando a instância concreta apenas na raiz de composição (`composicao.py`).

---
### 14. Se amanhã você quisesse trocar o SQLite por um ORM, quais arquivos mudariam? Quais não?

Graças à inversão de dependência e à raiz de composição, a troca ficaria isolada na borda externa do sistema:

* **Quais arquivos mudariam (apenas Infraestrutura e Composição):**
  * **Novos arquivos em `financeiro/infraestrutura/`:** Criação dos modelos/mapeamentos do ORM e das novas implementações concretas `RepositorioContaORM` e `RepositorioLancamentoORM` (implementando os contratos `RepositorioConta` e `RepositorioLancamento`), além da configuração de sessão/engine substituindo `esquema_sqlite.py`.
  * **`financeiro/composicao.py`:** Atualização da função `montar_aplicacao()` para aceitar a opção `armazenamento == "orm"` e instanciar os novos repositórios ORM.
  * **`tests/test_composicao.py` (e testes de repositório):** Inclusão do novo parâmetro `"orm"` na fixture parametrizada.

* **Quais arquivos permaneceriam iguais:**
  * **Toda a camada `financeiro/dominio/`:** Entidades (`Conta`, `Lancamento`, `Receita`, `Despesa`, `Fechamento`, `Categoria`), regras de negócio, exceções (`ContaNaoEncontradaError`) e contratos (`RepositorioConta`, `RepositorioLancamento`).
  * **Toda a camada `financeiro/aplicacao/`:** Todos os casos de uso (`RegistrarLancamento`, `ConsultarLancamentos`, `VerificarLimiteCategoria`, `GerenciarConta`, `FecharPeriodo`, `ImportarExtrato`, `ExportarExtratoCasoDeUso`).
  * **Todos os testes unitários de `tests/dominio/` e `tests/aplicacao/`.**
