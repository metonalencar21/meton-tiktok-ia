# Auditoria da terceira semana híbrida — 2026-W51

Data da auditoria: 2026-12-07 (America/Fortaleza)

## Resultado

A terceira semana inédita foi gerada e revisada, mas permanece **somente para revisão**. Nenhum vídeo foi aprovado, agendado ou publicado.

- Workflow: [47821755040](https://github.com/metonalencar21/meton-tiktok-ia/actions/runs/47821755040) — sucesso.
- Commit do render corrigido: [40dc237](https://github.com/metonalencar21/meton-tiktok-ia/commit/40dc2375974c8fc7e187f862dca20f4b6e013961).
- Catálogo: [public/planned-videos/2026-W51/catalog.json](https://github.com/metonalencar21/meton-tiktok-ia/blob/main/public/planned-videos/2026-W51/catalog.json).
- Estado: `review_only_not_release_candidate`, `approved=false`, `scheduled=false`, `published=false`.

## Quatro episódios

| Tema | Duração | Movimento | Áudio integrado | Pico verdadeiro |
|---|---:|---:|---:|---:|
| Boleto falso | 63,4 s | maior trecho quase estático: 2,5 s | -19,2 LUFS | -3,4 dBFS |
| Chaves de acesso | 65,1 s | maior trecho quase estático: 2,0 s | -19,2 LUFS | -3,7 dBFS |
| Celular aquecendo | 63,1 s | maior trecho quase estático: 1,5 s | -19,2 LUFS | -3,1 dBFS |
| Videochamada falsa | 65,3 s | maior trecho quase estático: 2,5 s | -19,5 LUFS | -3,5 dBFS |

Todos têm 720×1280, H.264/AAC e 30 fps, dez cenas, narração neural pt-BR e folhas de contato com 30 amostras por vídeo.

## Revisão visual

A primeira renderização revelou duas incoerências semânticas que o gate de codec não detectou:

1. o episódio de boleto reutilizava uma interface de comprovante PIX;
2. o episódio de chaves de acesso reutilizava uma interface de permissões de aplicativo.

O renderizador recebeu interfaces específicas de boleto (beneficiário, linha digitável e confirmação no app bancário) e de chave de acesso (biometria, aparelho confiável e recuperação). Os quatro vídeos foram regenerados e as folhas de contato corrigidas foram inspecionadas. Aquecimento e videochamada já estavam coerentes com seus temas.

A apresentadora feminina CGI e o cenário neon foram preservados. O formato continua híbrido CGI 2.5D, sem rig articulado ou lip-sync; isso não deve ser descrito como personagem 3D articulada.

## Planejamento e bloqueios seguros

- O planejador consumiu as quatro últimas pautas inéditas do banco atual.
- A tentativa de planejar 2026-W52 foi bloqueada corretamente com: `Rotação inédita esgotada; adicionar novas pautas antes de repetir`.
- Novas semanas exigem ampliar o banco com pautas originais antes de reativar recorrência.
- A consulta do Metricool (brandId 7349860) para 2026-12-07 a 2027-01-07 não encontrou posts futuros; nenhuma duplicata foi criada.
- Nada foi enviado ao Metricool porque ainda falta aprovação explícita dos MP4s completos.

## Gate de publicação

Estes arquivos não foram promovidos para `public/release-candidates/`. O gate técnico não substitui a aprovação visual do usuário. Só depois dessa aprovação devem ser verificados novamente duplicação, cota gratuita, perfil TikTok, `autoPublish=true` e `tiktokData.isAigc=true` em cada retorno real de agendamento.
