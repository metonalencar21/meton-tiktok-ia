# Integridade das mídias aprovadas — 29/11/2026

## Objetivo

Evitar que um MP4 ou sua evidência visual sejam trocados entre a revisão, a
execução do gate e o envio ao Metricool.

## Implementação

O preparador agora grava SHA-256 de cada MP4 promovido e de cada folha de
contato. O gate foi atualizado para a versão 2 e recalcula os hashes antes de
aceitar um candidato.

Se qualquer byte mudar depois da aprovação, o gate termina em `BLOQUEADO` com a
indicação de que o MP4 ou a folha de contato foi alterado. Manifestos antigos da
versão 1 também deixam de ser aceitos.

O self-test cobre o caminho positivo com quatro candidatos íntegros e confirma
que uma alteração posterior em um MP4 é recusada.

## Estado do projeto

Em 29/11/2026, o catálogo continua `approved=false`, `scheduled=false` e
`published=false`. Não existe `public/release-candidates/semana-atual.json` e o
Metricool não possui posts futuros entre 29/11 e 29/12 para o brandId `7349860`.

Nenhuma mídia foi promovida, agendada ou publicada nesta alteração.
