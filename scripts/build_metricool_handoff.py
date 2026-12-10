#!/usr/bin/env python3
"""Monta o contrato Metricool depois do gate, sem chamar ou agendar nada."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "public/release-candidates/semana-atual.json"
DEFAULT_OUTPUT = ROOT / "public/release-candidates/metricool-handoff.json"
TOPICS = ROOT / "topics.json"


class BuildError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise BuildError(message)


def caption_for(video, topics):
    title = video.get("topic")
    match = next((item for item in topics if item.get("title") == title), None)
    require(match is not None, f"Pauta não encontrada no banco: {title}")
    caption = (f"{match['hook']} {match['cta']} "
               "#Tecnologia #DicasDigitais #SegurancaDigital #InteligenciaArtificial")
    require(20 <= len(caption) <= 2200, f"Legenda fora do limite: {title}")
    return caption


def build(manifest, topics):
    require(manifest.get("quality_gate_version") == 2,
            "Manifesto não passou pelo gate v2")
    approval = manifest.get("approval")
    require(isinstance(approval, dict) and approval.get("user_approved") is True,
            "Aprovação explícita ausente")
    require(manifest.get("profile") == "@metonalencar", "Perfil divergente")
    require(manifest.get("timezone") == "America/Fortaleza", "Fuso divergente")
    videos = manifest.get("videos")
    require(isinstance(videos, list) and len(videos) == 4,
            "Manifesto precisa de quatro vídeos")
    posts = []
    for video in videos:
        posts.append({
            "video_id": video["id"],
            "publication_date": video["publication_date"],
            "provider": "tiktok",
            "autoPublish": True,
            "draft": False,
            "tiktokData": {
                "isAigc": True,
                "privacyLevel": "PUBLIC_TO_EVERYONE",
                "disableComments": False,
                "disableDuet": False,
                "disableStitch": False
            },
            "media": {"path": video["file"], "sha256": video["sha256"]},
            "text": caption_for(video, topics)
        })
    require(len({post["text"].casefold() for post in posts}) == 4,
            "Legendas precisam ser diferentes")
    return {
        "contract_version": 1,
        "brand_id": 7349860,
        "profile": "@metonalencar",
        "timezone": "America/Fortaleza",
        "status": "ready_for_individual_submission",
        "warning": "Ainda validar duplicatas, cota e cada retorno real do Metricool",
        "posts": posts
    }


def self_test():
    topics = []
    videos = []
    for index in range(4):
        title = f"Tema original {index}"
        topics.append({"title": title, "hook": f"Gancho original {index}.",
                       "cta": f"Ação final original {index}."})
        videos.append({"id": f"video-{index}", "topic": title,
                       "publication_date": f"2026-12-{21 + index:02d}T10:00",
                       "file": f"public/release-candidates/video-{index}.mp4",
                       "sha256": f"{index + 1:064x}"})
    approved = {"quality_gate_version": 2, "profile": "@metonalencar",
                "timezone": "America/Fortaleza",
                "approval": {"user_approved": True}, "videos": videos}
    handoff = build(approved, topics)
    assert len(handoff["posts"]) == 4
    assert all(post["autoPublish"] and post["tiktokData"]["isAigc"]
               for post in handoff["posts"])
    approved["approval"]["user_approved"] = False
    try:
        build(approved, topics)
    except BuildError:
        pass
    else:
        raise AssertionError("Manifesto não aprovado gerou handoff")
    print("SELF-TEST: handoff único passa; falta de aprovação é bloqueada")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    topics = json.loads(TOPICS.read_text(encoding="utf-8"))
    handoff = build(manifest, topics)
    if not args.dry_run:
        output = Path(args.output)
        if not output.is_absolute():
            output = ROOT / output
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(handoff, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")
    print(json.dumps(handoff, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (BuildError, FileNotFoundError, ValueError, KeyError) as exc:
        print("BLOQUEADO: " + str(exc), file=sys.stderr)
        sys.exit(2)
