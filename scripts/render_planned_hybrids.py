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
        "comprovante-pix-falso": ("personagem-pix-alerta.jpg", "personagem-bloqueio.jpg",
                                  "personagem-resolucao.jpg"),
        "suporte-remoto": ("personagem-permissoes.jpg", "personagem-bloqueio.jpg",
                           "personagem-resolucao.jpg"),
        "celular-perdido": ("personagem-mestre.jpg", "personagem-bloqueio.jpg",
                            "personagem-resolucao.jpg"),
        "links-nuvem": ("personagem-backup.jpg", "personagem-bloqueio.jpg",
                        "personagem-resolucao.jpg"),
        "boleto-falso": ("personagem-pix-alerta.jpg", "personagem-bloqueio.jpg",
                         "personagem-resolucao.jpg"),
        "chaves-acesso": ("personagem-senhas.jpg", "personagem-bloqueio.jpg",
                          "personagem-resolucao.jpg"),
        "celular-aquecendo": ("personagem-mestre.jpg", "personagem-bloqueio.jpg",
                              "personagem-resolucao.jpg"),
        "videochamada-falsa": ("personagem-ligacao.jpg", "personagem-bloqueio.jpg",
                               "personagem-resolucao.jpg"),
        "sessoes-whatsapp-web": ("personagem-senhas.jpg", "personagem-bloqueio.jpg",
                                 "personagem-resolucao.jpg"),
        "mapas-offline-direcao": ("personagem-mestre.jpg", "personagem-backup.jpg",
                                  "personagem-resolucao.jpg"),
        "localizacao-ao-vivo-parar": ("personagem-permissoes.jpg", "personagem-bloqueio.jpg",
                                      "personagem-resolucao.jpg"),
        "android-antigo-venda": ("personagem-backup.jpg", "personagem-senhas.jpg",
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


def app_store_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "LOJA E FONTE OFICIAL", 19)
    rr(draw, (x + 35, y + 112, x + width - 35, y + 238), 18,
       (31, 38, 76), CYAN, 2)
    rr(draw, (x + 53, y + 133, x + 137, y + 217), 18,
       GREEN if safe else PINK)
    text(draw, (x + 82, y + 157), "✓" if safe else "?", 39, NAVY)
    text(draw, (x + 160, y + 135), "DESENVOLVEDOR", 15)
    text(draw, (x + 160, y + 171),
         "VERIFICADO" if safe else "CONFIRA O NOME", 16,
         GREEN if safe else YELLOW)
    stars = 5 if safe else 3 + int(t * 1.4) % 3
    for i in range(5):
        text(draw, (x + 52 + i * 55, y + 286), "★", 30,
             YELLOW if i < stars else (74, 82, 121))
    rr(draw, (x + 35, y + 352, x + width - 35, y + 418), 15,
       (29, 47, 79), GREEN if safe else RED, 3)
    text(draw, (x + 58, y + 371),
         "SITE OFICIAL CONFIRMADO" if safe else "NOME PARECIDO NÃO BASTA",
         15, WHITE)
    pulse(draw, x + width - 72, y + 474, t, GREEN if safe else RED)


def metadata_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "DADOS DA FOTO", 21)
    rr(draw, (x + 35, y + 112, x + 175, y + 286), 16,
       (82, 143, 211), WHITE, 2)
    draw.ellipse((x + 126, y + 132, x + 151, y + 157), fill=YELLOW)
    draw.polygon(((x + 47, y + 269), (x + 90, y + 196),
                  (x + 124, y + 237), (x + 163, y + 176),
                  (x + 166, y + 276)), fill=(30, 86, 96))
    rows = (("LOCALIZAÇÃO", "DESATIVADA" if safe else "ATIVA"),
            ("DATA", "REVISADA"), ("MODELO", "OCULTADO" if safe else "VISÍVEL"))
    for i, (label, value) in enumerate(rows):
        yy = y + 125 + i * 94
        rr(draw, (x + 198, yy, x + width - 32, yy + 70), 13,
           (31, 38, 76), (77, 98, 151), 2)
        text(draw, (x + 214, yy + 10), label, 13, CYAN)
        text(draw, (x + 214, yy + 37), value, 15,
             GREEN if safe else YELLOW)
    rr(draw, (x + 35, y + 442, x + width - 35, y + 510), 17,
       (25, 79, 98), GREEN if safe else RED, 3)
    text(draw, (x + 58, y + 463),
         "METADADOS REVISADOS" if safe else "REVEJA ANTES DE ENVIAR", 16)
    pulse(draw, x + 89, y + 548, t, GREEN if safe else RED)


