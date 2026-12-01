# Auditoria dos híbridos — 01/12/2026

## Alterações verificadas

- O rodapé ambíguo de Senhas foi substituído por **“UMA SENHA DIFERENTE POR
  CONTA”**.
- Cada plano-chave da apresentadora passou a alternar três keyframes CGI
  coerentes durante a fala, em vez de depender de uma única imagem com zoom.
- Os quatro renders foram reunidos no workflow hibridos-semana.yml, que produz
  em série e grava um único commit. Os workflows individuais ficaram restritos
  a diagnóstico manual.
- O workflow consolidado 46648357271 concluiu com sucesso e gerou o commit de
  mídia ab15c263ae0b79821a2756c7058fa89d47c5cef4.

## Inspeção dos MP4s reais

| Episódio | Duração | Movimento quase estático | Maior trecho quase estático | Áudio |
|---|---:|---:|---:|---:|
| Pix urgente | 90,0 s | 21,8% | 3,0 s | −19,4 LUFS / pico −3,0 dBFS |
| Senhas | 90,6 s | 5,0% | 2,0 s | −19,5 LUFS / pico −3,7 dBFS |
| Permissões | 93,8 s | 10,2% | 1,0 s | −19,3 LUFS / pico −3,4 dBFS |
| Backup | 91,1 s | 8,8% | 2,0 s | −19,3 LUFS / pico −3,2 dBFS |

Todos foram confirmados em 720×1280, H.264/AAC e 30 fps. As folhas de contato
foram extraídas dos MP4s do próprio commit e mostram identidade neon consistente,
demonstrações temáticas e as novas trocas de keyframe.

## Limites e gate

Os vídeos continuam sendo CGI 2.5D, sem rig articulado e sem sincronização
labial. A revisão interna não substitui a aprovação visual explícita do usuário.
O catálogo permanece approved=false, scheduled=false e published=false.
Em 01/12/2026 a consulta de agenda futura da marca 7349860 no Metricool retornou
lista vazia; nada foi publicado ou agendado.
