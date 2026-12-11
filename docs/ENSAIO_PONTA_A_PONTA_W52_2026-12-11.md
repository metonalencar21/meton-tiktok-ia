# Ensaio ponta a ponta W52 — 11/12/2026

## Objetivo

Provar que os quatro MP4s W52 revisados atravessam o gate técnico e geram um
contrato Metricool válido sem alterar a aprovação real, sem criar candidatos de
publicação e sem agendar posts.

## Proteções

- `public/approvals/2026-W52.json` precisa continuar com `approved=false` e
  `user_approved=false`.
- A aprovação simulada existe somente em memória durante o teste.
- O ensaio falha se criar `public/release-candidates/semana-atual.json`.
- Os checksums dos quatro MP4s são validados contra o pacote W52.
- IDs de origem como `2026-W52-*` são normalizados para `2026-w52-*`, formato
  aceito pelo gate, mantendo `source_id` para rastreabilidade.
- O gate examina H.264/AAC, 9:16, 30 fps, duração e movimento real.
- O handoff exige TikTok público, `autoPublish=true`, `draft=false` e
  `tiktokData.isAigc=true` para cada vídeo.

## Horários preservados para o ensaio

1. 22/12/2026 às 18h
2. 24/12/2026 às 10h
3. 26/12/2026 às 10h
4. 27/12/2026 às 18h

Esses horários não foram enviados ao Metricool. Depois da aprovação explícita,
datas ainda precisam estar futuras, sem duplicatas e dentro da cota disponível.

## Execução

```bash
python scripts/rehearse_w52_release.py
```

O resultado esperado é `passed_not_approved_not_scheduled`. Passar no ensaio
não equivale a aprovação visual do usuário e não é publicação no TikTok.

## Evidência executada

- Implementação: commit `eeb469377f9d830a34eab52f1b40a82e3fc15130`.
- Correção da ordem de instalação do FFmpeg: commit
  `f853bf2cb87732660e12271d987b5470d9becdc3`.
- GitHub Actions `48779580317`: concluído com sucesso em 11/12/2026.
- Os quatro relatórios técnicos confirmaram 720×1280, H.264/AAC, 30 fps,
  durações de 88,9 a 94,2 s e maior trecho quase estático de 2,0 a 2,5 s.
- Preflight Metricool simulado: quatro posts íntegros; nenhum envio realizado.
- Consulta externa em 11/12/2026: nenhuma postagem futura no Metricool entre
  11/12/2026 e 11/01/2027; perfil `metonalencar` e fuso
  `America/Fortaleza` confirmados.
