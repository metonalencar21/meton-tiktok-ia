# Auditoria da quarta semana híbrida — 2026-W52

Data da auditoria: 2026-12-08 (America/Fortaleza)

## Resultado

A W52 foi produzida com quatro pautas inéditas e interfaces animadas específicas. Os vídeos permanecem **privados para revisão**: `approved=false`, `scheduled=false`, `published=false`.

- Workflow: [48052835549](https://github.com/metonalencar21/meton-tiktok-ia/actions/runs/48052835549) — sucesso.
- Commit de roteiro e renderizador: [c77cf93](https://github.com/metonalencar21/meton-tiktok-ia/commit/c77cf932c814cea6fcf20a9d72567bdcec2b15e0).
- Commit dos MP4s e folhas de contato: [ae15ec8](https://github.com/metonalencar21/meton-tiktok-ia/commit/ae15ec8ed90423827e278e333141467cb420ead1).
- Catálogo: [public/planned-videos/2026-W52/catalog.json](https://github.com/metonalencar21/meton-tiktok-ia/blob/main/public/planned-videos/2026-W52/catalog.json).
- Estado: `review_only_not_release_candidate`.

## Episódios e validação audiovisual

| Tema | Duração | Maior trecho quase estático | Áudio integrado | Pico verdadeiro |
|---|---:|---:|---:|---:|
| Sessões do WhatsApp Web | 90,3 s | 2,5 s | -19,2 LUFS | -3,1 dBFS |
| Mapas offline para dirigir | 88,9 s | 2,0 s | -19,1 LUFS | -3,3 dBFS |
| Parar localização ao vivo | 92,1 s | 2,5 s | -19,4 LUFS | -3,8 dBFS |
| Preparar Android antigo para venda | 94,2 s | 2,5 s | -19,1 LUFS | -3,6 dBFS |

Todos estão dentro do alvo de 75–105 s, em 720×1280, H.264/AAC, 30 fps, com dez cenas, narração neural pt-BR e 30 mudanças visuais planejadas.

## Revisão visual

Foram inspecionadas as quatro folhas de contato, totalizando 120 amostras distribuídas pelos vídeos. A apresentadora feminina CGI, cabelo castanho comprido, olhos expressivos, moletom preto/rosa e cenário neon foi preservada. O formato continua híbrido CGI 2.5D, sem rig articulado e sem lip-sync.

As demonstrações não usam o fallback genérico:

1. **WhatsApp Web:** lista de aparelhos, sessão desconhecida, ação de desconectar e confirmação de revisão;
2. **Mapa offline:** área da viagem, rota animada, progresso do download e disponibilidade sem internet;
3. **Localização ao vivo:** ponto em movimento, tempo restante, botão para parar e estado sem acesso ativo;
4. **Android para venda:** checklist sequencial de transferência, teste de contas, remoção de vínculos e restauração.

A leitura dos textos, sequência das ações e relação com a narração estão coerentes nas amostras. O maior trecho quase estático medido foi 2,5 s, abaixo do limite visual de quatro segundos.

## Metricool e publicação

Em 2026-12-08, o brandId 7349860 confirmou:

- perfil TikTok conectado: `metonalencar`;
- fuso: `America/Fortaleza`;
- nenhum post futuro entre 2026-12-08 e 2027-01-08.

Nenhum agendamento foi criado. Os MP4s não foram promovidos para `public/release-candidates/`, pois ainda dependem de aprovação explícita do formato completo pelo usuário. Depois dessa aprovação, cada agendamento precisa ser confirmado individualmente com mídia válida, perfil correto, cota gratuita, `autoPublish=true` e `tiktokData.isAigc=true`.
