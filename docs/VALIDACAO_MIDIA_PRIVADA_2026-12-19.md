# Validação de mídia privada — 19/12/2026

## Escopo

Validação técnica reutilizável dos lotes privados **2026-W52** e **2027-W01**.
Nenhum arquivo foi movido para `public/release-candidates/`, aprovado, agendado ou
publicado.

- Commit do validador: `9758fd01071d771c532dd442931bffa15aa72250`
- GitHub Actions: [execução 50485100005](https://github.com/metonalencar21/meton-tiktok-ia/actions/runs/50485100005)
- Resultado: `success`
- Script: `scripts/validate_private_media.py`

## O que o gate confirmou

Para cada semana, o gate exigiu exatamente quatro arquivos e conferiu:

- correspondência entre plano, catálogo e pacote de revisão;
- estados `approved=false`, `scheduled=false` e `published=false`;
- duração real entre 75 e 105 segundos;
- hash SHA-256 da mídia;
- vídeo H264, 720 × 1280, 30 fps;
- faixa de áudio AAC presente;
- volume médio acima de −35 dBFS;
- ausência de silêncio contínuo maior que cinco segundos;
- dez cenas, trinta batidas visuais e folha de contato presente.

## Evidência de áudio

| Semana | Episódio | Duração | Volume médio | Pico | Maior silêncio ≥2 s |
|---|---|---:|---:|---:|---:|
| W52 | Sessões do WhatsApp Web | 90,3 s | −19,5 dB | −3,1 dB | 0,0 s |
| W52 | Mapas off-line | 88,9 s | −19,4 dB | −3,3 dB | 0,0 s |
| W52 | Parar localização ao vivo | 92,1 s | −19,6 dB | −3,8 dB | 0,0 s |
| W52 | Android antigo para venda | 94,2 s | −19,3 dB | −3,6 dB | 0,0 s |
| W01 | Proteção contra roubo | 91,7 s | −19,1 dB | −3,2 dB | 0,0 s |
| W01 | Painel de privacidade | 86,3 s | −19,5 dB | −3,2 dB | 0,0 s |
| W01 | Notificações na tela bloqueada | 78,2 s | −19,5 dB | −3,0 dB | 0,0 s |
| W01 | Play Protect | 83,1 s | −19,3 dB | −3,3 dB | 0,0 s |

## Limites

A medição comprova presença, nível e continuidade do sinal; não comprova dicção,
naturalidade da voz ou sincronismo semântico. A folha de contato comprova amostragem
visual, mas não substitui assistir aos MP4s completos. W52 continua bloqueada até uma
aprovação explícita dos quatro vídeos completos pelo usuário. W01 permanece somente
para revisão privada.
