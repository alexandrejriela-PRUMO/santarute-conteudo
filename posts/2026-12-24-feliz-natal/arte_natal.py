"""Duas propostas de Natal fora do modelo padrão (cores e fontes da Santa Rute)."""
import sys, math, random, importlib.util
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import cairosvg, io

REPO = "/home/claude/santarute-conteudo"
spec = importlib.util.spec_from_file_location("r", REPO + "/sistema/render.py")
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
W, H = r.W, r.H
OUT = sys.argv[1]
FOTO = REPO + "/fotos/natal-campo-gado.jpg"


def centro(d, y, texto, f, cor):
    w = d.textlength(texto, font=f)
    d.text(((W - w) / 2, y), texto, font=f, fill=cor)


# ---------------- Proposta A: árvore de folhas da logo ----------------
def leaf(cx, cy, L, ang, cor, veia):
    """Folha (como as da logo) com nervura, apontando no ângulo `ang` (graus, 0 = para cima)."""
    a = L * 0.42
    return (f'<g transform="translate({cx},{cy}) rotate({ang})">'
            f'<path d="M0,0 C{a},{-L*0.25} {a*0.9},{-L*0.8} 0,{-L} C{-a*0.9},{-L*0.8} {-a},{-L*0.25} 0,0 Z" fill="{cor}"/>'
            f'<path d="M0,{-L*0.06} Q{L*0.05},{-L*0.5} 0,{-L*0.9}" stroke="{veia}" stroke-width="{L*0.035}" fill="none" stroke-linecap="round"/>'
            '</g>')


def arvore_svg():
    random.seed(4)
    greens = ["#008C34", "#007A2E", "#2E9E4F", "#14743A", "#4DAA5C"]
    parts = []
    cx, topo, base = 540, 250, 840
    linhas = 7
    for i in range(linhas):
        t = i / (linhas - 1)
        y = topo + 60 + t * (base - topo - 60)
        meia = 40 + t * 250
        if i == 0: continue
        n = 2 + i
        L = 92 + t * 40
        for k in range(n):
            u = k / (n - 1) if n > 1 else 0.5
            if n == 1: x, ang = cx, 0
            if n > 1:
                x = cx - meia + u * 2 * meia
                ang = (u - 0.5) * 150 + random.uniform(-8, 8)  # folhas abrem para os lados
            parts.append(leaf(x, y + L * 0.45, L, ang + 180 if False else ang, random.choice(greens), "#F5F0E5"))
    # tronco marrom (terra)
    parts.insert(0, f'<rect x="{cx-26}" y="{base+30}" width="52" height="70" rx="10" fill="#663300"/>')
    # enfeites dourados
    random.seed(11)
    for _ in range(16):
        t = random.uniform(0.15, 1)
        y = topo + 80 + t * (base - topo - 60)
        meia = 40 + t * 230
        x = cx + random.uniform(-meia * 0.85, meia * 0.85)
        rr = random.choice([9, 11, 13])
        parts.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr}" fill="#CC9933"/>'
                     f'<circle cx="{x-rr*0.3:.0f}" cy="{y-rr*0.3:.0f}" r="{rr*0.3:.1f}" fill="#F3DCA0"/>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{"".join(parts)}</svg>'
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert("RGBA")


