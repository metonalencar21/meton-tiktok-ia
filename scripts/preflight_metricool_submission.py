#!/usr/bin/env python3
"""Último bloqueio externo antes de enviar quatro posts ao Metricool.

Não chama o Metricool, não agenda e não publica. Valida uma evidência fresca de
perfil, cota gratuita e agenda existente contra o handoff aprovado.
"""
import argparse
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
TZ = ZoneInfo("America/Fortaleza")


class ExternalPreflightError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ExternalPreflightError(message)


def normalized_text(value):
    return re.sub(r"\s+", " ", str(value or "").strip()).casefold()


def validate(snapshot, handoff, now=None):
    now = now or datetime.now(TZ)
    require(snapshot.get("brand_id") == 7349860, "brandId divergente")
    require(snapshot.get("profile") == "@metonalencar", "Perfil TikTok divergente")
    require(snapshot.get("timezone") == "America/Fortaleza", "Fuso divergente")
    checked_at = snapshot.get("checked_at")
    try:
        checked = datetime.fromisoformat(checked_at)
    except (TypeError, ValueError) as exc:
        raise ExternalPreflightError("Data da consulta externa inválida") from exc
    require(checked.tzinfo is not None, "Consulta externa precisa registrar fuso")
    age = now.astimezone(TZ) - checked.astimezone(TZ)
    require(timedelta(0) <= age <= timedelta(minutes=30),
            "Consulta de agenda/cota não é recente o suficiente")

    quota = snapshot.get("free_plan")
    require(isinstance(quota, dict), "Evidência da cota gratuita ausente")
    require(quota.get("confirmed") is True, "Plano gratuito não foi confirmado")
    require(isinstance(quota.get("remaining_slots"), int) and
            quota["remaining_slots"] >= 4,
            "Cota gratuita insuficiente para quatro posts")
    require(isinstance(quota.get("source"), str) and
            len(quota["source"].strip()) >= 8,
            "Fonte verificável da cota gratuita ausente")

    posts = handoff.get("posts")
    require(handoff.get("brand_id") == 7349860 and
            handoff.get("profile") == "@metonalencar" and
            handoff.get("timezone") == "America/Fortaleza",
            "Handoff pertence a outra conta")
    require(isinstance(posts, list) and len(posts) == 4,
            "Handoff precisa de quatro posts")
    existing = snapshot.get("scheduled_posts")
    require(isinstance(existing, list), "Agenda existente ausente da evidência")
    existing_dates = {item.get("publication_date") for item in existing}
    existing_media = {item.get("media_sha256") for item in existing
                      if item.get("media_sha256")}
    existing_text = {normalized_text(item.get("text")) for item in existing
                     if item.get("text")}
    for post in posts:
        video_id = post.get("video_id", "sem-id")
        require(post.get("publication_date") not in existing_dates,
                f"{video_id}: já existe post no mesmo horário")
        media = post.get("media") or {}
        require(media.get("sha256") not in existing_media,
                f"{video_id}: mídia já está agendada")
        require(normalized_text(post.get("text")) not in existing_text,
                f"{video_id}: legenda já está agendada")
    return {"external_preflight": "passed_not_submitted", "posts": 4,
            "existing_posts_checked": len(existing),
            "remaining_free_slots": quota["remaining_slots"],
            "warning": "Ainda confirmar individualmente cada retorno real do Metricool"}


def self_test():
    now = datetime(2026, 12, 15, 9, 0, tzinfo=TZ)
    posts = []
    for index in range(4):
        posts.append({
            "video_id": f"video-{index}",
            "publication_date": f"2026-12-{22 + index:02d}T10:00",
            "media": {"sha256": f"{index + 1:064x}"},
            "text": f"Legenda original {index}"
        })
    handoff = {"brand_id": 7349860, "profile": "@metonalencar",
               "timezone": "America/Fortaleza", "posts": posts}
    snapshot = {
        "checked_at": "2026-12-15T08:50:00-03:00",
        "brand_id": 7349860, "profile": "@metonalencar",
        "timezone": "America/Fortaleza", "scheduled_posts": [],
        "free_plan": {"confirmed": True, "remaining_slots": 4,
                      "source": "self-test-evidence"}
    }
    assert validate(snapshot, handoff, now)["external_preflight"] == "passed_not_submitted"
    duplicate = json.loads(json.dumps(snapshot))
    duplicate["scheduled_posts"] = [{
        "publication_date": posts[0]["publication_date"],
        "media_sha256": posts[0]["media"]["sha256"],
        "text": posts[0]["text"]
    }]
    try:
        validate(duplicate, handoff, now)
    except ExternalPreflightError:
        pass
    else:
        raise AssertionError("Duplicata foi aceita")
    no_quota = json.loads(json.dumps(snapshot))
    no_quota["free_plan"]["remaining_slots"] = 3
    try:
        validate(no_quota, handoff, now)
    except ExternalPreflightError:
        pass
    else:
        raise AssertionError("Cota insuficiente foi aceita")
    print("SELF-TEST: agenda livre passa; duplicata e cota insuficiente são bloqueadas")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot")
    parser.add_argument("--handoff",
                        default="public/release-candidates/metricool-handoff.json")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    require(bool(args.snapshot), "--snapshot é obrigatório")
    snapshot_path = ROOT / args.snapshot
    handoff_path = ROOT / args.handoff
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    handoff = json.loads(handoff_path.read_text(encoding="utf-8"))
    print(json.dumps(validate(snapshot, handoff), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ExternalPreflightError, OSError, ValueError) as exc:
        print("BLOQUEADO: " + str(exc), file=sys.stderr)
        sys.exit(2)
