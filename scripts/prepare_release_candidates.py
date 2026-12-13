#!/usr/bin/env python3
"""Promove quatro híbridos aprovados para candidatos de publicação.

Não agenda, não publica e não altera o catálogo. A promoção só ocorre quando o
catálogo registra aprovação explícita do usuário e revisão audiovisual completa.
"""
import argparse
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import re
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
APPROVALS=ROOT/"public/approvals"
OUT=ROOT/"public/release-candidates"
MANIFEST=OUT/"semana-atual.json"
TZ=ZoneInfo("America/Fortaleza")
PASS_KEYS=("character_fidelity","meaningful_motion","scene_diversity",
           "spoken_audio_quality","subtitle_legibility","storytelling")

class ApprovalError(Exception):
    pass

def require(condition,message):
    if not condition:raise ApprovalError(message)

def sha256_file(path):
    digest=hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda:handle.read(1024*1024),b""):
            digest.update(block)
    return digest.hexdigest()

def release_id(value):
    normalized=re.sub(r"[^a-z0-9]+","-",str(value).casefold()).strip("-")
    require(bool(re.fullmatch(r"[a-z0-9-]{5,80}",normalized)),
            f"ID não pode ser normalizado para o gate: {value}")
    return normalized

def latest_approval_packet():
    packets=sorted(APPROVALS.glob("20??-W??.json"))
    require(bool(packets),"Nenhum pacote semanal de aprovação encontrado")
    return packets[-1]

def validate_approval(catalog,allow_rehearsal=False):
    require(catalog.get("profile")=="@metonalencar","Perfil divergente")
    require(catalog.get("timezone")=="America/Fortaleza","Fuso divergente")
    require(catalog.get("approved") is True,"Sem aprovação explícita do formato")
    approval=catalog.get("approval")
    require(isinstance(approval,dict),"Evidência de aprovação ausente")
    require(approval.get("user_approved") is True,"Usuário não aprovou os quatro MP4s")
    require(approval.get("scope")=="four_complete_hybrid_videos",
            "Escopo de aprovação não cobre os quatro vídeos completos")
    expected_source=("rehearsal_only_not_user_approval" if allow_rehearsal
                     else "explicit_user_message")
    require(approval.get("source")==expected_source,
            "Origem da aprovação explícita ausente ou inválida")
    evidence_ref=approval.get("evidence_ref")
    require(isinstance(evidence_ref,str) and len(evidence_ref.strip())>=8,
            "Referência verificável da aprovação ausente")
    require(isinstance(approval.get("approved_at"),str),"Data de aprovação ausente")
    try:datetime.fromisoformat(approval["approved_at"])
    except ValueError as exc:raise ApprovalError("Data de aprovação inválida") from exc
    videos=catalog.get("videos")
    require(isinstance(videos,list) and len(videos)==4,"Catálogo precisa de quatro vídeos")
    ids=set()
    titles=set()
    sources=set()
    for item in videos:
        video_id=item.get("id")
        title=item.get("title")
        require(isinstance(video_id,str) and video_id.strip(),"ID de vídeo ausente")
        require(isinstance(title,str) and title.strip(),f"{video_id}: título ausente")
        require(video_id not in ids,f"ID repetido: {video_id}")
        require(title.casefold() not in titles,f"Tema repetido: {title}")
        ids.add(video_id)
        titles.add(title.casefold())
        require(item.get("approved") is True,f"{item.get('id')}: aprovação individual ausente")
        review=item.get("visual_review")
        require(isinstance(review,dict),f"{item.get('id')}: revisão audiovisual ausente")
        for key in PASS_KEYS:
            require(review.get(key)=="pass",f"{item.get('id')}: {key} não passou")
        require(len(review.get("evidence_notes","").strip())>=40,
                f"{item.get('id')}: evidência audiovisual insuficiente")
        source=(ROOT/item.get("file","")).resolve()
        require(source.is_relative_to(ROOT) and source.is_file(),
                f"{item.get('id')}: MP4 não encontrado")
        require(source.suffix.lower()==".mp4",f"{item.get('id')}: mídia não é MP4")
        expected_hash=item.get("sha256")
        require(isinstance(expected_hash,str) and len(expected_hash)==64,
                f"{item.get('id')}: checksum aprovado ausente")
        require(sha256_file(source)==expected_hash,
                f"{item.get('id')}: MP4 mudou depois da revisão")
        require(source not in sources,f"Mídia repetida: {source.name}")
        sources.add(source)
    return videos

def validate_dates(values,now=None):
    require(len(values)==4,"Forneça exatamente quatro datas futuras")
    now=now or datetime.now(TZ)
    parsed=[]
    for raw in values:
        try:value=datetime.fromisoformat(raw)
        except ValueError as exc:raise ApprovalError(f"Data inválida: {raw}") from exc
        require(value.tzinfo is None,"Datas devem usar horário local sem offset")
        local=value.replace(tzinfo=TZ)
        require(local>=now+timedelta(hours=2),f"Data não é futura com margem segura: {raw}")
        parsed.append(value)
    require(len({x.isoformat() for x in parsed})==4,"Datas de publicação repetidas")
    require(parsed==sorted(parsed),"Datas devem estar em ordem crescente")
    return parsed

