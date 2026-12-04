# Auditoria visual dos híbridos W49 — revisão 2 — 2026-12-04

## Resultado desta execução

O renderizador foi alterado para reduzir a repetição de telas e manter cada ação ligada ao assunto narrado.

- Código: [commit aa37fdb3](https://github.com/metonalencar21/meton-tiktok-ia/commit/aa37fdb394b7a9e541991ed1257af6654859e819)
- Render completo: [workflow 47326826523](https://github.com/metonalencar21/meton-tiktok-ia/actions/runs/47326826523)
- MP4s e folhas de contato: [commit 3b89d5ba](https://github.com/metonalencar21/meton-tiktok-ia/commit/3b89d5baa5c38effe10a6d4bc9e79bee640406f0)

A auditoria examinou as folhas de contato ampliadas, com uma amostra a cada 2 segundos, cobrindo os 30 blocos visuais planejados de cada vídeo.

## Variações visuais adicionadas

| Episódio | Interfaces e ações agora presentes |
|---|---|
| Aplicativos falsos | detalhes/permissões do app, loja e fonte oficial, desenvolvedor, avaliações, estado seguro e apresentadora |
| Privacidade de fotos | galeria, metadados/localização, seletor de público, proteção do arquivo e apresentadora |
| Organização de arquivos | pastas por assunto, arquivo mudando de pasta, cópia/backup conferido, revisão e apresentadora |
| Voz falsa | chamada e onda de áudio, confirmação fora do chat, alerta de transferência/link, bloqueio e apresentadora |

Não foram encontradas, nesta revisão, telas de chamada em episódios de aplicativos, fotos ou arquivos.

## Validação dos MP4s reais

| Arquivo | Duração | Formato | Maior trecho quase estático |
|---|---:|---|---:|
| aplicativos-falsos.mp4 | 62,6 s | 720x1280, H.264/AAC, 30 fps | 2,5 s |
| organizacao-arquivos.mp4 | 61,3 s | 720x1280, H.264/AAC, 30 fps | 1,0 s |
| privacidade-fotos.mp4 | 64,6 s | 720x1280, H.264/AAC, 30 fps | 2,0 s |
| voz-falsa.mp4 | 68,0 s | 720x1280, H.264/AAC, 30 fps | 2,5 s |

Os quatro continuam sendo CGI 2.5D, sem rig articulado e sem lip-sync. A melhoria reduz a sensação de “mesma tela”, mas não transforma o material em animação 3D articulada.

## Gate editorial e Metricool

Consulta feita em 2026-12-04 para 2026-12-04 a 2027-01-04:

- brandId 7349860
- timezone America/Fortaleza
- perfil TikTok: `metonalencar`
- posts futuros encontrados: 0

Estado mantido com segurança:

- `approved=false`
- `scheduled=false`
- `published=false`
- nenhum arquivo movido para `public/release-candidates/`
- nenhum post criado ou alterado no Metricool

Próximo gate: aprovação explícita dos quatro vídeos completos pelo usuário. Somente depois disso cabem release candidates, checagem de cota e agendamento real.