def audience_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "QUEM PODE VER?", 21)
    options = (("PÚBLICO", RED), ("AMIGOS", YELLOW), ("PRIVADO", GREEN))
    selected = 2 if safe else int(t * 1.1) % 3
    for i, (label, color) in enumerate(options):
        yy = y + 130 + i * 105
        rr(draw, (x + 35, yy, x + width - 35, yy + 78), 18,
           (31, 38, 76), color if i == selected else (77, 98, 151),
           4 if i == selected else 2)
        draw.ellipse((x + 55, yy + 21, x + 91, yy + 57),
                     fill=color if i == selected else (62, 69, 110))
        text(draw, (x + 113, yy + 25), label, 19,
             WHITE if i == selected else (166, 172, 203))
    text(draw, (x + 58, y + 485),
         "COMPARTILHE O MÍNIMO" if safe else "PENSE ANTES DE PUBLICAR",
         16, GREEN if safe else YELLOW)


def folders_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "ORGANIZAR ARQUIVOS", 20)
    labels = ("TRABALHO", "PESSOAL", "RECIBOS", "BACKUP")
    selected = int(t * 1.2) % 4
    for i, label in enumerate(labels):
        sx = x + 35 + (i % 2) * 168
        sy = y + 125 + (i // 2) * 155
        rr(draw, (sx, sy + 20, sx + 145, sy + 116), 16,
           GREEN if safe and i == 3 else (40, 70, 111),
           CYAN if i == selected else (91, 110, 166), 3)
        rr(draw, (sx + 18, sy, sx + 85, sy + 35), 10,
           GREEN if safe and i == 3 else (40, 70, 111))
        text(draw, (sx + 16, sy + 56), label, 14,
             YELLOW if i == selected else WHITE)
        if i == selected:
            pulse(draw, sx + 118, sy + 88, t, GREEN)
    rr(draw, (x + 35, y + 460, x + width - 35, y + 522), 16,
       (27, 74, 91), GREEN, 3)
    text(draw, (x + 58, y + 480),
         "CÓPIA CONFERIDA" if safe else "MOVER PARA A PASTA CERTA", 16)


def transfer_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "PEDIDO URGENTE", 21,
         GREEN if safe else RED)
    rr(draw, (x + 35, y + 125, x + width - 35, y + 240), 18,
       (61, 28, 62), RED if not safe else GREEN, 3)
    text(draw, (x + 60, y + 151),
         "IDENTIDADE CONFIRMADA" if safe else "TRANSFERÊNCIA AGORA?", 18)
    text(draw, (x + 60, y + 194),
         "FORA DO CHAT" if safe else "PARE E CONFIRME", 20,
         GREEN if safe else YELLOW)
    rr(draw, (x + 35, y + 300, x + width - 35, y + 380), 18,
       (31, 38, 76), CYAN, 2)
    text(draw, (x + 62, y + 326), "LIGAR PARA NÚMERO SALVO", 16)
    rr(draw, (x + 35, y + 425, x + 180, y + 493), 18,
       RED if not safe else (57, 67, 102))
    rr(draw, (x + 222, y + 425, x + width - 35, y + 493), 18,
       GREEN)
    text(draw, (x + 74, y + 446), "PARAR", 17)
    text(draw, (x + 250, y + 446), "CONFIRMAR", 17, NAVY)
    pulse(draw, x + (292 if safe else 105), y + 536, t,
          GREEN if safe else RED)


