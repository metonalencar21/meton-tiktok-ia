#!/usr/bin/env python3
"""Valida snapshots reais do TikTok sem transformar ausência em zero."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


class MetricsError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise MetricsError(message)


def validate(doc):
    require(doc.get("source") == "Metricool", "Fonte de métricas divergente")
    require(doc.get("brand_id") == 7349860, "brandId divergente")
    require(doc.get("profile") == "@metonalencar", "Perfil divergente")
    require(doc.get("timezone") == "America/Fortaleza", "Fuso divergente")
    require("revenue" not in doc and "monetization" not in doc,
            "Receita/monetização não pode ser inferida")
    availability = doc.get("availability")
    require(isinstance(availability, dict), "Disponibilidade ausente")
    videos = doc.get("videos")
    require(isinstance(videos, list) and videos, "Nenhum vídeo no snapshot")
    urls = set()
    computed = {"videos": len(videos), "views": 0, "likes": 0,
                "comments": 0, "shares": 0, "interactions": 0}
    for item in videos:
        url = item.get("url")
        require(isinstance(url, str) and url.startswith(
                "https://www.tiktok.com/@metonalencar/video/"),
                "URL real do TikTok ausente")
        require(url not in urls, "Vídeo repetido no snapshot")
        urls.add(url)
        for key in ("views", "likes", "comments", "shares"):
            value = item.get(key)
            require(isinstance(value, int) and value >= 0,
                    f"{item.get('topic')}: {key} inválido")
            computed[key] += value
        computed["interactions"] += (item["likes"] + item["comments"] +
                                     item["shares"])
        if availability.get("retention") is False:
            for key in ("full_video_watched_rate", "total_time_watched",
                        "average_time_watched"):
                require(item.get(key) is None,
                        f"{item.get('topic')}: retenção ausente não pode virar zero")
        if availability.get("saves") is False:
            require(item.get("saves") is None,
                    f"{item.get('topic')}: saves ausente não pode virar zero")
    require(doc.get("totals") == computed,
            f"Totais declarados divergem do cálculo: {computed}")
    return {"metrics_snapshot": "valid", "totals": computed,
            "retention_available": availability.get("retention"),
            "revenue_available": availability.get("revenue")}


def self_test():
    base = {"source": "Metricool", "brand_id": 7349860,
            "profile": "@metonalencar", "timezone": "America/Fortaleza",
            "availability": {"retention": False, "saves": False,
                             "revenue": False},
            "totals": {"videos": 1, "views": 10, "likes": 1,
                       "comments": 0, "shares": 0, "interactions": 1},
            "videos": [{"topic": "teste",
                        "url": "https://www.tiktok.com/@metonalencar/video/1",
                        "views": 10, "likes": 1, "comments": 0, "shares": 0,
                        "full_video_watched_rate": None,
                        "total_time_watched": None,
                        "average_time_watched": None, "saves": None}]}
    assert validate(base)["metrics_snapshot"] == "valid"
    altered = json.loads(json.dumps(base))
    altered["videos"][0]["average_time_watched"] = 0
    try:
        validate(altered)
    except MetricsError:
        pass
    else:
        raise AssertionError("Retenção ausente foi convertida em zero")
    print("SELF-TEST: totais reais passam; retenção inventada é bloqueada")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    require(bool(args.snapshot), "--snapshot é obrigatório")
    path = ROOT / args.snapshot
    doc = json.loads(path.read_text(encoding="utf-8"))
    print(json.dumps(validate(doc), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (MetricsError, OSError, ValueError) as exc:
        print("BLOQUEADO: " + str(exc), file=sys.stderr)
        sys.exit(2)
