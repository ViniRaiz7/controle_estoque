# Testes automatizados e resultados

## Ferramenta

- Framework da aplicação: FastAPI.
- Framework de testes: pytest.
- Cliente HTTP de testes: TestClient do Starlette/FastAPI.
- Banco dos testes: arquivo SQLite temporário, isolado do banco de demonstração.

## Execução

Com as dependências instaladas, na raiz do projeto:

```bash
python -m pytest -v
```

## Resultado executado neste pacote

A suíte contém **19 testes automatizados**. Na execução registrada após a alteração da regra de preço, todos passaram: **19 passed**. A saída original está em `docs/evidence_regression.txt`.

A suíte cobre autenticação, bloqueio de acesso sem login, cadastro válido, preço/estoque nos limites inferiores, preço negativo, precisão monetária, SKU duplicado, quantidade fracionária, edição, exclusão, entrada, saída, rejeição de saída superior ao estoque, quantidade zero, pesquisa, histórico, persistência do banco e entrega da folha de estilos responsiva.

## Alteração, reteste e regressão

Foi identificada uma lacuna de validação: a implementação inicial aceitava preços com mais de duas casas decimais, embora a regra monetária definida para o sistema devesse limitar o valor a centavos.

- **Antes:** foi executado o teste `test_create_product_rejects_price_with_more_than_two_decimal_places` e ele falhou, pois o endpoint aceitou `10.999` (resposta HTTP 200), quando o esperado era rejeição (HTTP 400). A saída real está em `docs/evidence_before.txt`.
- **Alteração:** a validação de preço passou a rejeitar valores com mais de duas casas decimais. A regra foi registrada em RB-03 e RF-02.
- **Reteste:** o mesmo teste foi executado novamente e passou (1 passed). Evidência: `docs/evidence_after.txt`.
- **Regressão:** a suíte completa foi executada após a alteração. Todos os 19 testes passaram. Evidência: `docs/evidence_regression.txt`.

## Limitações

Os testes automatizados não geram capturas da interface no navegador. Ainda é necessário executar os casos manuais relevantes, verificar a responsividade visual e guardar capturas reais para anexar ao relatório.