def payment_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "PIX RECEBIDO?", 21)
    rr(draw, (x + 35, y + 120, x + width - 35, y + 238), 18,
       (52, 32, 78), GREEN if safe else RED, 3)
    text(draw, (x + 58, y + 145), "COMPROVANTE", 15, CYAN)
    text(draw, (x + 58, y + 184),
         "NÃO É CONFIRMAÇÃO" if not safe else "CONFERIDO NO BANCO", 19,
         YELLOW if not safe else GREEN)
    text(draw, (x + 35, y + 286), "EXTRATO DA CONTA", 16)
    for i in range(3):
        yy = y + 325 + i * 65
        rr(draw, (x + 35, yy, x + width - 35, yy + 48), 12,
           (31, 38, 76), (77, 98, 151), 2)
        text(draw, (x + 54, yy + 13),
             "CRÉDITO CONFIRMADO" if safe and i == 0 else "MOVIMENTO DA CONTA",
             14, GREEN if safe and i == 0 else WHITE)
    pulse(draw, x + width - 73, y + 530, t, GREEN if safe else RED)


def boleto_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "BOLETO PARA PAGAR", 20)
    rr(draw, (x + 35, y + 115, x + width - 35, y + 225), 18,
       (52, 32, 78), GREEN if safe else RED, 3)
    text(draw, (x + 58, y + 140), "BENEFICIÁRIO", 15, CYAN)
    text(draw, (x + 58, y + 178),
         "NOME CONFERIDO" if safe else "NOME DIFERENTE? PARE", 18,
         GREEN if safe else YELLOW)
    text(draw, (x + 35, y + 270), "LINHA DIGITÁVEL", 16)
    digits = ("34191", "79001", "01043", "51004")
    for i, value in enumerate(digits):
        xx = x + 35 + i * 83
        rr(draw, (xx, y + 310, xx + 72, y + 362), 10,
           (31, 38, 76), (77, 98, 151), 2)
        text(draw, (xx + 11, y + 326), value, 13,
             GREEN if safe else WHITE)
    rr(draw, (x + 35, y + 410, x + width - 35, y + 480), 16,
       (27, 74, 91), GREEN if safe else RED, 3)
    text(draw, (x + 58, y + 433),
         "CONFIRMADO NO APP DO BANCO" if safe else "CONFIRA ANTES DE PAGAR", 15,
         GREEN if safe else YELLOW)
    pulse(draw, x + width - 73, y + 535, t, GREEN if safe else RED)


def passkey_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "CHAVE DE ACESSO", 21)
    rr(draw, (x + 35, y + 116, x + width - 35, y + 245), 18,
       (31, 38, 76), GREEN if safe else CYAN, 3)
    draw.ellipse((x + 65, y + 143, x + 143, y + 221),
                 fill=(43, 78, 105), outline=GREEN if safe else PINK, width=4)
    text(draw, (x + 88, y + 163), "◎", 34, GREEN if safe else YELLOW)
    text(draw, (x + 169, y + 146), "USE ESTE APARELHO", 15)
    text(draw, (x + 169, y + 184),
         "IDENTIDADE CONFIRMADA" if safe else "CONFIRME COM BIOMETRIA", 14,
         GREEN if safe else YELLOW)
    steps = ("SERVIÇO CORRETO", "APARELHO CONFIÁVEL", "RECUPERAÇÃO ATIVA")
    active = 2 if safe else int(t * 1.2) % 3
    for i, label in enumerate(steps):
        yy = y + 292 + i * 70
        rr(draw, (x + 35, yy, x + width - 35, yy + 52), 13,
           GREEN if safe and i <= active else (31, 38, 76),
           GREEN if safe and i <= active else (77, 98, 151), 2)
        text(draw, (x + 55, yy + 16), label, 14,
             NAVY if safe and i <= active else WHITE)
        text(draw, (x + width - 82, yy + 13),
             "✓" if safe and i <= active else "•", 20,
             NAVY if safe and i <= active else CYAN)
    pulse(draw, x + width - 73, y + 535, t, GREEN if safe else PINK)


