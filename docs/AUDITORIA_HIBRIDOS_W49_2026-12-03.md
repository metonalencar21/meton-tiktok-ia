# Auditoria dos híbridos planejados W49 — 2026-12-03

## Escopo

Revisão dos quatro MP4s reais em `public/planned-videos/2026-W49/`, gerados sem publicação e sem inclusão em `public/release-candidates/`.

- Workflow corrigido: [run 47105168805](https://github.com/metonalencar21/meton-tiktok-ia/actions/runs/47105168805)
- Workflow com amostragem visual ampliada: [run 47105744016](https://github.com/metonalencar21/meton-tiktok-ia/actions/runs/47105744016)
- Commit das mídias revisadas: [66700a28](https://github.com/metonalencar21/meton-tiktok-ia/commit/66700a28af5b1688e7efd6ab542e111da10da0ad)

## Correção visual realizada

A primeira folha de contato revelou telas de chamada/voz indevidamente usadas em episódios de aplicativos falsos e privacidade de fotos. O renderizador foi corrigido no commit [7ce003c8](https://github.com/metonalencar21/meton-tiktok-ia/commit/7ce003c873aa64a0f03acf1bd7fe4b17be75bfa6): chamadas aparecem somente em `voz-falsa`; aplicativos usam tela de desenvolvedor/permissões; fotos e arquivos usam galeria/proteção.

A rotina de auditoria também passou de uma amostra a cada 6 segundos para uma a cada 2 segundos, cobrindo aproximadamente os 30 blocos visuais de cada episódio. As quatro folhas ampliadas foram inspecionadas após a correção.

## Evidência técnica dos MP4s

| Episódio | Duração | Vídeo | Áudio | Maior trecho quase estático |
|---|---:|---|---|---:|
| Aplicativos falsos | 62,6 s | 720x1280, H.264, 30 fps | AAC, -19,5 LUFS, pico -4,1 dBFS | 2,5 s |
| Organização de arquivos | 61,3 s | 720x1280, H.264, 30 fps | AAC, -19,4 LUFS, pico -2,9 dBFS | 2,0 s |
| Privacidade de fotos | 64,6 s | 720x1280, H.264, 30 fps | AAC, -19,4 LUFS, pico -3,7 dBFS | 2,0 s |
| Voz falsa | 68,0 s | 720x1280, H.264, 30 fps | AAC, -19,3 LUFS, pico -3,4 dBFS | 2,5 s |

Cada vídeo tem 10 cenas e 30 blocos visuais. A apresentadora CGI oficial aparece nos momentos-chave; as demonstrações usam interfaces animadas coerentes com cada pauta. A narração é pt-BR neural e as legendas são curtas.

## Limitações e decisão do gate

Os vídeos continuam em CGI 2.5D, sem rig 3D articulado e sem lip-sync. Há repetição proposital das interfaces dentro de cada tema. Por isso, esta auditoria técnica e visual **não equivale à aprovação editorial do usuário**.

Estado confirmado:

- `approved=false`
- `scheduled=false`
- `published=false`
- fora de `public/release-candidates/`
- nenhum agendamento futuro encontrado no Metricool para a janela consultada em 2026-12-03

Não reativar publicação automática nem agendar até existir aprovação explícita dos quatro vídeos completos.
