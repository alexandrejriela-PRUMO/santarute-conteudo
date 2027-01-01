"""Ano Novo 2027, fora do modelo padrão (mesma linha do cartão de Natal).
A: foto enviada pelo Alexandre (arco-íris depois da chuva). B: reserva sem foto, só tipografia."""
import sys, importlib.util
from PIL import Image, ImageDraw, ImageFilter, ImageOps

REPO = "/home/claude/santarute-conteudo"
spec = importlib.util.spec_from_file_location("r", REPO + "/sistema/render.py")
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
W, H = r.W, r.H
OUT = sys.argv[1]
FOTO = OUT + "/foto_enviada.webp"

L1, L2 = "Surpresa boa, só a chuva.", "O resto, a gente deixa em dia."


def centro(d, y, t, f, cor):
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=cor)


def texto_sombra(im, xy, t, f, cor, s=(20, 40, 20, 150)):
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 4, xy[1] + 6), t, font=f, fill=s)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text(xy, t, font=f, fill=cor)


def cartao(im, y0, card_h):
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle([54, y0 + 12, W - 46, y0 + card_h + 12], radius=36, fill=(40, 30, 10, 80))
    im.alpha_composite(card.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([50, y0, W - 50, y0 + card_h], radius=36, fill=r.CREME + (250,))
    d.rounded_rectangle([50, y0, W - 50, y0 + 10], radius=5, fill=r.OURO)
    d.rounded_rectangle([72, y0 + 30, W - 72, y0 + card_h - 22], radius=24, outline=r.OURO_CLARO, width=2)
    centro(d, y0 + 50, L1, r.font(r.SERIF_BI, 52), r.VERDE_ESC)
    centro(d, y0 + 120, L2, r.font(r.SERIF_I, 38), r.VERDE)
    cy = y0 + 188
    d.line([(W / 2 - 130, cy), (W / 2 - 18, cy)], fill=r.OURO, width=2)
    d.line([(W / 2 + 18, cy), (W / 2 + 130, cy)], fill=r.OURO, width=2)
    d.polygon([(W / 2, cy - 9), (W / 2 + 9, cy), (W / 2, cy + 9), (W / 2 - 9, cy)], fill=r.OURO)
    lg = r.logo("cor", 130)
    im.alpha_composite(lg, (int((W - lg.width) / 2), y0 + 210))
    centro(ImageDraw.Draw(im), y0 + 366, "Tradição que inspira confiança.", r.font(r.SERIF_I, 28), r.MARROM)


def proposta_foto():
    src = Image.open(FOTO).convert("RGB")
    fh = H
    fw = round(src.width * fh / src.height)
    src = src.resize((fw, fh), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
    x0 = 1150  # janela que guarda o arco-íris à direita e as duas colheitadeiras da frente
    foto = src.crop((x0, 0, x0 + W, fh))
    im = r.papel().convert("RGBA")
    im.paste(foto, (0, 0))
    # véu verde-escuro suave só no alto à esquerda para o título respirar
    veu = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(veu)
    for y in range(0, 330):
        dv.line([(0, y), (W, y)], fill=int(110 * (1 - y / 330)))
    mask_x = Image.linear_gradient("L").rotate(90).resize((W, H))  # mais forte à esquerda
    veu = Image.composite(veu, Image.new("L", (W, H), 0), mask_x)
    im = Image.composite(Image.new("RGBA", (W, H), (20, 58, 34, 255)), im, veu)
    f = r.font(r.SERIF_BI, 128)
    texto_sombra(im, (70, 48), "Feliz", f, (255, 250, 238))
    xf = 70 + ImageDraw.Draw(im).textlength("Feliz ", font=f)
    texto_sombra(im, (xf, 48), "2027", f, r.OURO_CLARO)
    cartao(im, H - 430 - 46, 430)
    return im


def proposta_tipo():
    im = r.papel().convert("RGBA")
    r.marca_dagua(im)
    r.por_logo(im)
    d = ImageDraw.Draw(im)
    d.text((70, 350), "Feliz", font=r.font(r.SERIF_BI, 130), fill=r.VERDE_ESC)
    d.text((62, 420), "2027", font=r.font(r.SERIF_XB, 300), fill=r.OURO)
    d.text((70, 830), L1, font=r.font(r.SERIF_BI, 60), fill=r.VERDE_ESC)
    d.text((70, 915), L2, font=r.font(r.SANS_R, 40), fill=r.TEXTO)
    r.linha_marrom(d, 70, 1010)
    d.text((70, 1050), "Tradição que inspira confiança.", font=r.font(r.SERIF_I, 34), fill=r.MARROM)
    r.faixa(d, "Santa Rute · Engenharia Rural", "WhatsApp " + r.WHATSAPP)
    return im


for nome, fn in [("A_foto", proposta_foto), ("B_sem_foto", proposta_tipo)]:
    fn().convert("RGB").save(f"{OUT}/ano_novo_{nome}.jpg", quality=93)
    print(nome)