def sessions_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "APARELHOS CONECTADOS", 18)
    devices = (("CHROME • WINDOWS", "AGORA"),
               ("NAVEGADOR DESCONHECIDO", "ONTEM"),
               ("COMPUTADOR DE CASA", "2 DIAS"))
    active = 1 if not safe else -1
    for i, (name, when) in enumerate(devices):
        yy = y + 120 + i * 105
        danger = i == active
        rr(draw, (x + 35, yy, x + width - 35, yy + 82), 15,
           (60, 28, 67) if danger else (31, 38, 76),
           RED if danger else (77, 98, 151), 3 if danger else 2)
        text(draw, (x + 54, yy + 15), name, 14,
             YELLOW if danger else WHITE)
        text(draw, (x + 54, yy + 48),
             "DESCONECTADO" if safe and i == 1 else when, 13,
             GREEN if safe and i == 1 else CYAN)
    rr(draw, (x + 72, y + 466, x + width - 72, y + 522), 18,
       GREEN if safe else RED)
    text(draw, (x + 133, y + 483),
         "LISTA REVISADA" if safe else "DESCONECTAR", 16, NAVY)
    pulse(draw, x + width - 72, y + 548, t, GREEN if safe else RED)


def offline_map_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "MAPA OFFLINE", 21)
    rr(draw, (x + 35, y + 112, x + width - 35, y + 360), 18,
       (27, 61, 83), CYAN, 3)
    for offset in range(5):
        draw.line((x + 55, y + 155 + offset * 38,
                   x + width - 55, y + 132 + offset * 45),
                  fill=(58, 101, 125), width=3)
    route = [(x + 75, y + 318), (x + 150, y + 252),
             (x + 245, y + 278), (x + 333, y + 158)]
    draw.line(route, fill=GREEN if safe else PINK, width=9, joint="curve")
    pulse(draw, *route[int(t * 1.3) % len(route)], t,
          GREEN if safe else PINK)
    progress = 100 if safe else 25 + int((t * 18) % 65)
    text(draw, (x + 35, y + 397), "ÁREA DA VIAGEM", 15)
    rr(draw, (x + 35, y + 435, x + width - 35, y + 463), 14,
       (31, 38, 76), (77, 98, 151), 2)
    rr(draw, (x + 39, y + 439,
              x + 39 + int((width - 78) * progress / 100), y + 459), 10,
       GREEN if safe else CYAN)
    text(draw, (x + 154, y + 492),
         "DISPONÍVEL SEM INTERNET" if safe else f"BAIXANDO {progress}%", 14,
         GREEN if safe else YELLOW)


def live_location_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "LOCALIZAÇÃO AO VIVO", 19)
    rr(draw, (x + 35, y + 112, x + width - 35, y + 345), 18,
       (27, 61, 83), CYAN, 3)
    cx = x + 201 + int(45 * math.sin(t * 1.1))
    cy = y + 215 + int(35 * math.cos(t * .9))
    draw.line((x + 70, y + 280, x + 165, y + 170,
               x + 260, y + 270, x + 335, y + 145),
              fill=(66, 114, 138), width=5)
    pulse(draw, cx, cy, t, GREEN if safe else PINK)
    text(draw, (x + 55, y + 305),
         "ENVIO ENCERRADO" if safe else "15 MIN RESTANTES", 15,
         GREEN if safe else YELLOW)
    rr(draw, (x + 65, y + 405, x + width - 65, y + 478), 20,
       GREEN if safe else RED)
    text(draw, (x + 128, y + 430),
         "SEM ACESSO ATIVO" if safe else "PARAR AGORA", 17, NAVY)
    text(draw, (x + 83, y + 515),
         "SOMENTE DURANTE O USO" if safe else "REVISE QUEM ACOMPANHA", 15,
         GREEN if safe else CYAN)


