#!/usr/bin/env python3
"""Valida o pacote privado de revisão sem aprovar, agendar ou publicar."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]


class ReviewError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ReviewError(message)


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate(week):
    review_dir = ROOT / "public/planned-videos" / week
    approval_path = ROOT / "public/approvals" / f"{week}.json"
    review_path = review_dir / "review.json"
    html_path = review_dir / "review.html"
    markdown_path = review_dir / "REVIEW.md"
    for path in (approval_path, review_path, html_path, markdown_path):
        require(path.is_file(), f"Arquivo de revisão ausente: {path.relative_to(ROOT)}")

    approval = json.loads(approval_path.read_text(encoding="utf-8"))
    review = json.loads(review_path.read_text(encoding="utf-8"))
    html = html_path.read_text(encoding="utf-8")
    markdown = markdown_path.read_text(encoding="utf-8")
    require(approval.get("week") == week and review.get("week") == week,
            "Semana divergente entre revisão e aprovação")
    approval_videos = approval.get("videos")
    review_videos = review.get("videos")
    require(isinstance(approval_videos, list) and len(approval_videos) == 4,
            "Pacote de aprovação precisa de quatro vídeos")
    require(isinstance(review_videos, list) and len(review_videos) == 4,
            "Catálogo de revisão precisa de quatro vídeos")
    by_id = {item.get("id"): item for item in review_videos}
    require(len(by_id) == 4 and None not in by_id, "IDs repetidos ou ausentes na revisão")

    reports = []
    for item in approval_videos:
        video_id = item.get("id")
        require(video_id in by_id, f"{video_id}: ausente no catálogo de revisão")
        catalog = by_id[video_id]
        require(item.get("title") == catalog.get("title"), f"{video_id}: título divergente")
        require(item.get("file") == catalog.get("video"), f"{video_id}: mídia divergente")
        require(item.get("sha256") == catalog.get("video_sha256"),
                f"{video_id}: checksum divergente")
        movie = (ROOT / item["file"]).resolve()
        require(movie.is_relative_to(ROOT) and movie.is_file(),
                f"{video_id}: MP4 real ausente")
        require(movie.suffix.lower() == ".mp4" and movie.stat().st_size > 100000,
                f"{video_id}: arquivo não é um MP4 válido")
        require(sha256_file(movie) == item["sha256"],
                f"{video_id}: MP4 mudou depois da revisão")
        preview = (ROOT / catalog.get("preview", "")).resolve()
        require(preview.is_relative_to(ROOT) and preview.is_file() and
                preview.stat().st_size > 6000, f"{video_id}: preview ausente")
        for document, name in ((html, "HTML"), (markdown, "Markdown")):
            require(movie.name in document and preview.name in document,
                    f"{video_id}: mídia ou preview ausente no {name}")
            require(item["sha256"] in document, f"{video_id}: checksum ausente no {name}")
        raw_url = ("https://raw.githubusercontent.com/metonalencar21/meton-tiktok-ia/"
                   f"main/{item['file']}")
        require(raw_url in markdown, f"{video_id}: link direto de vídeo ausente")
        reports.append({"id": video_id, "bytes": movie.stat().st_size,
                        "sha256": item["sha256"], "review_link": raw_url})

    approval_state = approval.get("approval", {}).get("user_approved")
    require(approval.get("approved") is approval_state,
            "Estado global e aprovação do usuário estão divergentes")
    if not approval_state:
        require(all(item.get("approved") is False for item in approval_videos),
                "Vídeo marcado como aprovado sem aprovação global")
        require(review.get("release_candidate") is False and
                review.get("scheduled") is False and review.get("published") is False,
                "Revisão pendente não pode declarar liberação ou publicação")
    return {"review_packet": "consistent", "week": week, "videos": reports,
            "user_approved": approval_state,
            "warning": "Consistência não substitui aprovação explícita dos 4 MP4s"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--week", default="2026-W52")
    args = parser.parse_args()
    require(bool(re.fullmatch(r"20\d{2}-W\d{2}", args.week)), "Semana inválida")
    print(json.dumps(validate(args.week), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ReviewError, OSError, ValueError, KeyError) as exc:
        print("BLOQUEADO: " + str(exc), file=sys.stderr)
        sys.exit(2)
