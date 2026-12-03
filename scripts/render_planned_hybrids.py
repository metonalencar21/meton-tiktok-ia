#!/usr/bin/env python3
"""Renderiza planos semanais híbridos para REVISÃO, nunca para publicação."""
import argparse
import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "public/assets"
W, H, FPS = 540, 960, 12
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
WHITE = (248, 249, 255)
PINK = (255, 55, 153)
CYAN = (62, 232, 237)
YELLOW = (255, 221, 93)
GREEN = (73, 231, 161)
RED = (255, 80, 110)
NAVY = (8, 9, 26)


def run(argv):
    subprocess.run(argv, check=True, stdout=subprocess.DEVNULL)


def probe(path):
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries",
        "format=duration:stream=codec_name,codec_type,width,height,r_frame_rate",
        "-of", "json", str(path)], text=True))


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


def rr(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(tuple(int(x) for x in box), radius=radius,
                           fill=fill, outline=outline, width=width)


def text(draw, xy, value, size=20, color=WHITE, bold=True):
    draw.text((int(xy[0]), int(xy[1])), value, font=font(size, bold),
              fill=color, stroke_width=1, stroke_fill=(4, 6, 18))


def wrap(draw, value, face, width):
    words = value.split()
    lines, current = [], ""
    for word in words:
        candidate = (current + " " + word).strip()
        if draw.textbbox((0, 0), candidate, font=face)[2] <= width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


@lru_cache(maxsize=16)
def asset(name):
    image = Image.open(ASSETS / name).convert("RGB")
    scale = max(W / image.width, H / image.height)
    image = image.resize((round(image.width * scale),
                          round(image.height * scale)), Image.Resampling.LANCZOS)
    left = (image.width - W) // 2
    top = (image.height - H) // 2
    return image.crop((left, top, left + W, top + H))


def base_gradient():
    array = np.empty((H, W, 3), dtype=np.uint8)
    top = np.array([10, 7, 31.])
    bottom = np.array([20, 10, 57.])
    ratio = np.linspace(0, 1, H)[:, None]
    array[:, :, :] = (top[None, None, :] * (1 - ratio[:, :, None]) +
                      bottom[None, None, :] * ratio[:, :, None]).astype(np.uint8)
    return Image.fromarray(array, "RGB")


def choose_presenter(topic_id, beat):
    choices = {
        "voz-falsa": ("personagem-ligacao.jpg", "personagem-bloqueio.jpg",
                      "personagem-resolucao.jpg"),
        "privacidade-fotos": ("personagem-backup.jpg", "personagem-bloqueio.jpg",
                             "personagem-resolucao.jpg"),
        "aplicativos-falsos": ("personagem-permissoes.jpg", "personagem-bloqueio.jpg",
                              "personagem-resolucao.jpg"),
        "organizacao-arquivos": ("personagem-backup.jpg", "personagem-mestre.jpg",
                                "personagem-resolucao.jpg"),
    }
    names = choices.get(topic_id, ("personagem-mestre.jpg",
                                   "personagem-bloqueio.jpg",
                                   "personagem-resolucao.jpg"))
    return asset(names[min(2, beat)])


def phone(draw, x=69, y=184, width=402, height=575):
    rr(draw, (x - 8, y - 8, x + width + 8, y + height + 8), 40,
       (25, 28, 54), PINK, 4)
    rr(draw, (x, y, x + width, y + height), 33, (12, 20, 44), CYAN, 3)
    rr(draw, (x + width * .35, y + 14, x + width * .65, y + 30),
       10, (2, 6, 24))
    return x, y, width, height


def pulse(draw, x, y, t, color=CYAN):
    phase = (t * 2.2) % 1
    radius = 14 + int(31 * phase)
    draw.ellipse((x - radius, y - radius, x + radius, y + radius),
                 outline=color, width=5)
    draw.ellipse((x - 7, y - 7, x + 7, y + 7),
                 fill=WHITE, outline=color, width=2)


def gallery_ui(draw, t, protected=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 57), "FOTOS E ARQUIVOS", 21)
    colors = ((255, 105, 156), (93, 150, 244), (70, 211, 173),
              (255, 198, 96), (188, 115, 237), (94, 191, 219))
    selected = int(t * 1.6) % 6
    for index, color in enumerate(colors):
        sx = x + 35 + (index % 3) * 108
        sy = y + 130 + (index // 3) * 125
        rr(draw, (sx, sy, sx + 95, sy + 108), 14, color, WHITE, 2)
        draw.ellipse((sx + 60, sy + 14, sx + 78, sy + 32), fill=YELLOW)
        draw.polygon(((sx + 9, sy + 91), (sx + 39, sy + 48),
                      (sx + 62, sy + 74), (sx + 85, sy + 37),
                      (sx + 88, sy + 95)), fill=(35, 64, 83))
        if index == selected:
            pulse(draw, sx + 48, sy + 53, t, GREEN)
    label = "ACESSO RESTRITO" if protected else "REVISE ANTES DE ENVIAR"
    rr(draw, (x + 37, y + 420, x + width - 37, y + 484), 17,
       (25, 79, 98), GREEN if protected else CYAN, 3)
    text(draw, (x + 58, y + 440), label, 17, YELLOW if protected else WHITE)
    if protected:
        rr(draw, (x + 140, y + 500, x + 260, y + 554), 14, GREEN)
        text(draw, (x + 179, y + 512), "✓", 25, NAVY)


def account_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "DETALHES DO APLICATIVO", 19)
    rr(draw, (x + 35, y + 125, x + width - 35, y + 218), 17,
       (35, 42, 83), (91, 110, 166), 2)
    rr(draw, (x + 52, y + 144, x + 111, y + 201), 15, PINK)
    text(draw, (x + 135, y + 143), "DESENVOLVEDOR", 16)
    text(draw, (x + 135, y + 178), "VERIFIQUE A FONTE", 17,
         GREEN if safe else YELLOW)
    rows = ("CÂMERA", "CONTATOS", "MENSAGENS")
    phase = int(t * 1.2) % 3
    for index, label in enumerate(rows):
        yy = y + 255 + index * 86
        rr(draw, (x + 35, yy, x + width - 35, yy + 66), 14,
           (31, 38, 76), (77, 98, 151), 2)
        text(draw, (x + 52, yy + 20), label, 17)
        on = safe is False and index <= phase
        rr(draw, (x + width - 125, yy + 14, x + width - 53, yy + 53),
           20, RED if on else GREEN)
        cx = x + width - (72 if on else 106)
        draw.ellipse((cx - 13, yy + 20, cx + 13, yy + 47), fill=WHITE)
    pulse(draw, x + width - 88, y + 270 + phase * 86, t,
          GREEN if safe else RED)


