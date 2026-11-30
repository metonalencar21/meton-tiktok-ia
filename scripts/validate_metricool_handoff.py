#!/usr/bin/env python3
"""Valida o pacote imediatamente anterior ao agendamento no Metricool.

Este arquivo NÃO chama o Metricool e NÃO agenda. Ele liga, por checksum, cada
post planejado ao MP4 que passou pelo release gate. O retorno real do conector
continua obrigatório depois, um post por vez.
"""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "public/release-candidates/semana-atual.json"
DEFAULT_HANDOFF = ROOT / "public/release-candidates/metricool-handoff.json"


class HandoffError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise HandoffError(message)


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate(manifest, handoff, root=ROOT):
    require(manifest.get("quality_gate_version") == 2,
            "Manifesto não passou pelo gate de integridade v2")
    approval = manifest.get("approval")
    require(isinstance(approval, dict) and approval.get("user_approved") is True,
            "Aprovação explícita dos quatro vídeos ausente")
    require(handoff.get("contract_version") == 1,
            "Versão do contrato Metricool não reconhecida")
    require(handoff.get("brand_id") == 7349860, "Marca Metricool incorreta")
    require(handoff.get("profile") == "@metonalencar", "Perfil TikTok incorreto")
    require(handoff.get("timezone") == "America/Fortaleza", "Fuso incorreto")
    require(handoff.get("status") == "ready_for_individual_submission",
            "Handoff não está liberado para envio individual")

    expected = manifest.get("videos")
    posts = handoff.get("posts")
    require(isinstance(expected, list) and len(expected) == 4,
            "Manifesto precisa conter quatro vídeos")
    require(isinstance(posts, list) and len(posts) == 4,
            "Handoff precisa conter quatro posts")
    expected_by_id = {item.get("id"): item for item in expected}
    require(len(expected_by_id) == 4 and None not in expected_by_id,
            "IDs inválidos ou repetidos no manifesto")
    seen_ids = set(); seen_dates = set(); seen_media = set(); seen_text = set()

    for number, post in enumerate(posts, 1):
        require(isinstance(post, dict), f"Post {number}: entrada inválida")
        video_id = post.get("video_id")
        require(video_id in expected_by_id, f"Post {number}: vídeo fora do gate")
        require(video_id not in seen_ids, f"Post repetido: {video_id}")
        seen_ids.add(video_id)
        source = expected_by_id[video_id]
        require(post.get("publication_date") == source.get("publication_date"),
                f"{video_id}: data diverge do manifesto aprovado")
        date = post.get("publication_date")
        require(date not in seen_dates, f"Data duplicada: {date}")
        seen_dates.add(date)
        try:
            parsed = datetime.fromisoformat(date)
        except (TypeError, ValueError) as exc:
            raise HandoffError(f"{video_id}: data inválida") from exc
        require(parsed.tzinfo is None, f"{video_id}: usar horário local sem offset")

        require(post.get("provider") == "tiktok", f"{video_id}: provedor incorreto")
        require(post.get("autoPublish") is True,
                f"{video_id}: autoPublish precisa ser true")
        tiktok = post.get("tiktokData")
        require(isinstance(tiktok, dict) and tiktok.get("isAigc") is True,
                f"{video_id}: tiktokData.isAigc precisa ser true")
        require(tiktok.get("privacyLevel") == "PUBLIC_TO_EVERYONE",
                f"{video_id}: privacidade pública não confirmada")
        require(post.get("draft") is False, f"{video_id}: não pode ser rascunho")

        media = post.get("media")
        require(isinstance(media, dict), f"{video_id}: mídia ausente")
        require(media.get("path") == source.get("file"),
                f"{video_id}: caminho da mídia diverge do gate")
        require(media.get("sha256") == source.get("sha256"),
                f"{video_id}: checksum declarado diverge do gate")
        path = (root / str(media.get("path", ""))).resolve()
        require(path.is_relative_to(root.resolve()) and path.is_file(),
                f"{video_id}: mídia real não encontrada")
        require(sha256_file(path) == source.get("sha256"),
                f"{video_id}: MP4 foi alterado após o gate")
        require(str(path) not in seen_media, f"Mídia duplicada: {path.name}")
        seen_media.add(str(path))

        text = post.get("text")
        require(isinstance(text, str) and 20 <= len(text.strip()) <= 2200,
                f"{video_id}: legenda ausente ou inválida")
        normalized = re.sub(r"\s+", " ", text.strip()).casefold()
        require(normalized not in seen_text, f"{video_id}: legenda duplicada")
        seen_text.add(normalized)

    require(seen_ids == set(expected_by_id),
            "Handoff não corresponde exatamente aos quatro vídeos aprovados")
    return {"preflight": "passed_not_scheduled", "posts": 4,
            "warning": "Validar duplicatas/cota e confirmar cada resposta real do Metricool"}


def self_test():
    with tempfile.TemporaryDirectory(dir=ROOT) as temp_dir:
        root = Path(temp_dir)
        videos = []
        posts = []
        for index in range(4):
            movie = root / f"video-{index}.mp4"
            movie.write_bytes(bytes([index + 1]) * 64)
            digest = sha256_file(movie)
            rel = movie.relative_to(root).as_posix()
            date = f"2026-12-{index + 5:02d}T10:00"
            video_id = f"video-{index}"
            videos.append({"id": video_id, "publication_date": date,
                           "file": rel, "sha256": digest})
            posts.append({"video_id": video_id, "publication_date": date,
                          "provider": "tiktok", "autoPublish": True, "draft": False,
                          "tiktokData": {"isAigc": True,
                                         "privacyLevel": "PUBLIC_TO_EVERYONE"},
                          "media": {"path": rel, "sha256": digest},
                          "text": f"Legenda original e completa do episódio {index}."})
        manifest = {"quality_gate_version": 2,
                    "approval": {"user_approved": True}, "videos": videos}
        handoff = {"contract_version": 1, "brand_id": 7349860,
                   "profile": "@metonalencar", "timezone": "America/Fortaleza",
                   "status": "ready_for_individual_submission", "posts": posts}
        assert validate(manifest, handoff, root)["preflight"] == "passed_not_scheduled"
        posts[0]["tiktokData"]["isAigc"] = False
        try:
            validate(manifest, handoff, root)
        except HandoffError:
            pass
        else:
            raise AssertionError("Post sem rótulo nativo de IA foi aceito")
        posts[0]["tiktokData"]["isAigc"] = True
        posts[1]["media"] = dict(posts[0]["media"])
        try:
            validate(manifest, handoff, root)
        except HandoffError:
            pass
        else:
            raise AssertionError("Mídia trocada/repetida foi aceita")
    print("SELF-TEST: handoff íntegro passa; IA ausente e mídia trocada são bloqueadas")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    parser.add_argument("--handoff", default=str(DEFAULT_HANDOFF))
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    handoff = json.loads(Path(args.handoff).read_text(encoding="utf-8"))
    print(json.dumps(validate(manifest, handoff), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (HandoffError, FileNotFoundError, ValueError) as exc:
        print("BLOQUEADO: " + str(exc), file=sys.stderr)
        sys.exit(2)
