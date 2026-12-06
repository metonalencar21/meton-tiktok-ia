# Auditoria da segunda semana híbrida W50 — 2026-12-06

## Objetivo

Provar que a rotina consegue selecionar um novo plano semanal e produzir quatro episódios diferentes sem repetir as pautas W49, sem publicar e sem usar créditos pagos.

- Plano: `public/planning/2026-W50.json`
- Workflow: [47649324830](https://github.com/metonalencar21/meton-tiktok-ia/actions/runs/47649324830)
- Mídias: [commit 3884086b](https://github.com/metonalencar21/meton-tiktok-ia/commit/3884086b33a332677707e6d55ae078631837f460)
- Revisão única: [REVIEW.md](https://github.com/metonalencar21/meton-tiktok-ia/blob/main/public/planned-videos/2026-W50/REVIEW.md)

## Quatro pautas inéditas

| Episódio | Duração | Maior trecho quase estático | Áudio |
|---|---:|---:|---|
| Comprovante de Pix não é pagamento | 64,4 s | 2,5 s | -19,3 LUFS; pico -3,6 dBFS |
| O falso suporte quer controlar sua tela | 66,8 s | 2,5 s | -19,3 LUFS; pico -2,7 dBFS |
| Perdeu o celular? Aja nesta ordem | 64,3 s | 2,5 s | -19,1 LUFS; pico -2,9 dBFS |
| Seu link da nuvem pode estar público | 65,1 s | 2,5 s | -19,3 LUFS; pico -3,5 dBFS |

Todos são 720x1280, H.264/AAC e 30 fps, com dez cenas e 30 blocos visuais.

## Revisão visual

Foram inspecionadas as quatro folhas de contato ampliadas, com amostragem a cada dois segundos. As interfaces observadas correspondem às pautas: extrato/comprovante Pix, controle remoto, localização/bloqueio do celular e permissões de link na nuvem. A apresentadora CGI oficial aparece nos momentos-chave. Não foram vistos robô NEXO, personagem geométrica ou slides narrados.

Os episódios permanecem CGI 2.5D, sem rig articulado e sem lip-sync. A repetição dentro de cada interface ainda existe, embora haja mudança de estado e cortes em até 2,5 segundos.

## Prova da rotina recorrente

O workflow deixou de depender da pasta W49. Em execução por `push`, ele identifica o plano semanal alterado; em execução manual, aceita o plano informado. A saída, o catálogo e o pacote de revisão passam a usar a semana selecionada.

Isto comprova duas semanas distintas geradas pelo mesmo motor (W49 e W50), mas não equivale a aprovação editorial nem a autorização para publicação.

## Estado e Metricool

- `approved=false`
- `scheduled=false`
- `published=false`
- `release_candidate=false`
- nenhum agendamento futuro encontrado no Metricool entre 06/12/2026 e 06/01/2027

O próximo gate continua sendo a aprovação explícita dos vídeos completos. Nenhum post foi criado ou alterado.
