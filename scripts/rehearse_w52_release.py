#!/usr/bin/env python3
"""Ensaia W52 do pacote revisado ao handoff, sem aprovar nem agendar.

A aprovação existe somente na cópia em memória. O arquivo oficial permanece
imutável e bloqueado até uma mensagem explícita do usuário sobre os 4 MP4s.
"""
from copy import deepcopy
from datetime import date, datetime
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

from build_metricool_handoff import build
from prepare_release_candidates import (PASS_KEYS, release_id, sha256_file,
                                        validate_approval)
from plan_release_slots import publication_slots
from validate_release_gate import GateError
from validate_metricool_handoff import validate as validate_handoff
from validate_release_gate import check_manifest

ROOT = Path(__file__).resolve().parents[1]
PACKET = ROOT / "public/approvals/2026-W52.json"
TOPICS = ROOT / "topics.json"
TZ = ZoneInfo("America/Fortaleza")

def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def rehearse():
    original_bytes = PACKET.read_bytes()
    original = json.loads(original_bytes)
    require(original.get("approved") is False,
            "Pacote real não pode estar aprovado para este ensaio")
    require(original.get("approval", {}).get("user_approved") is False,
            "Aprovação real já existe; use o fluxo de promoção, não o ensaio")

    simulated = deepcopy(original)
    simulated["approved"] = True
    simulated["approval"].update({
        "user_approved": True,
        "approved_at": datetime.now(TZ).isoformat(timespec="seconds"),
        "source": "rehearsal_only_not_user_approval",
        "evidence_ref": "in-memory-rehearsal",
    })
    for video in simulated["videos"]:
        video["approved"] = True
    videos = validate_approval(simulated, allow_rehearsal=True)

    slots = publication_slots(datetime.now(TZ), date(2026, 12, 21))
    entries = []
    for video, slot in zip(videos, slots):
        movie = ROOT / video["file"]
        preview = movie.with_name(movie.stem + "-preview.jpg")
        require(preview.is_file(), f"Preview ausente: {preview.name}")
        review = video["visual_review"]
        entries.append({
            "id": release_id(video["id"]), "source_id": video["id"],
            "topic": video["title"],
            "publication_date": slot, "generative_ai_label": True,
            "auto_publish": True,
            "visual_method": "HYBRID CGI 2.5D + ANIMATED TOPIC-SPECIFIC UI",
            "file": video["file"], "sha256": video["sha256"],
            "visual_review": {
                **{key: "pass" for key in PASS_KEYS},
                "evidence_notes": review["evidence_notes"],
                "contact_sheet": preview.relative_to(ROOT).as_posix(),
                "contact_sheet_sha256": sha256_file(preview),
            },
        })
    manifest = {
        "profile": "@metonalencar", "timezone": "America/Fortaleza",
        "quality_gate_version": 2, "approval": simulated["approval"],
        "videos": entries,
    }
    reports = check_manifest(manifest, technical=True, allow_rehearsal=True)
    topics = json.loads(TOPICS.read_text(encoding="utf-8"))
    handoff = build(manifest, topics)
    preflight = validate_handoff(manifest, handoff)

    require(PACKET.read_bytes() == original_bytes,
            "ERRO: o ensaio alterou o pacote oficial de aprovação")
    require(not (ROOT / "public/release-candidates/semana-atual.json").exists(),
            "ERRO: o ensaio não deve criar candidato real")
    return {
        "rehearsal": "passed_not_approved_not_scheduled",
        "approval_packet_unchanged": True,
        "slots_preserved": list(slots),
        "technical_reports": reports,
        "metricool_preflight": preflight,
    }


if __name__ == "__main__":
    try:
        print(json.dumps(rehearse(), ensure_ascii=False, indent=2))
    except (RuntimeError, OSError, ValueError, KeyError, GateError) as exc:
        print("BLOQUEADO: " + str(exc), file=sys.stderr)
        sys.exit(2)
