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
