#!/usr/bin/env python3
"""Planeja quatro episódios híbridos inéditos sem renderizar ou publicar.

O planejador usa apenas o banco local, ignora pautas já presentes em
public/videos e produz um contrato de storyboard com dez cenas por episódio.
Não altera catálogo, release gate ou Metricool.
"""
import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys
import tempfile
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
TOPICS = ROOT / "topics.json"
VIDEOS = ROOT / "public/videos"
PLANNED_VIDEOS = ROOT / "public/planned-videos"
TZ = ZoneInfo("America/Fortaleza")
BASE_YEAR = 2026
BASE_WEEK = 49
FORBIDDEN = ("NEXO", "SLIDE", "PERSONAGEM GEOMETRICA", "BLENDER WORKBENCH")


class PlanError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise PlanError(message)


def parse_week(value):
    match = re.fullmatch(r"(20\d{2})-W(\d{2})", value or "")
    require(match, "Semana deve usar o formato YYYY-Www")
    year, week = map(int, match.groups())
    require(1 <= week <= 53, "Número de semana inválido")
    return year, week


def used_topic_ids(videos_dir=VIDEOS, planned_dir=PLANNED_VIDEOS,
                   ignore_week=None):
    used = set()
    if videos_dir.exists():
        used.update(path.stem for path in videos_dir.glob("*/*.mp4"))
    if planned_dir.exists():
        used.update(
            path.stem for path in planned_dir.glob("*/*.json")
            if path.stem not in {"catalog", "review"}
            and path.parent.name != ignore_week
        )
    return used


