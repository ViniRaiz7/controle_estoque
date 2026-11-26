# CT-015 — Defeito de responsividade, correção e reteste

## Defeito observado

O registro enviado no pacote corrigido informa que, em uma tela estreita, o controle “Movimentar” do último produto podia ficar cortado na parte inferior, impedindo o acesso ao formulário.

## Causa e correção

Em telas móveis, `.movement-form` era posicionado de forma absoluta dentro da área de ações, enquanto `.panel` mantinha `overflow: hidden`. O formulário podia ultrapassar e ser recortado pelos limites do painel.

A correção responsiva em `app/static/style.css` permite que o painel ultrapasse seus limites, faz o controle de movimentação ocupar a largura disponível e coloca o formulário no fluxo normal da página.

## Reteste

O reteste visual foi realizado no navegador integrado em viewport de 390 × 844 px. O formulário “Movimentar” foi aberto no último produto; os campos e o botão “Registrar” ficaram visíveis, e não houve rolagem horizontal. O CT-015 está aprovado no reteste. A captura de tela para anexar como evidência ainda está pendente.
