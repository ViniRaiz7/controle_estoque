# Requisitos selecionados — Estoque Fácil

**Escopo:** sistema web de controle de estoque. Os identificadores abaixo foram definidos para esta implementação e devem ser comparados com o Documento de Requisitos de Software de Tópicos Integradores. Não devem ser apresentados como identificadores de um documento anterior sem essa conferência.

## Requisitos funcionais

| ID | Requisito funcional | Regra de negócio | Critério de aceite |
|---|---|---|---|
| RF-01 | O sistema deve permitir autenticação e encerramento de sessão. | RB-01: apenas usuário autenticado acessa o painel e as operações de produto. | Com credenciais válidas, o usuário acessa o painel; com senha inválida, recebe mensagem de erro; após sair, as páginas protegidas redirecionam para login. |
| RF-02 | O sistema deve cadastrar produtos. | RB-02: nome obrigatório (até 100 caracteres), SKU obrigatório e único (até 30 caracteres), categoria até 60 caracteres, preço não negativo com até duas casas decimais, quantidade e estoque mínimo inteiros não negativos. | Um produto válido é gravado no banco; dados inválidos ou SKU repetido são rejeitados e informados ao usuário. |
| RF-03 | O sistema deve listar e pesquisar produtos por nome ou SKU. | RB-03: a pesquisa não diferencia maiúsculas e minúsculas no SKU armazenado em letras maiúsculas. | A listagem exibe produtos cadastrados; uma pesquisa por nome ou SKU retorna somente os itens correspondentes. |
| RF-04 | O sistema deve permitir editar os dados de um produto cadastrado. | RB-04: a edição deve respeitar as mesmas validações do cadastro e não pode duplicar o SKU de outro produto. | Após salvar dados válidos, a listagem apresenta os dados atualizados; dados inválidos não são gravados. |
| RF-05 | O sistema deve permitir excluir um produto. | RB-05: a exclusão remove o produto e seu histórico de movimentações associado. | Após confirmar a exclusão, o produto deixa de aparecer na listagem e não pode ser consultado pelo identificador excluído. |
| RF-06 | O sistema deve registrar entradas e saídas de estoque e apresentar o histórico. | RB-06: movimentação deve ser inteira e maior que zero; saída não pode exceder o saldo atual. RB-07: estoque é considerado baixo quando quantidade é menor ou igual ao estoque mínimo. | Entrada aumenta o saldo; saída permitida reduz o saldo; saída superior ao saldo ou quantidade zero é rejeitada; a movimentação aceita aparece no histórico. |

## Requisitos não funcionais

| ID | Requisito não funcional | Verificação proposta | Critério de aceite |
|---|---|---|---|
| RNF-01 | A interface deve se adaptar a telas de desktop e celular. | Abrir o sistema em navegador com viewport amplo e estreito e verificar navegação, formulários, indicadores e tabela. A folha CSS contém regra responsiva para largura de até 760 px. | Não deve haver rolagem horizontal da página inteira nem controles essenciais inacessíveis na largura móvel testada. Registrar evidências com capturas de tela reais. |
| RNF-02 | Os dados cadastrados devem permanecer disponíveis após reiniciar a aplicação. | Cadastrar produto, encerrar e iniciar uma nova instância apontando para o mesmo arquivo SQLite e pesquisar o produto. | O produto deve continuar armazenado após reiniciar a aplicação. Há teste automatizado para essa condição. |

## Regras de negócio consolidadas

- RB-01: operações do painel exigem sessão autenticada.
- RB-02: SKU é obrigatório e único; é armazenado em letras maiúsculas.
- RB-03: preço deve ser numérico, finito, maior ou igual a zero e possuir no máximo duas casas decimais.
- RB-04: quantidade e estoque mínimo devem ser números inteiros maiores ou iguais a zero.
- RB-05: quantidade de uma movimentação deve ser um número inteiro maior que zero.
- RB-06: uma saída não pode superar o estoque disponível.
- RB-07: quantidade menor ou igual ao estoque mínimo recebe situação “Estoque baixo”.
- RB-08: cada entrada ou saída aceita gera registro no histórico do produto.

## Nota de rastreabilidade

Os requisitos acima descrevem o sistema que foi implementado neste pacote. Para a entrega acadêmica, confirme com o professor a aceitação deste projeto e ajuste os identificadores caso exista um Documento de Requisitos de Software oficial a ser utilizado.
