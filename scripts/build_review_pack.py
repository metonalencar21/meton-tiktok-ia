#!/usr/bin/env python3
"""Gera um pacote local de revisão; nunca aprova, agenda ou publica."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_BLOB = "https://github.com/metonalencar21/meton-tiktok-ia/blob/main/"


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build(folder):
    catalog_path = folder / "catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    if catalog.get("approved") or catalog.get("scheduled") or catalog.get("published"):
        raise RuntimeError("Pacote de revisão exige catálogo ainda não liberado")
    videos = catalog.get("videos", [])
    if len(videos) != 4:
        raise RuntimeError("Pacote precisa de exatamente quatro vídeos")

    items = []
    for video in videos:
        movie = ROOT / video["file"]
        preview = movie.with_name(movie.stem + "-preview.jpg")
        if not movie.is_file() or not preview.is_file():
            raise RuntimeError("Mídia ou preview ausente: " + movie.name)
        rel_movie = movie.relative_to(ROOT).as_posix()
        rel_preview = preview.relative_to(ROOT).as_posix()
        items.append({
            "id": video["id"],
            "title": video["title"],
            "duration_s": video["duration_s"],
            "format": video["format"],
            "video": rel_movie,
            "preview": rel_preview,
            "video_sha256": sha256(movie),
            "video_bytes": movie.stat().st_size,
            "approved": False,
            "scheduled": False,
            "published": False,
        })

    review = {
        "week": catalog["week"],
        "generated_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "status": "awaiting_explicit_user_approval",
        "approval_scope": "four_complete_videos_as_a_single_visual_format",
        "release_candidate": False,
        "scheduled": False,
        "published": False,
        "videos": items,
    }
    (folder / "review.json").write_text(
        json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        f"# Revisão única — {catalog['week']}", "",
        "> Estes quatro vídeos são materiais de revisão. Não estão aprovados, agendados ou publicados.", "",
        "Assista aos quatro arquivos completos. A aprovação deve abranger o formato visual híbrido como um conjunto.", "",
    ]
    for index, item in enumerate(items, 1):
        lines += [
            f"## {index}. {item['title']}", "",
            f"[▶ Assistir ao vídeo completo]({REPO_BLOB}{item['video']}) — {item['duration_s']:.1f} s — {item['format']}", "",
            f"![Folha de contato de {item['title']}]({REPO_BLOB}{item['preview']}?raw=1)", "",
            f"SHA-256: `{item['video_sha256']}`", "",
        ]
    lines += [
        "## Gate", "",
        "Somente uma aprovação explícita dos quatro vídeos permite movê-los para `public/release-candidates/`.",
        "A aprovação visual não agenda nem publica automaticamente.", "",
    ]
    (folder / "REVIEW.md").write_text("\n".join(lines), encoding="utf-8")

    cards = []
    for item in items:
        video_name = Path(item["video"]).name
        preview_name = Path(item["preview"]).name
        cards.append(f'''<article class="card">
<h2>{escape(item["title"])}</h2>
<video controls preload="metadata" poster="{escape(preview_name)}">
<source src="{escape(video_name)}" type="video/mp4"></video>
<p>{item["duration_s"]:.1f} s · {escape(item["format"])}</p>
<code>{item["video_sha256"]}</code>
</article>''')
    html = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Revisão TikTok IA {escape(catalog["week"])}</title><style>
:root{{--bg:#08091a;--card:#11142f;--pink:#ff3799;--cyan:#3ee8ed;--text:#f8f9ff}}
*{{box-sizing:border-box}}body{{margin:0;background:linear-gradient(#08091a,#170b36);color:var(--text);font:16px system-ui;padding:24px}}
main{{max-width:1100px;margin:auto}}h1{{color:var(--cyan)}}.gate{{border:2px solid var(--pink);padding:16px;border-radius:16px;background:#190d2b}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:20px;margin-top:24px}}
.card{{background:var(--card);border:1px solid var(--cyan);border-radius:18px;padding:16px}}video{{width:100%;aspect-ratio:9/16;background:#000;border-radius:12px}}
code{{display:block;overflow-wrap:anywhere;font-size:11px;color:#9deff2}}</style></head><body><main>
<h1>Revisão única — {escape(catalog["week"])}</h1>
<p class="gate"><strong>AGUARDANDO APROVAÇÃO:</strong> estes vídeos não estão agendados nem publicados. Assista aos quatro completos.</p>
<section class="grid">{''.join(cards)}</section></main></body></html>'''
    (folder / "review.html").write_text(html, encoding="utf-8")
    print("REVIEW_PACK_OK", len(items), folder)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", default="public/planned-videos/2026-W49")
    args = parser.parse_args()
    folder = Path(args.folder)
    if not folder.is_absolute():
        folder = ROOT / folder
    build(folder)


if __name__ == "__main__":
    main()
