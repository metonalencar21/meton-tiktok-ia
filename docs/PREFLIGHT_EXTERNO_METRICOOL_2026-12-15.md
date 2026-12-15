# Preflight externo do Metricool — 15/12/2026

Foi adicionada a última barreira anterior ao envio dos quatro posts. Ela exige
uma evidência consultada há no máximo 30 minutos contendo:

- brandId 7349860, perfil `@metonalencar` e fuso `America/Fortaleza`;
- lista completa de posts futuros para bloquear horário, mídia ou legenda
  duplicados;
- confirmação verificável do plano gratuito e de pelo menos quatro espaços
  restantes.

O conector disponível confirma perfil, fuso e agenda vazia, mas não expõe uma
consulta específica de cota/plano. Por isso, o sistema não transforma ausência
de posts em prova de cota e não inventa disponibilidade. Essa evidência será
obrigatória imediatamente antes do primeiro envio.

O script não chama o Metricool, não agenda e não publica. Cada retorno real de
agendamento continuará exigindo confirmação individual.

## Evidências executadas

- Commit: `b81e786c5470ac03c44ddcb0ba378152b017c582`.
- GitHub Actions: `49535764306`, concluído com sucesso em 15/12/2026.
- Self-test bloqueou duplicata e cota inferior a quatro.
- Consulta real em 15/12/2026: perfil e fuso corretos, agenda vazia até
  15/01/2027; cota não declarada pelo conector e, portanto, não presumida.
