# Controle de aprovação e promoção W52 — 2026-12-09

## Correção aplicada

O promotor de candidatos ainda usava por padrão o catálogo legado de 22/11/2026. Isso poderia fazer uma aprovação futura apontar para arquivos diferentes dos quatro MP4s revisados da W52.

A correção no commit [145866d](https://github.com/metonalencar21/meton-tiktok-ia/commit/145866df1f37ebd0720ac6db86c312b4e79798d7):

- seleciona automaticamente o pacote semanal mais recente em `public/approvals/`;
- exige checksum SHA-256 de cada MP4;
- recalcula o checksum antes da promoção;
- bloqueia qualquer arquivo alterado após a revisão;
- mantém a promoção separada do agendamento e da publicação.

## Pacote W52

Foi criado [public/approvals/2026-W52.json](https://github.com/metonalencar21/meton-tiktok-ia/blob/main/public/approvals/2026-W52.json), ligado aos quatro arquivos exatos por checksum. O pacote registra a auditoria audiovisual, mas permanece:

- `status=awaiting_explicit_user_approval`;
- `approved=false`;
- `approval.user_approved=false`;
- quatro vídeos com `approved=false`.

O teste negativo confirmou o bloqueio `Sem aprovação explícita do formato` com código de saída 2.

## Verificação automática

O workflow [48294187782](https://github.com/metonalencar21/meton-tiktok-ia/actions/runs/48294187782) passou todos os self-tests. O resultado significa apenas que as barreiras estão funcionando; não representa aprovação, agendamento ou publicação.

## Metricool

Em 09/12/2026, a consulta do brandId 7349860 entre 09/12/2026 e 09/01/2027 retornou agenda vazia. Nenhuma duplicata foi criada e nenhum post foi enviado.

## Próximo gate

Depois de uma aprovação explícita dos quatro MP4s completos, o pacote deve registrar a data dessa aprovação e os quatro sinais individuais. Só então pode ser promovido para `public/release-candidates/`, receber datas futuras e passar novamente pelo gate técnico antes de qualquer chamada ao Metricool.
