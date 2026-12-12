# Integridade do pacote de revisão W52 — 12/12/2026

Foi adicionada uma validação automática entre o catálogo `review.json`, o
pacote `public/approvals/2026-W52.json`, a página HTML, o guia Markdown e os
quatro MP4s reais.

O teste bloqueia:

- mídia, título, ID ou checksum divergente;
- MP4 ausente, pequeno ou alterado depois da revisão;
- preview ausente;
- link de revisão sem correspondência com a mídia aprovada;
- estado individual aprovado sem aprovação global explícita;
- pacote pendente que declare candidato, agendamento ou publicação.

Os links Markdown agora apontam diretamente para os MP4s completos, evitando a
página intermediária de arquivo binário do GitHub. O pacote continua com
`approved=false`, `scheduled=false` e `published=false`. Esta validação não
aprova o formato e não agenda conteúdo.

## Evidências executadas

- Commit: `c5ffc589790994fdc260dc0e381466894d65abd7`.
- GitHub Actions: `48972058567`, concluído com sucesso em 12/12/2026.
- Quatro MP4s, quatro previews e quatro checksums conferidos sem divergência.
- Ensaio técnico e preflight de quatro posts passaram sem criar candidatos.
- Metricool consultado em 12/12/2026: perfil `metonalencar`, fuso
  `America/Fortaleza` e nenhum post futuro até 12/01/2027.
