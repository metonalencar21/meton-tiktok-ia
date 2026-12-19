#!/usr/bin/env python3
"""Valida mídia privada por semana sem conceder aprovação ou liberar publicação."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


class MediaError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise MediaError(message)


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def command(args):
    result = subprocess.run(
        args, cwd=ROOT, text=True, capture_output=True, check=False)
    require(result.returncode == 0,
            f"Comando falhou ({result.returncode}): {' '.join(args)}\n"
            f"{result.stderr[-1200:]}")
    return result.stdout, result.stderr


def probe(path):
    stdout, _ = command([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate",
        "-of", "json", str(path)])
    return json.loads(stdout)


def audio_evidence(path):
    _, volume_log = command([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
        "-map", "0:a:0", "-af", "volumedetect", "-f", "null", "-"])
    mean_match = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?) dB", volume_log)
    max_match = re.search(r"max_volume:\s*(-?\d+(?:\.\d+)?) dB", volume_log)
    require(mean_match and max_match, f"{path.name}: volume não pôde ser medido")
    _, silence_log = command([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
        "-map", "0:a:0", "-af", "silencedetect=noise=-45dB:d=2",
        "-f", "null", "-"])
    silences = [float(value) for value in
                re.findall(r"silence_duration:\s*(\d+(?:\.\d+)?)", silence_log)]
    return {
        "mean_volume_db": float(mean_match.group(1)),
        "max_volume_db": float(max_match.group(1)),
        "longest_silence_s": max(silences, default=0.0),
    }


def false_state(document, label):
    for key in ("approved", "scheduled", "published"):
        if key in document:
            require(document[key] is False, f"{label}: {key} precisa ser false")


def validate(week):
    require(re.fullmatch(r"20\d{2}-W\d{2}", week), "Semana inválida")
    folder = ROOT / "public" / "planned-videos" / week
    catalog_path = folder / "catalog.json"
    review_path = folder / "review.json"
    plan_path = ROOT / "public" / "planning" / f"{week}.json"
    for path in (catalog_path, review_path, plan_path):
        require(path.is_file(), f"Arquivo ausente: {path.relative_to(ROOT)}")
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    review = json.loads(review_path.read_text(encoding="utf-8"))
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    require(catalog.get("week") == review.get("week") == plan.get("week") == week,
            "Semana divergente entre plano, catálogo e revisão")
    require(catalog.get("status") == "review_only_not_release_candidate",
            "Catálogo não está limitado à revisão privada")
    require(review.get("status") == "awaiting_explicit_user_approval" and
            review.get("release_candidate") is False,
            "Revisão não está bloqueada aguardando aprovação explícita")
    for document, label in ((catalog, "catálogo"), (review, "revisão")):
        false_state(document, label)

    catalog_videos = catalog.get("videos")
    review_videos = review.get("videos")
    plan_episodes = plan.get("episodes")
    require(all(isinstance(items, list) and len(items) == 4
                for items in (catalog_videos, review_videos, plan_episodes)),
            "Semana precisa conter exatamente quatro vídeos")
    by_review = {item.get("id"): item for item in review_videos}
    by_plan = {item.get("id"): item for item in plan_episodes}
    require(len(by_review) == len(by_plan) == 4 and
            None not in by_review and None not in by_plan,
            "IDs ausentes ou repetidos")

    reports = []
    for item in catalog_videos:
        video_id = item.get("id")
        require(video_id in by_review and video_id in by_plan,
                f"{video_id}: ausente no plano ou na revisão")
        review_item = by_review[video_id]
        plan_item = by_plan[video_id]
        for document, label in ((item, "catálogo"), (review_item, "revisão"),
                                (plan_item, "plano")):
            false_state(document, f"{video_id}/{label}")
        require(item.get("scene_count") == 10 and item.get("visual_beats") == 30,
                f"{video_id}: exige dez cenas e trinta batidas visuais")
        require(item.get("format") == "720x1280 H264 AAC 30fps",
                f"{video_id}: formato declarado incorreto")
        duration = float(item.get("duration_s", 0))
        require(75 <= duration <= 105, f"{video_id}: duração fora de 75–105 s")
        require(review_item.get("duration_s") == item.get("duration_s") and
                review_item.get("format") == item.get("format"),
                f"{video_id}: catálogo e revisão divergem")
        movie = (ROOT / item.get("file", "")).resolve()
        preview = (ROOT / review_item.get("preview", "")).resolve()
        require(movie.is_relative_to(ROOT) and movie.is_file() and
                movie.stat().st_size > 100000,
                f"{video_id}: MP4 real ausente")
        require(preview.is_relative_to(ROOT) and preview.is_file() and
                preview.stat().st_size > 6000,
                f"{video_id}: folha de contato ausente")
        digest = sha256_file(movie)
        require(digest == review_item.get("video_sha256"),
                f"{video_id}: hash diverge do pacote de revisão")

        media = probe(movie)
        streams = media.get("streams", [])
        video = next((stream for stream in streams
                      if stream.get("codec_type") == "video"), None)
        audio = next((stream for stream in streams
                      if stream.get("codec_type") == "audio"), None)
        require(video and video.get("codec_name") == "h264" and
                video.get("width") == 720 and video.get("height") == 1280 and
                video.get("r_frame_rate") == "30/1",
                f"{video_id}: vídeo não é H264 720x1280 30fps")
        require(audio and audio.get("codec_name") == "aac",
                f"{video_id}: áudio AAC ausente")
        actual_duration = float(media["format"]["duration"])
        require(abs(actual_duration - duration) <= 0.6,
                f"{video_id}: duração real diverge do catálogo")
        sound = audio_evidence(movie)
        require(sound["mean_volume_db"] > -35.0,
                f"{video_id}: áudio baixo ou praticamente silencioso")
        require(sound["longest_silence_s"] <= 5.0,
                f"{video_id}: silêncio contínuo maior que 5 s")
        reports.append({
            "id": video_id,
            "duration_s": round(actual_duration, 3),
            "sha256": digest,
            **sound,
        })

    approval_path = ROOT / "public" / "approvals" / f"{week}.json"
    if approval_path.exists():
        approval = json.loads(approval_path.read_text(encoding="utf-8"))
        require(approval.get("approved") is False and
                approval.get("approval", {}).get("user_approved") is False,
                "Validador privado não aceita semana já aprovada")
    return {
        "week": week,
        "private_media": "validated_not_approved",
        "videos": reports,
        "warning": "Sinal de áudio e codecs não substituem revisão humana de clareza.",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--week", required=True)
    args = parser.parse_args()
    print(json.dumps(validate(args.week), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (MediaError, OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print("BLOQUEADO: " + str(exc), file=sys.stderr)
        sys.exit(2)