def contact_sheet(movie,target):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",str(movie),
        "-vf","fps=1/7.5,scale=180:320:flags=lanczos,tile=4x3:padding=4:margin=4",
        "-frames:v","1","-q:v","3",str(target)],check=True,timeout=120)
    require(target.is_file() and target.stat().st_size>6000,
            f"Folha de contato inválida: {target.name}")

def promote(catalog,dates,catalog_path=None,dry_run=False):
    videos=validate_approval(catalog)
    dates=validate_dates(dates)
    if dry_run:return {"status":"ready_to_promote","videos":len(videos)}
    OUT.mkdir(parents=True,exist_ok=True)
    entries=[]
    for item,date in zip(videos,dates):
        source=(ROOT/item["file"]).resolve()
        normalized_id=release_id(item["id"])
        movie=OUT/f"{normalized_id}.mp4"
        sheet=OUT/f"{normalized_id}-contact.jpg"
        shutil.copy2(source,movie)
        contact_sheet(movie,sheet)
        review=item["visual_review"]
        entries.append({
          "id":normalized_id,"source_id":item["id"],"topic":item["title"],
          "publication_date":date.isoformat(timespec="minutes"),
          "generative_ai_label":True,"auto_publish":True,
          "visual_method":"HYBRID CGI 2.5D + ANIMATED TOPIC-SPECIFIC UI",
          "file":movie.relative_to(ROOT).as_posix(),
          "sha256":sha256_file(movie),
          "visual_review":{**{key:"pass" for key in PASS_KEYS},
            "evidence_notes":review["evidence_notes"],
            "contact_sheet":sheet.relative_to(ROOT).as_posix(),
            "contact_sheet_sha256":sha256_file(sheet)}
        })
    source_catalog=(catalog_path.relative_to(ROOT).as_posix()
                    if catalog_path is not None else "self-test")
    document={"profile":"@metonalencar","timezone":"America/Fortaleza",
              "quality_gate_version":2,"source_catalog":source_catalog,
              "approval":catalog["approval"],"videos":entries}
    MANIFEST.write_text(json.dumps(document,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return {"status":"promoted_not_scheduled","manifest":MANIFEST.relative_to(ROOT).as_posix(),
            "videos":len(entries)}

def self_test():
    fake={"profile":"@metonalencar","timezone":"America/Fortaleza","approved":False,
          "videos":[]}
    try:validate_approval(fake)
    except ApprovalError:pass
    else:raise AssertionError("Catálogo não aprovado foi aceito")
    future=(datetime.now(TZ)+timedelta(days=3)).replace(tzinfo=None,second=0,microsecond=0)
    try:validate_dates([future.isoformat()]*4)
    except ApprovalError:pass
    else:raise AssertionError("Datas repetidas foram aceitas")
    review={key:"pass" for key in PASS_KEYS}
    review["evidence_notes"]="Evidência audiovisual detalhada e suficiente para o teste automático."
    dates=[(future+timedelta(days=i)).isoformat() for i in range(4)]
    with tempfile.TemporaryDirectory(dir=ROOT) as temp_dir:
        temp=Path(temp_dir)
        videos=[]
        for i in range(4):
            movie=temp/f"video-{i}.mp4"
            movie.touch()
            videos.append({"id":f"video-{i}","title":f"Tema original {i}",
                           "file":movie.relative_to(ROOT).as_posix(),
                           "sha256":sha256_file(movie),
                           "approved":True,"visual_review":review})
        approved={"profile":"@metonalencar","timezone":"America/Fortaleza",
                  "approved":True,"approval":{"user_approved":True,
                  "scope":"four_complete_hybrid_videos",
                  "approved_at":"2026-11-26T08:00:00-03:00",
                  "source":"explicit_user_message",
                  "evidence_ref":"self-test-approval"},"videos":videos}
        result=promote(approved,dates,dry_run=True)
        assert result=={"status":"ready_to_promote","videos":4}
        assert release_id("2026-W52-Tema Original") == "2026-w52-tema-original"
        approved["videos"][3]["file"]=approved["videos"][2]["file"]
        try:validate_approval(approved)
        except ApprovalError:pass
        else:raise AssertionError("Mídia repetida foi aceita")
    print("SELF-TEST: aprovação válida passa; falta de aprovação e duplicatas são bloqueadas")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--catalog")
    parser.add_argument("--date",action="append",default=[])
    parser.add_argument("--dry-run",action="store_true")
    parser.add_argument("--self-test",action="store_true")
    args=parser.parse_args()
    if args.self_test:return self_test()
    catalog_path=Path(args.catalog) if args.catalog else latest_approval_packet()
    if not catalog_path.is_absolute():catalog_path=ROOT/catalog_path
    catalog_path=catalog_path.resolve()
    require(catalog_path.is_relative_to(ROOT) and catalog_path.is_file(),
            "Pacote de aprovação inválido ou ausente")
    catalog=json.loads(catalog_path.read_text(encoding="utf-8"))
    print(json.dumps(promote(catalog,args.date,catalog_path,args.dry_run),
                     ensure_ascii=False,indent=2))

if __name__=="__main__":
    try:main()
    except (ApprovalError,subprocess.CalledProcessError,FileNotFoundError) as exc:
        print("BLOQUEADO: "+str(exc),file=sys.stderr)
        sys.exit(2)
