# Declaração de uso de Inteligência Artificial — rascunho para revisão

**Ferramenta utilizada:** ChatGPT, modelo GPT-6.

**Finalidade:** apoio à definição inicial do escopo do sistema de controle de estoque, organização da estrutura do projeto, elaboração de requisitos, regras de negócio, casos de teste, implementação inicial de testes automatizados e revisão da documentação.

**Principais prompts utilizados:**

1. “Faça o projeto” — solicitação para desenvolver um projeto funcional de controle de estoque como proposta para a atividade de Engenharia de Requisitos, Testes e Qualidade de Software.
2. “Monte um sistema de controle de estoque com cadastro, edição, exclusão, movimentação de produtos e testes automatizados.” — orientação de escopo usada no desenvolvimento do sistema.
3. “Crie pelo menos oito testes automatizados cobrindo sucesso, entradas inválidas, valores-limite e regras de negócio.” — orientação para a suíte de testes.

**Aproveitamento das respostas:** a estrutura de aplicação, regras de validação, requisitos e testes foram usados como ponto de partida. O conjunto de testes foi executado no ambiente de desenvolvimento; uma falha na validação de casas decimais foi observada, corrigida e retestada. A documentação deverá ser revisada para refletir o que o aluno executar e compreender.

**Verificação:** os testes automatizados foram executados com pytest. Na execução registrada após a alteração, 19 testes passaram. As saídas de execução foram preservadas na pasta `docs`. Os casos manuais, a verificação visual em navegador e as capturas de tela ainda precisam ser realizados pelo aluno.

**Responsabilidade:** o aluno deve revisar, compreender e adaptar o conteúdo, conferir sua compatibilidade com o projeto aceito pelo professor e registrar somente atividades e resultados realmente realizados. Este sistema foi criado como nova proposta e não deve ser declarado como projeto anteriormente desenvolvido na disciplina de Tópicos Integradores.