def phone_sale_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "PREPARAR PARA VENDA", 19)
    steps = (("FOTOS E ARQUIVOS", "COPIADOS"),
             ("CONTAS E CÓDIGOS", "TESTADOS"),
             ("CONTAS DO APARELHO", "REMOVIDAS"),
             ("RESTAURAÇÃO", "CONCLUÍDA"))
    phase = 3 if safe else int(t * .9) % 4
    for i, (label, result) in enumerate(steps):
        yy = y + 118 + i * 88
        done = i <= phase
        rr(draw, (x + 35, yy, x + width - 35, yy + 67), 14,
           GREEN if safe and done else (31, 38, 76),
           GREEN if done else (77, 98, 151), 3 if i == phase else 2)
        text(draw, (x + 53, yy + 12), label, 14,
             NAVY if safe and done else WHITE)
        text(draw, (x + 53, yy + 38), result if done else "PENDENTE", 12,
             NAVY if safe and done else (GREEN if done else YELLOW))
        text(draw, (x + width - 78, yy + 20), "✓" if done else "•", 22,
             NAVY if safe and done else GREEN)
    text(draw, (x + 72, y + 500),
         "TELA INICIAL CONFIRMADA" if safe else "SÓ RESTAURE DEPOIS DO TESTE", 14,
         GREEN if safe else YELLOW)


def remote_support_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "CONTROLE REMOTO", 21)
    rr(draw, (x + 35, y + 120, x + width - 35, y + 236), 18,
       (31, 38, 76), RED if not safe else GREEN, 3)
    text(draw, (x + 58, y + 144), "COMPARTILHAR TELA", 16)
    text(draw, (x + 58, y + 184),
         "ATIVO" if not safe else "ENCERRADO", 24,
         RED if not safe else GREEN)
    rr(draw, (x + 35, y + 285, x + width - 35, y + 365), 16,
       (61, 28, 62), PINK, 2)
    text(draw, (x + 58, y + 310),
         "NÃO INFORME CÓDIGOS" if not safe else "ACESSO BLOQUEADO", 18)
    rr(draw, (x + 78, y + 425, x + width - 78, y + 500), 22,
       GREEN if safe else RED)
    text(draw, (x + 144, y + 449),
         "PROTEGIDO" if safe else "ENCERRAR", 20, NAVY)
    pulse(draw, x + width // 2, y + 548, t, GREEN if safe else RED)


def lost_phone_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "CELULAR PERDIDO", 21)
    rr(draw, (x + 35, y + 118, x + width - 35, y + 286), 18,
       (30, 78, 98), CYAN, 3)
    draw.line((x + 58, y + 248, x + 326, y + 152), fill=(74, 117, 148), width=6)
    draw.line((x + 75, y + 150, x + 318, y + 252), fill=(74, 117, 148), width=5)
    pulse(draw, x + 205, y + 199, t, GREEN if safe else RED)
    actions = ("LOCALIZAR", "BLOQUEAR", "PROTEGER CONTA")
    active = 2 if safe else int(t * 1.3) % 3
    for i, label in enumerate(actions):
        yy = y + 330 + i * 67
        rr(draw, (x + 35, yy, x + width - 35, yy + 49), 13,
           GREEN if i == active else (31, 38, 76),
           GREEN if i == active else (77, 98, 151), 2)
        text(draw, (x + 58, yy + 14), label, 15,
             NAVY if i == active else WHITE)


