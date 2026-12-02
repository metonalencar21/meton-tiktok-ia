# Rotação de pautas híbridas — 02/12/2026

O banco local contém 24 pautas. Doze IDs já aparecem nos vídeos legados das
semanas W42, W43 e W44; restam doze pautas inéditas, suficientes para três
semanas de quatro episódios sem repetição.

Foi criado o planejador scripts/plan_hybrid_week.py. Ele:

- exclui automaticamente qualquer ID já presente em public/videos;
- escolhe quatro pautas inéditas por semana, de forma determinística;
- divide cada pauta em dez cenas: gancho, oito demonstrações/consequências e
  encerramento;
- exige três mudanças visuais por cena, com intervalo máximo declarado de
  3,5 segundos;
- bloqueia NEXO, slides, personagem geométrica e Blender Workbench;
- mantém approved=false, scheduled=false e published=false;
- interrompe com erro quando as doze pautas inéditas acabarem, em vez de repetir.

Para 2026-W49, as próximas pautas planejáveis são voz clonada, privacidade em
fotos, aplicativos falsos e organização de arquivos. O planejamento não
renderiza MP4s, não reativa cron e não chama o Metricool. A aprovação dos quatro
pilotos atuais continua sendo requisito para qualquer publicação.