def call_ui(draw, t, confirmed=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 104, y + 65), "CHAMADA RECEBIDA", 21)
    draw.ellipse((x + 126, y + 130, x + 276, y + 280),
                 fill=(46, 58, 105), outline=CYAN, width=4)
    text(draw, (x + 176, y + 175), "?", 46, YELLOW)
    center = y + 347
    for index in range(25):
        height = 12 + int(45 * abs(math.sin(t * 3 + index * .63)))
        sx = x + 35 + index * 13
        draw.line((sx, center - height, sx, center + height),
                  fill=PINK if index % 2 else CYAN, width=5)
    label = "CONFIRME EM OUTRO CANAL" if confirmed else "VOZ NÃO PROVA IDENTIDADE"
    rr(draw, (x + 30, y + 445, x + width - 30, y + 515), 17,
       (28, 102, 100) if confirmed else (112, 31, 70),
       GREEN if confirmed else RED, 3)
    text(draw, (x + 52, y + 466), label, 16)


def generic_result(draw, heading, safe=True):
    x, y, width, _ = phone(draw)
    color = GREEN if safe else RED
    draw.ellipse((x + 116, y + 120, x + 286, y + 290),
                 fill=(26, 72, 83), outline=color, width=7)
    text(draw, (x + 172, y + 163), "✓" if safe else "!", 60,
         color)
    rr(draw, (x + 35, y + 345, x + width - 35, y + 455), 20,
       (27, 39, 78), color, 3)
    face = font(18, True)
    for index, line in enumerate(wrap(draw, heading.upper(), face, width - 100)[:3]):
        text(draw, (x + 55, y + 366 + index * 27), line, 18,
             YELLOW if index == 0 else WHITE)


def short_caption(narration, local, duration):
    words = narration.split()
    chunks = [words[i:i + 7] for i in range(0, len(words), 7)] or [[]]
    index = min(len(chunks) - 1,
                int(local / max(.1, duration) * len(chunks)))
    return " ".join(chunks[index]).upper()