def split_tip(text):
    sentences = [item.strip() for item in re.split(r"(?<=[.!?])\s+", text)
                 if item.strip()]
    if len(sentences) >= 2:
        middle = max(1, len(sentences) // 2)
        return " ".join(sentences[:middle]), " ".join(sentences[middle:])
    words = text.split()
    middle = max(1, len(words) // 2)
    return " ".join(words[:middle]), " ".join(words[middle:])


def visual_kind(topic_id, heading, index):
    specific = {
        "sessoes-whatsapp-web": (
            "presenter_session_alert", "linked_devices_scroll",
            "session_logout_confirmation"),
        "mapas-offline-direcao": (
            "presenter_trip_planning", "offline_map_area_download",
            "route_offline_test"),
        "localizacao-ao-vivo-parar": (
            "presenter_location_alert", "live_share_timer_stop",
            "permission_review_confirmation"),
        "android-antigo-venda": (
            "presenter_handoff_checklist", "transfer_accounts_reset_steps",
            "setup_screen_confirmation"),
        "protecao-roubo-android": (
            "presenter_grab_warning", "theft_protection_toggles",
            "remote_lock_confirmation"),
        "painel-privacidade-android": (
            "presenter_green_dot_alert", "privacy_dashboard_timeline",
            "permission_change_confirmation"),
        "notificacoes-tela-bloqueio": (
            "presenter_lockscreen_alert", "sensitive_content_toggle",
            "redacted_notification_result"),
        "verificacao-play-protect": (
            "presenter_app_scan_alert", "play_protect_scan_animation",
            "scan_result_and_action"),
    }
    if topic_id in specific:
        return specific[topic_id][index]
    text = (topic_id + " " + heading).casefold()
    if any(word in text for word in ("pix", "boleto", "compra", "pagamento")):
        return ("presenter_alert", "payment_check", "safe_result")[index]
    if any(word in text for word in ("foto", "arquivo", "backup", "nuvem")):
        return ("presenter_context", "gallery_action", "protected_file")[index]
    if any(word in text for word in ("senha", "acesso", "conta", "app")):
        return ("presenter_alert", "account_action", "security_result")[index]
    if any(word in text for word in ("celular", "bateria", "aquec")):
        return ("presenter_context", "phone_settings", "device_result")[index]
    return ("presenter_context", "phone_demonstration", "safe_result")[index]


def storyboard(topic):
    scenes = [{
        "scene": 1,
        "role": "hook",
        "heading": topic["title"],
        "narration": topic["hook"],
        "visual_beats": [
            visual_kind(topic["id"], topic["title"], 0),
            visual_kind(topic["id"], topic["title"], 1),
            visual_kind(topic["id"], topic["title"], 2),
        ],
        "max_visual_beat_s": 3.5,
    }]
    number = 2
    tips = topic.get("tips")
    require(isinstance(tips, list) and len(tips) == 4,
            f"{topic.get('id')}: pauta precisa de quatro dicas")
    for heading, body in tips:
        first, second = split_tip(body)
        for role, narration in (("demonstration", first), ("consequence", second)):
            require(narration.strip(), f"{topic['id']}: trecho narrado vazio")
            scenes.append({
                "scene": number,
                "role": role,
                "heading": heading,
                "narration": narration,
                "visual_beats": [
                    visual_kind(topic["id"], heading, 0),
                    visual_kind(topic["id"], heading, 1),
                    visual_kind(topic["id"], heading, 2),
                ],
                "max_visual_beat_s": 3.5,
            })
            number += 1
    scenes.append({
        "scene": 10,
        "role": "cta",
        "heading": "PRÓXIMO PASSO",
        "narration": topic["cta"],
        "visual_beats": ["presenter_resolution", "phone_confirmation",
                         "presenter_cta"],
        "max_visual_beat_s": 3.5,
    })
    require(len(scenes) == 10, f"{topic['id']}: storyboard precisa de dez cenas")
    return scenes


def build_plan(topics, week, used=None):
    year, week_number = parse_week(week)
    used = set(used if used is not None else used_topic_ids(ignore_week=week))
    ids = [item.get("id") for item in topics]
    require(len(ids) == len(set(ids)) and None not in ids,
            "Banco contém IDs ausentes ou repetidos")
    available = [item for item in topics if item["id"] not in used]
    require(len(available) >= 4,
            "Banco não tem quatro pautas inéditas; ampliar topics.json")
    serial = (year - BASE_YEAR) * 53 + week_number - BASE_WEEK
    require(serial >= 0, "Semana anterior ao início da rotação híbrida")
    # used_topic_ids já remove tudo que foi renderizado. Aplicar também um
    # deslocamento por semana pulava o banco duas vezes e bloqueava a virada
    # do ano mesmo com quatro pautas inéditas disponíveis.
    selected = available[:4]
    episodes = []
    for item in selected:
        scenes = storyboard(item)
        episodes.append({
            "id": f"{week}-{item['id']}",
            "source_topic_id": item["id"],
            "title": item["title"],
            "visual_identity": "CGI FEMALE BROWN HAIR BLACK-PINK HOODIE NEON STUDIO",
            "format": "HYBRID CGI KEYFRAMES + ANIMATED TOPIC-SPECIFIC PHONE UI",
            "narration": "pt-BR neural voice",
            "target_duration_s": [75, 105],
            "scenes": scenes,
            "approved": False,
            "scheduled": False,
            "published": False,
        })
    document = {
        "week": week,
        "profile": "@metonalencar",
        "timezone": "America/Fortaleza",
        "status": "planning_only_not_rendered",
        "topic_bank_total": len(topics),
        "used_legacy_topics": len(used),
        "remaining_after_plan": len(available) - 4,
        "episodes": episodes,
    }
    validate_plan(document, used)
    return document


def validate_plan(plan, used):
    require(plan.get("profile") == "@metonalencar", "Perfil incorreto")
    require(plan.get("timezone") == "America/Fortaleza", "Fuso incorreto")
    episodes = plan.get("episodes")
    require(isinstance(episodes, list) and len(episodes) == 4,
            "Plano precisa de quatro episódios")
    ids = set()
    topics = set()
    for episode in episodes:
        require(episode["source_topic_id"] not in used,
                f"Pauta antiga repetida: {episode['source_topic_id']}")
        require(episode["id"] not in ids, "ID semanal repetido")
        require(episode["source_topic_id"] not in topics, "Pauta semanal repetida")
        ids.add(episode["id"])
        topics.add(episode["source_topic_id"])
        require(episode["approved"] is False and
                episode["scheduled"] is False and
                episode["published"] is False,
                "Plano não pode autorizar publicação")
        technique = episode["format"].upper()
        require(not any(marker in technique for marker in FORBIDDEN),
                "Formato visual rejeitado apareceu no plano")
        require(len(episode["scenes"]) == 10, "Episódio sem dez cenas")
        require(all(scene["max_visual_beat_s"] <= 4
                    for scene in episode["scenes"]),
                "Mudança visual excede quatro segundos")
    return True


def self_test():
    sample = []
    for index in range(12):
        sample.append({
            "id": f"tema-{index}",
            "title": f"Tema original {index}",
            "hook": "Comece por esta situação prática.",
            "tips": [[f"DICA {tip}", "Primeira ação concreta. Depois confira o resultado."]
                     for tip in range(4)],
            "cta": "Salve esta orientação para revisar depois.",
        })
    with tempfile.TemporaryDirectory() as tmp:
        tmp_root = Path(tmp)
        videos = tmp_root / "videos" / "2026-W48"
        planned = tmp_root / "planned" / "2026-W49"
        videos.mkdir(parents=True)
        planned.mkdir(parents=True)
        (videos / "tema-video.mp4").write_bytes(b"test")
        (planned / "tema-planejado.json").write_text("{}", encoding="utf-8")
        (planned / "catalog.json").write_text("{}", encoding="utf-8")
        (planned / "review.json").write_text("{}", encoding="utf-8")
        detected = used_topic_ids(tmp_root / "videos", tmp_root / "planned")
        assert detected == {"tema-video", "tema-planejado"}
        same_week = used_topic_ids(
            tmp_root / "videos", tmp_root / "planned",
            ignore_week="2026-W49")
        assert same_week == {"tema-video"}

    plan = build_plan(sample, "2026-W49", used=set())
    assert len(plan["episodes"]) == 4
    assert all(len(item["scenes"]) == 10 for item in plan["episodes"])
    first_topics = {x["source_topic_id"] for x in plan["episodes"]}
    plan2 = build_plan(sample, "2026-W50", used=first_topics)
    assert first_topics.isdisjoint(
        {x["source_topic_id"] for x in plan2["episodes"]})
    try:
        build_plan(sample[:4], "2026-W50", used=first_topics)
    except PlanError:
        pass
    else:
        raise AssertionError("Rotação esgotada foi repetida")
    print("SELF-TEST: quatro pautas inéditas, dez cenas e esgotamento protegidos")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--week")
    parser.add_argument("--topics", default=str(TOPICS))
    parser.add_argument("--output")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    now = datetime.now(TZ)
    week = args.week or f"{now.isocalendar().year}-W{now.isocalendar().week:02d}"
    topics = json.loads(Path(args.topics).read_text(encoding="utf-8"))
    plan = build_plan(topics, week)
    rendered = json.dumps(plan, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        target = Path(args.output)
        if not target.is_absolute():
            target = ROOT / target
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


if __name__ == "__main__":
    try:
        main()
    except (PlanError, ValueError, FileNotFoundError) as exc:
        print("BLOQUEADO: " + str(exc), file=sys.stderr)
        sys.exit(2)
