# Preflight do Metricool — 30/11/2026

Foi acrescentada uma barreira entre o gate audiovisual e o envio real ao
Metricool. Ela não agenda nem publica.

O script `scripts/validate_metricool_handoff.py` só aceita um handoff quando:

- os quatro vídeos pertencem ao manifesto aprovado pelo gate v2;
- arquivo e SHA-256 de cada MP4 continuam idênticos;
- marca `7349860`, perfil `@metonalencar` e fuso `America/Fortaleza` conferem;
- datas, IDs, arquivos e legendas não são duplicados;
- cada post solicita TikTok público, `autoPublish=true`, `draft=false` e
  `tiktokData.isAigc=true`.

O contrato é uma evidência interna de preflight, não uma simulação de resposta
da API. Depois dele ainda é obrigatório consultar agenda/cota, enviar um post por
vez e confirmar os quatro IDs devolvidos pelo Metricool.

## Estado observado

Em 30/11/2026 o catálogo continuava com `approved=false`, não existia a pasta
`public/release-candidates/` e a consulta de posts futuros da marca retornou uma
lista vazia. Portanto nenhum vídeo foi agendado ou publicado nesta execução.