def frame(global_t, durations, bounds, episode):
    scenes = episode["scenes"]
    index = next((i for i in range(len(durations))
                  if bounds[i] <= global_t < bounds[i + 1]), len(durations) - 1)
    scene = scenes[index]
    local = global_t - bounds[index]
    duration = durations[index]
    beat = min(2, int(local / max(.1, duration) * 3))
    kind = scene["visual_beats"][beat]
    topic_id = episode["source_topic_id"]
    presenter = kind.startswith("presenter")
    if presenter:
        image = choose_presenter(episode["source_topic_id"], beat).copy()
        dx = int(5 * math.sin(global_t * .8))
        image = image.transform((W, H), Image.Transform.AFFINE,
                                (1, 0, -dx, 0, 1, 0),
                                Image.Resampling.BICUBIC, fillcolor=NAVY)
    else:
        image = base_gradient()
    draw = ImageDraw.Draw(image)
    for particle in range(12):
        x = (particle * 67 + int(global_t * 8)) % W
        y = (particle * 137 + int(global_t * 15)) % H
        draw.ellipse((x - 2, y - 2, x + 2, y + 2),
                     fill=CYAN if particle % 2 else PINK)
    rr(draw, (17, 18, 523, 72), 14, (10, 14, 35), PINK, 2)
    text(draw, (34, 31), "METON DIGITAL", 22)
    text(draw, (410, 37), "100% IA", 13, PINK)
    rr(draw, (18, 84, 522, 168), 16, (14, 17, 45), CYAN, 2)
    face = font(23, True)
    title_lines = wrap(draw, scene["heading"].upper(), face, 460)[:2]
    for line_index, line in enumerate(title_lines):
        text(draw, (35, 96 + line_index * 29), line, 23,
             YELLOW if line_index == 0 else CYAN)
    if presenter:
        rr(draw, (25, 546, 515, 724), 22, (12, 18, 50), PINK, 3)
        labels = ("SITUAÇÃO", "DEMONSTRAÇÃO", "PRÓXIMO PASSO")
        text(draw, (48, 574), labels[beat], 17, CYAN)
        summary = short_caption(scene["narration"], local, duration)
        small = font(18, True)
        for line_index, line in enumerate(wrap(draw, summary, small, 420)[:3]):
            text(draw, (48, 615 + line_index * 27), line, 18,
                 YELLOW if line_index == 0 else WHITE)
        pulse(draw, 477, 688, global_t, GREEN if beat == 2 else PINK)
    elif kind in ("gallery_action",):
        gallery_ui(draw, global_t, False)
    elif kind in ("protected_file",):
        gallery_ui(draw, global_t, True)
    elif kind in ("account_action",):
        account_ui(draw, global_t, False)
    elif kind in ("security_result",):
        account_ui(draw, global_t, True)
    elif kind in ("phone_demonstration",):
        # Keep generic plan beats tied to the episode. A call screen belongs
        # only to voice-cloning stories; reusing it elsewhere is a visual
        # continuity error that a codec-only gate cannot detect.
        if topic_id == "voz-falsa":
            call_ui(draw, global_t, False)
        elif topic_id == "aplicativos-falsos":
            account_ui(draw, global_t, False)
        else:
            gallery_ui(draw, global_t, False)
    elif kind in ("phone_confirmation",):
        if topic_id == "voz-falsa":
            call_ui(draw, global_t, True)
        elif topic_id == "aplicativos-falsos":
            account_ui(draw, global_t, True)
        else:
            gallery_ui(draw, global_t, True)
    elif kind in ("phone_settings",):
        account_ui(draw, global_t, False)
    else:
        generic_result(draw, scene["heading"], kind != "presenter_alert")
    caption = short_caption(scene["narration"], local, duration)
    rr(draw, (20, 777, 520, 837), 14, (6, 10, 29), PINK, 2)
    caption_face = font(15, True)
    for line_index, line in enumerate(wrap(draw, caption, caption_face, 466)[:2]):
        text(draw, (34, 787 + line_index * 21), line, 15)
    rr(draw, (20, 849, 520, 907), 14, (9, 13, 35), CYAN, 2)
    text(draw, (33, 867), f"CENA {index + 1}/10  •  SALVE E COMPARTILHE", 16)
    rr(draw, (24, 926, 516, 936), 5, (57, 65, 108))
    rr(draw, (24, 926, 24 + int(492 * min(1, global_t / bounds[-1])), 936),
       5, PINK)
    return image