def cloud_link_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "LINK DA NUVEM", 21)
    draw.ellipse((x + 88, y + 125, x + 304, y + 260),
                 fill=(53, 100, 145), outline=CYAN, width=4)
    text(draw, (x + 158, y + 164), "☁", 54, WHITE)
    rr(draw, (x + 35, y + 305, x + width - 35, y + 383), 16,
       (31, 38, 76), GREEN if safe else RED, 3)
    text(draw, (x + 58, y + 331),
         "ACESSO RESTRITO" if safe else "QUALQUER PESSOA COM O LINK", 15,
         GREEN if safe else YELLOW)
    rr(draw, (x + 35, y + 425, x + width - 35, y + 493), 16,
       (27, 74, 91), CYAN, 2)
    text(draw, (x + 58, y + 447),
         "EXPIRAÇÃO ATIVADA" if safe else "REVISE A PERMISSÃO", 16)
    pulse(draw, x + width - 73, y + 544, t, GREEN if safe else RED)


def heat_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "TEMPERATURA DO CELULAR", 18)
    level = 52 if safe else 82 + int(8 * abs(math.sin(t * 1.7)))
    color = GREEN if safe else RED
    rr(draw, (x + 72, y + 120, x + 128, y + 375), 28,
       (31, 38, 76), WHITE, 3)
    fill_top = y + 350 - int(210 * min(100, level) / 100)
    rr(draw, (x + 84, fill_top, x + 116, y + 363), 16, color)
    draw.ellipse((x + 62, y + 335, x + 138, y + 411), fill=color)
    text(draw, (x + 177, y + 142), f"{level}%", 44, color)
    text(draw, (x + 177, y + 211),
         "NORMAL" if safe else "MUITO QUENTE", 20,
         GREEN if safe else YELLOW)
    actions = ("RETIRE A CAPA", "FECHE APPS", "PARE DE CARREGAR")
    for i, label in enumerate(actions):
        yy = y + 300 + i * 67
        rr(draw, (x + 177, yy, x + width - 35, yy + 49), 12,
           (31, 38, 76), GREEN if safe and i == 2 else (77, 98, 151), 2)
        text(draw, (x + 193, yy + 14), label, 13)
    pulse(draw, x + width - 72, y + 535, t, color)


def video_call_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 55), "VIDEOCHAMADA", 21)
    rr(draw, (x + 35, y + 116, x + width - 35, y + 350), 18,
       (36, 48, 88), CYAN, 3)
    draw.ellipse((x + 135, y + 142, x + 267, y + 274),
                 fill=(79, 61, 114), outline=PINK, width=4)
    text(draw, (x + 178, y + 178), "?", 48, YELLOW)
    rr(draw, (x + 260, y + 264, x + 342, y + 332), 14,
       (24, 31, 65), GREEN if safe else RED, 2)
    text(draw, (x + 286, y + 282), "✓" if safe else "!", 28,
         GREEN if safe else RED)
    rr(draw, (x + 35, y + 395, x + width - 35, y + 468), 16,
       (31, 38, 76), GREEN if safe else RED, 3)
    text(draw, (x + 58, y + 420),
         "CONFIRMADO FORA DA CHAMADA" if safe else "IMAGEM TAMBÉM PODE ENGANAR",
         14, GREEN if safe else YELLOW)
    pulse(draw, x + width // 2, y + 535, t, GREEN if safe else RED)


def theft_protection_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 52), "PROTEÇÃO CONTRA ROUBO", 18)
    rows = (
        ("DETECÇÃO DE ROUBO", True),
        ("BLOQUEIO OFF-LINE", True),
        ("BLOQUEIO REMOTO", safe),
    )
    for index, (label, enabled) in enumerate(rows):
        yy = y + 125 + index * 105
        rr(draw, (x + 32, yy, x + width - 32, yy + 79), 15,
           (30, 39, 77), GREEN if enabled else (90, 99, 133), 2)
        text(draw, (x + 50, yy + 19), label, 14,
             GREEN if enabled else WHITE)
        tx = x + width - 105
        rr(draw, (tx, yy + 21, tx + 58, yy + 53), 16,
           GREEN if enabled else (76, 82, 112))
        knob_x = tx + (31 if enabled else 3)
        draw.ellipse((knob_x, yy + 24, knob_x + 26, yy + 50),
                     fill=WHITE)
    rr(draw, (x + 32, y + 465, x + width - 32, y + 535), 14,
       (24, 58, 76), GREEN if safe else CYAN, 3)
    text(draw, (x + 52, y + 489),
         "CELULAR BLOQUEADO" if safe else "RECURSOS PREPARADOS",
         15, GREEN if safe else CYAN)
    pulse(draw, x + width - 63, y + 500, t,
          GREEN if safe else CYAN)


