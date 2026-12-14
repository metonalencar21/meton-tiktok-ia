# Datas futuras com horários preservados — 14/12/2026

O planejamento W52 agora calcula datas no fuso `America/Fortaleza` sem chamar
o Metricool. Os horários oficiais permanecem:

1. terça-feira, 18h;
2. quinta-feira, 10h;
3. sábado, 10h;
4. domingo, 18h.

Enquanto houver margem, o ensaio usa 22, 24, 26 e 27/12/2026. Se a aprovação
chegar tarde demais para a primeira data, o conjunto inteiro avança sete dias,
sem mudar dias da semana, horários, ordem ou quantidade.

O resultado do script é `planned_not_scheduled`. Aprovação explícita,
verificação de duplicatas/cota e confirmação individual dos retornos do
Metricool continuam obrigatórias antes de qualquer publicação.

## Evidências executadas

- Commit: `f301c48fe28f7da4cdf483b1abf3a69858e94865`.
- GitHub Actions: `49281858344`, concluído com sucesso em 14/12/2026.
- Testes confirmaram os horários 18h/10h/10h/18h e o avanço semanal integral
  quando a primeira data perde a margem segura.
- Metricool consultado em 14/12/2026: perfil `metonalencar`, fuso
  `America/Fortaleza` e nenhum post futuro até 14/01/2027.