def proposta_arvore():
    im = r.papel()
    # brilho dourado suave atrás da estrela
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse([540 - 150, 190, 540 + 150, 400], fill=150)
    glow = Image.new("RGBA", (W, H), (255, 228, 150, 255)); glow.putalpha(m.filter(ImageFilter.GaussianBlur(55)))
    im.alpha_composite(glow)
    im.alpha_composite(arvore_svg())
    # estrela = símbolo da logo (engrenagem + folhas) em dourado
    est = r.simbolo(150, r.OURO, 1.0)
    im.alpha_composite(est, (540 - est.width // 2, 225))
    d = ImageDraw.Draw(im)
    centro(d, 960, "Feliz Natal", r.font(r.SERIF_BI, 128), r.VERDE_ESC)
    centro(d, 1118, "Que 2027 brote forte no seu campo.", r.font(r.SANS_R, 40), r.TEXTO)
    # filete e assinatura
    d.line([(W / 2 - 60, 1192), (W / 2 + 60, 1192)], fill=r.OURO, width=3)
    centro(d, 1215, "Fernanda e Alexandre · Santa Rute Engenharia Rural", r.font(r.SANS_M, 28), r.MARROM)
    return im


# ---------------- Proposta B: o sol do campo vira a estrela ----------------
def brilho_estrela(im, cx, cy, R):
    """Estrela de quatro pontas em linhas finas douradas sobre o sol."""
    lay = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    s = 2
    for ang, comp, larg in [(0, R, 7), (90, R, 7), (45, R * 0.45, 4), (135, R * 0.45, 4)]:
        for sinal in (1, -1):
            a = math.radians(ang)
            x2, y2 = cx + sinal * comp * math.sin(a), cy - sinal * comp * math.cos(a)
            px, py = math.cos(a) * larg, math.sin(a) * larg
            d.polygon([((cx + px) * s, (cy + py) * s), ((cx - px) * s, (cy - py) * s), (x2 * s, y2 * s)],
                      fill=(255, 246, 214, 235))
    lay = lay.resize((W, H), Image.LANCZOS)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse([cx - 60, cy - 60, cx + 60, cy + 60], fill=170)
    g = Image.new("RGBA", (W, H), (255, 244, 210, 255)); g.putalpha(m.filter(ImageFilter.GaussianBlur(25)))
    im.alpha_composite(g)


def proposta_sol():
    foto = ImageOps.fit(Image.open(FOTO).convert("RGB"), (W, H), Image.LANCZOS, centering=(0.5, 0.5))
    foto = foto.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    im = foto.convert("RGBA")
    # céu: leve véu claro no topo só para o texto respirar (sem escurecer)
    veu = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(veu)
    for y in range(0, 420):
        for x0 in range(0, 560, 8):  # véu só do lado do texto, longe do sol
            dv.rectangle([x0, y, x0 + 8, y], fill=int(70 * (1 - y / 420) * (1 - x0 / 560)))
    im = Image.composite(Image.new("RGBA", (W, H), (20, 58, 34, 255)), im, veu)
    # sol vira estrela (sol da foto em ~ (778, 228) após o ajuste)
    sx, sy = 778, 228
    brilho_estrela(im, sx, sy, 230)
    d = ImageDraw.Draw(im)
    # título no céu
    f1 = r.font(r.SERIF_BI, 118)
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sombra)
    ds.text((74, 84), "Feliz", font=f1, fill=(20, 40, 20, 140))
    ds.text((74, 204), "Natal", font=f1, fill=(20, 40, 20, 140))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    d.text((70, 78), "Feliz", font=f1, fill=(255, 250, 238))
    d.text((70, 198), "Natal", font=f1, fill=r.OURO_CLARO)
    # cartão creme, centrado e institucional
    card_h = 400
    y0 = H - card_h - 50
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dc = ImageDraw.Draw(card)
    dc.rounded_rectangle([50 + 4, y0 + 12, W - 50 + 4, H - 50 + 12], radius=36, fill=(40, 30, 10, 80))
    im.alpha_composite(card.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([50, y0, W - 50, H - 50], radius=36, fill=r.CREME + (248,))
    d.rounded_rectangle([50, y0, W - 50, y0 + 10], radius=5, fill=r.OURO)
    # filete dourado fino por dentro (moldura de convite)
    d.rounded_rectangle([72, y0 + 30, W - 72, H - 72], radius=24, outline=r.OURO_CLARO, width=2)
    fv = r.font(r.SERIF_I, 38)
    centro(d, y0 + 46, "Que a estrela de Natal clareie o pago,", fv, r.VERDE_ESC)
    centro(d, y0 + 92, "traga paz à querência e fartura em nossas vidas.", fv, r.VERDE_ESC)
    # ornamento: linha, losango, linha
    cy = y0 + 152
    d.line([(W / 2 - 130, cy), (W / 2 - 18, cy)], fill=r.OURO, width=2)
    d.line([(W / 2 + 18, cy), (W / 2 + 130, cy)], fill=r.OURO, width=2)
    d.polygon([(W / 2, cy - 9), (W / 2 + 9, cy), (W / 2, cy + 9), (W / 2 - 9, cy)], fill=r.OURO)
    lg = r.logo("cor", 142)
    im.alpha_composite(lg, (int((W - lg.width) / 2), y0 + 176))
    d = ImageDraw.Draw(im)
    centro(d, y0 + 332, "Tradição que inspira confiança.", r.font(r.SERIF_I, 28), r.MARROM)
    return im


for nome, fn in [("B_sol", proposta_sol)]:
    fn().convert("RGB").save(f"{OUT}/natal_{nome}.jpg", quality=93)
    print(nome)