def privacy_dashboard_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 52), "PAINEL DE PRIVACIDADE", 18)
    labels = (("CÂMERA", PINK), ("MICROFONE", CYAN),
              ("LOCALIZAÇÃO", YELLOW))
    for index, (label, color) in enumerate(labels):
        yy = y + 125 + index * 106
        rr(draw, (x + 30, yy, x + width - 30, yy + 80), 14,
           (28, 37, 76), color, 2)
        text(draw, (x + 48, yy + 17), label, 14, color)
        line_x = x + 185
        draw.line((line_x, yy + 49, x + width - 55, yy + 49),
                  fill=(82, 94, 141), width=4)
        marker = line_x + int((width - 270) *
                              ((math.sin(t * 1.4 + index) + 1) / 2))
        draw.ellipse((marker - 8, yy + 41, marker + 8, yy + 57),
                     fill=GREEN if safe else color)
    rr(draw, (x + 30, y + 469, x + width - 30, y + 540), 14,
       (24, 58, 76), GREEN if safe else RED, 3)
    text(draw, (x + 49, y + 493),
         "ACESSO AJUSTADO" if safe else "REVISE O HORÁRIO",
         16, GREEN if safe else YELLOW)


def lockscreen_notification_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 48), "TELA BLOQUEADA", 18)
    text(draw, (x + 143, y + 103), "18:42", 40, WHITE)
    cards = ("BANCO", "MENSAGENS", "E-MAIL")
    for index, label in enumerate(cards):
        yy = y + 190 + index * 91
        rr(draw, (x + 30, yy, x + width - 30, yy + 66), 14,
           (33, 42, 80), GREEN if safe else PINK, 2)
        text(draw, (x + 50, yy + 11), label, 13,
             GREEN if safe else CYAN)
        detail = "CONTEÚDO OCULTO" if safe else (
            "CÓDIGO 482901" if index == 0 else "MENSAGEM VISÍVEL")
        text(draw, (x + 50, yy + 35), detail, 14,
             GREEN if safe else YELLOW)
    rr(draw, (x + 30, y + 497, x + width - 30, y + 548), 13,
       (23, 58, 75), GREEN if safe else RED, 3)
    text(draw, (x + 57, y + 514),
         "PROTEGIDO ATÉ DESBLOQUEAR" if safe else "DADOS EXPOSTOS",
         14, GREEN if safe else RED)


def play_protect_ui(draw, t, safe=False):
    x, y, width, _ = phone(draw)
    text(draw, (x + 35, y + 50), "GOOGLE PLAY PROTECT", 18)
    cx, cy, radius = x + width // 2, y + 220, 92
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius),
                 outline=(64, 77, 126), width=12)
    progress = 1.0 if safe else (t * .18) % 1.0
    for step in range(max(1, int(progress * 24))):
        angle = -math.pi / 2 + step / 24 * 2 * math.pi
        px = cx + int(radius * math.cos(angle))
        py = cy + int(radius * math.sin(angle))
        draw.ellipse((px - 6, py - 6, px + 6, py + 6),
                     fill=GREEN if safe else CYAN)
    text(draw, (cx - 34, cy - 20), "✓" if safe else "…", 44,
         GREEN if safe else CYAN)
    rr(draw, (x + 32, y + 355, x + width - 32, y + 430), 15,
       (30, 39, 77), GREEN if safe else YELLOW, 3)
    text(draw, (x + 54, y + 379),
         "NENHUM APP NOCIVO" if safe else "VERIFICANDO APLICATIVOS",
         14, GREEN if safe else YELLOW)
    rr(draw, (x + 32, y + 462, x + width - 32, y + 535), 15,
       (24, 58, 76), GREEN if safe else RED, 3)
    text(draw, (x + 54, y + 486),
         "PROTEÇÃO ATIVA" if safe else "ALERTA EM ANÁLISE",
         15, GREEN if safe else RED)