def render_episode(episode, target):
    with tempfile.TemporaryDirectory() as temp_dir:
        temp = Path(temp_dir)
        parts, durations = [], []
        for index, scene in enumerate(episode["scenes"]):
            part = temp / f"voice-{index:02d}.mp3"
            run(["edge-tts", "--voice", "pt-BR-FranciscaNeural",
                 "--rate=+5%", "--text", scene["narration"],
                 "--write-media", str(part)])
            seconds = float(probe(part)["format"]["duration"])
            if seconds < 2:
                raise RuntimeError(f"Narração curta na cena {index + 1}")
            parts.append(part)
            durations.append(seconds)
        playlist = temp / "playlist.ffconcat"
        playlist.write_text("ffconcat version 1.0\n" +
                            "\n".join("file '" + str(p) + "'" for p in parts) +
                            "\n", encoding="utf-8")
        audio = temp / "voice.mp3"
        run(["ffmpeg", "-y", "-loglevel", "error", "-safe", "0", "-f", "concat",
             "-i", str(playlist), "-c:a", "libmp3lame", "-b:a", "128k",
             str(audio)])
        total = float(probe(audio)["format"]["duration"])
        if not 61 <= total <= 150:
            raise RuntimeError(f"Duração fora de 61–150 s: {total:.1f}")
        bounds = [0.]
        for seconds in durations:
            bounds.append(bounds[-1] + seconds)
        command = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo",
                   "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                   "-i", "pipe:0", "-i", str(audio), "-t", f"{total:.3f}",
                   "-vf", "fps=30,scale=720:1280:flags=lanczos,format=yuv420p",
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "25",
                   "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                   str(target)]
        process = subprocess.Popen(command, stdin=subprocess.PIPE)
        try:
            for frame_number in range(math.ceil(total * FPS)):
                image = frame(frame_number / FPS, durations, bounds, episode)
                process.stdin.write(image.tobytes())
        finally:
            process.stdin.close()
        if process.wait() != 0:
            raise RuntimeError("FFmpeg falhou ao gerar " + target.name)
        return total


def render_plan(plan_path):
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    if plan.get("status") != "planning_only_not_rendered":
        raise RuntimeError("Plano não está no estado seguro de planejamento")
    episodes = plan.get("episodes")
    if not isinstance(episodes, list) or len(episodes) != 4:
        raise RuntimeError("Plano precisa de quatro episódios")
    output = ROOT / "public/planned-videos" / plan["week"]
    output.mkdir(parents=True, exist_ok=True)
    plan_hash = hashlib.sha256(plan_path.read_bytes()).hexdigest()
    catalog = {"week": plan["week"], "source_plan": plan_path.relative_to(ROOT).as_posix(),
               "source_plan_sha256": plan_hash, "status": "review_only_not_release_candidate",
               "approved": False, "scheduled": False, "published": False,
               "videos": []}
    for episode in episodes:
        slug = episode["source_topic_id"]
        movie = output / f"{slug}.mp4"
        duration = render_episode(episode, movie)
        stats = probe(movie)
        video = next(s for s in stats["streams"] if s["codec_type"] == "video")
        audio = next(s for s in stats["streams"] if s["codec_type"] == "audio")
        if not (video["codec_name"] == "h264" and video["width"] == 720 and
                video["height"] == 1280 and video["r_frame_rate"] == "30/1" and
                audio["codec_name"] == "aac"):
            raise RuntimeError("Formato inválido: " + movie.name)
        meta = {
            "id": episode["id"], "source_topic_id": slug,
            "title": episode["title"], "file": movie.relative_to(ROOT).as_posix(),
            "duration_s": round(duration, 1), "scene_count": 10,
            "visual_beats": 30, "format": "720x1280 H264 AAC 30fps",
            "visual_style": "HYBRID CGI KEYFRAMES + TOPIC-SPECIFIC ANIMATED UI",
            "narration": "pt-BR-FranciscaNeural",
            "approved": False, "scheduled": False, "published": False,
            "note": "CGI 2.5D sem rig articulado ou lip-sync; revisão visual obrigatória.",
        }
        (output / f"{slug}.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        catalog["videos"].append(meta)
        print("PLANNED_HYBRID_OK", slug, round(duration, 1), flush=True)
    (output / "catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    return catalog


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", default="public/planning/2026-W49.json")
    args = parser.parse_args()
    path = Path(args.plan)
    if not path.is_absolute():
        path = ROOT / path
    render_plan(path)


if __name__ == "__main__":
    main()
