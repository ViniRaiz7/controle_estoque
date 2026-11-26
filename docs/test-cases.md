# Casos de teste — Estoque Fácil

Os resultados esperados abaixo foram definidos antes da execução. A coluna **resultado obtido/situação/evidência manual** deve ser preenchida depois de executar cada cenário na interface do navegador. Não registrar como aprovado um teste manual que não foi realizado.

| ID | Requisito | Objetivo e pré-condições | Dados de entrada | Procedimento | Resultado esperado | Resultado obtido / situação / evidência |
|---|---|---|---|---|---|---|
| CT-001 | RF-01 | Validar login com credenciais válidas; usuário inicial existente. | `admin` / `Admin@123` | Abrir login, informar usuário e senha e enviar. | Redirecionar para o painel e mostrar o usuário autenticado. | Pendente de execução manual. |
| CT-002 | RF-01 | Rejeitar senha inválida; estar na tela de login. | `admin` / `senha-incorreta` | Informar as credenciais e enviar. | Permanecer no login e mostrar mensagem de credenciais inválidas. | Pendente de execução manual. |
| CT-003 | RF-01 | Impedir acesso sem autenticação; sessão encerrada. | Acessar `/` diretamente. | Abrir a rota do painel sem fazer login. | Redirecionar para `/login`. | Pendente de execução manual. |
| CT-004 | RF-02 | Cadastrar produto válido; usuário autenticado. | Nome `Teclado USB`, SKU `TEC-001`, preço `79,90`, quantidade `10`, mínimo `2`. | Abrir Novo produto, preencher os campos e salvar. | Cadastrar e exibir o produto na listagem. | Pendente de execução manual. |
| CT-005 | RF-02 | Rejeitar SKU duplicado; produto `TEC-001` já cadastrado. | Novo produto com SKU `TEC-001`. | Tentar cadastrar outro produto com o mesmo SKU. | Rejeitar o cadastro e informar duplicidade; manter apenas o produto original. | Pendente de execução manual. |
| CT-006 | RF-02 | Rejeitar preço negativo. | Preço `-1,00`. | Preencher os demais campos corretamente e salvar. | Rejeitar o cadastro e informar que o preço deve ser maior ou igual a zero. | Pendente de execução manual. |
| CT-007 | RF-02 | Verificar valor-limite inferior do preço e do estoque. | Preço `0,00`, quantidade `0`, mínimo `0`. | Cadastrar produto com todos os valores no limite inferior permitido. | Aceitar o produto; mostrar estoque baixo quando quantidade for igual ao mínimo. | Pendente de execução manual. |
| CT-008 | RF-03 / RF-04 | Pesquisar e editar produto existente. | Pesquisar `TEC-001`; novo nome `Teclado Mecânico`. | Pesquisar pelo SKU, abrir edição, alterar nome e salvar. | Encontrar o produto e apresentar o novo nome após salvar. | Pendente de execução manual. |
| CT-009 | RF-05 | Excluir produto cadastrado. | Produto de teste. | Acionar Excluir e confirmar a ação. | Remover o produto da listagem; histórico associado também é removido. | Pendente de execução manual. |
| CT-010 | RF-06 | Verificar entrada de estoque. Saldo inicial 10. | Tipo `entrada`, quantidade `5`. | Registrar entrada no produto. | Atualizar saldo para 15 e registrar movimentação no histórico. | Pendente de execução manual. |
| CT-011 | RF-06 | Verificar saída no limite exato. Saldo inicial 10. | Tipo `saída`, quantidade `10`. | Registrar saída exatamente igual ao saldo disponível. | Aceitar a saída e deixar saldo 0, sem saldo negativo. | Pendente de execução manual. |
| CT-012 | RF-06 | Rejeitar saída acima do saldo. Saldo inicial 10. | Tipo `saída`, quantidade `11`. | Tentar registrar a saída. | Rejeitar a operação, manter saldo 10 e informar o motivo. | Pendente de execução manual. |
| CT-013 | RF-06 | Rejeitar quantidade zero em movimentação. | Tipo `entrada`, quantidade `0`. | Tentar registrar a entrada. | Rejeitar a movimentação e manter saldo inalterado. | Pendente de execução manual. |
| CT-014 | RF-06 | Consultar histórico de movimentações. | Produto com ao menos uma entrada registrada. | Abrir a opção Histórico. | Exibir tipo, quantidade e data/hora da movimentação. | Pendente de execução manual. |
| CT-015 | RNF-01 | Verificar apresentação em tela móvel. | Viewport 390 × 844 px. | Abrir o painel, localizar o último produto e abrir “Movimentar” em viewport móvel. | Conteúdo reorganizado sem perda de acesso aos campos e ações; o formulário deve permanecer acessível, inclusive no último produto. | Reteste visual aprovado no navegador integrado: formulário e botão “Registrar” visíveis no último produto; sem rolagem horizontal. Captura de tela ainda pendente. |
| CT-016 | RNF-02 | Verificar persistência após reinicialização. | Produto `PERS-001`. | Cadastrar produto, parar a aplicação e iniciar novamente com o mesmo banco; pesquisar o SKU. | Produto permanece disponível após reinício. | Pendente de execução manual. |

## Técnicas de teste aplicadas

**Particionamento de equivalência — preço:** classes válidas: número finito maior ou igual a zero e com até duas casas decimais (ex.: `0`, `10`, `10,50`); classes inválidas: valor negativo (ex.: `-1`), valor não numérico e valor com mais de duas casas (ex.: `10,999`). Um representante de cada classe permite verificar se a validação trata entradas equivalentes da mesma forma. Os testes automatizados cobrem essas classes.

**Análise de valor-limite — movimentação de saída:** considerando saldo disponível de 10 unidades, os valores relevantes são 9 (abaixo do limite), 10 (igual ao limite) e 11 (acima do limite). As duas primeiras quantidades devem ser aceitas; 11 deve ser rejeitada. O teste automatizado cobre a rejeição acima do saldo; a saída exatamente igual ao saldo está descrita para execução manual e pode ser incluída como teste automatizado adicional.

**Limite inferior de cadastro:** preço zero e quantidade zero são aceitos; valores negativos são rejeitados. Essa fronteira também é exercitada nos testes automatizados.

## Observação sobre a execução manual

A automação executa chamadas de teste no aplicativo por meio do cliente de testes do FastAPI. As capturas de tela do navegador e a verificação visual de responsividade ainda precisam ser produzidas pelo aluno, no computador em que o sistema for executado.