def topic_ui(draw, t, topic_id, heading, safe=False):
    heading = heading.upper()
    if topic_id == "aplicativos-falsos":
        if any(word in heading for word in ("DESENVOLVEDOR", "AVALIAÇÕES", "FONTE")):
            app_store_ui(draw, t, safe)
        else:
            account_ui(draw, t, safe)
    elif topic_id == "privacidade-fotos":
        if "LOCALIZAÇÃO" in heading:
            metadata_ui(draw, t, safe)
        elif "QUEM VERÁ" in heading:
            audience_ui(draw, t, safe)
        else:
            gallery_ui(draw, t, safe)
    elif topic_id == "organizacao-arquivos":
        folders_ui(draw, t, safe)
    elif topic_id == "voz-falsa":
        if any(word in heading for word in ("LINKS", "TRANSFERÊNCIAS")):
            transfer_ui(draw, t, safe)
        else:
            call_ui(draw, t, safe)
    elif topic_id == "comprovante-pix-falso":
        payment_ui(draw, t, safe)
    elif topic_id == "suporte-remoto":
        remote_support_ui(draw, t, safe)
    elif topic_id == "celular-perdido":
        lost_phone_ui(draw, t, safe)
    elif topic_id == "links-nuvem":
        cloud_link_ui(draw, t, safe)
    elif topic_id == "boleto-falso":
        boleto_ui(draw, t, safe)
    elif topic_id == "chaves-acesso":
        passkey_ui(draw, t, safe)
    elif topic_id == "celular-aquecendo":
        heat_ui(draw, t, safe)
    elif topic_id == "videochamada-falsa":
        video_call_ui(draw, t, safe)
    elif topic_id == "sessoes-whatsapp-web":
        sessions_ui(draw, t, safe)
    elif topic_id == "mapas-offline-direcao":
        offline_map_ui(draw, t, safe)
    elif topic_id == "localizacao-ao-vivo-parar":
        live_location_ui(draw, t, safe)
    elif topic_id == "android-antigo-venda":
        phone_sale_ui(draw, t, safe)
    elif topic_id == "protecao-roubo-android":
        theft_protection_ui(draw, t, safe)
    elif topic_id == "painel-privacidade-android":
        privacy_dashboard_ui(draw, t, safe)
    elif topic_id == "notificacoes-tela-bloqueio":
        lockscreen_notification_ui(draw, t, safe)
    elif topic_id == "verificacao-play-protect":
        play_protect_ui(draw, t, safe)
    else:
        generic_result(draw, heading, safe)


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
    elif kind in (
            "gallery_action", "account_action", "payment_check",
            "theft_protection_toggles", "privacy_dashboard_timeline",
            "lockscreen_message_exposure", "sensitive_content_toggle",
            "suspicious_app_prompt", "play_protect_scan_animation"):
        topic_ui(draw, global_t, topic_id, scene["heading"], False)
    elif kind in (
            "protected_file", "security_result", "device_result",
            "remote_lock_confirmation", "permission_change_confirmation",
            "redacted_notification_result", "scan_result_and_action"):
        topic_ui(draw, global_t, topic_id, scene["heading"], True)
    elif kind in ("phone_demonstration",):
        # Keep generic plan beats tied to the episode. A call screen belongs
        # only to voice-cloning stories; reusing it elsewhere is a visual
        # continuity error that a codec-only gate cannot detect.
        topic_ui(draw, global_t, topic_id, scene["heading"], False)
    elif kind in ("phone_confirmation",):
        topic_ui(draw, global_t, topic_id, scene["heading"], True)
    elif kind in ("phone_settings",):
        topic_ui(draw, global_t, topic_id, scene["heading"], False)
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
