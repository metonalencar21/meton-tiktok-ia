# Handoff seguro para Metricool — 2026-12-10

## Implementação

O commit [d9a8879](https://github.com/metonalencar21/meton-tiktok-ia/commit/d9a887923b4fb0653fd3443c7d1f0d8198ba8212) adicionou `scripts/build_metricool_handoff.py`.

O gerador só aceita um manifesto que já passou pelo gate v2 e contém aprovação explícita dos quatro vídeos. Depois disso, ele prepara — sem enviar — um contrato com:

- brandId 7349860 e perfil `@metonalencar`;
- fuso `America/Fortaleza`;
- quatro mídias distintas ligadas aos checksums aprovados;
- quatro datas herdadas do manifesto validado;
- quatro legendas originais derivadas das respectivas pautas;
- `provider=tiktok`, `autoPublish=true` e `draft=false`;
- `tiktokData.isAigc=true` e `privacyLevel=PUBLIC_TO_EVERYONE`.

O script não chama o Metricool, não agenda e não publica. O arquivo só pode ser criado depois da aprovação e da promoção segura para `public/release-candidates/`.

## Testes

- Self-test do gerador: manifesto aprovado gera quatro entradas únicas; manifesto não aprovado é bloqueado.
- Self-test do validador: ausência de rótulo nativo de IA e mídia trocada são bloqueadas.
- Workflow: [48541775259](https://github.com/metonalencar21/meton-tiktok-ia/actions/runs/48541775259) — sucesso.

Esse sucesso valida as barreiras e não representa aprovação ou publicação.

## Estado externo em 10/12/2026

A consulta do Metricool confirmou o TikTok `metonalencar`, fuso `America/Fortaleza` e nenhuma postagem futura entre 10/12/2026 e 10/01/2027. Nenhuma chamada de criação foi feita.
