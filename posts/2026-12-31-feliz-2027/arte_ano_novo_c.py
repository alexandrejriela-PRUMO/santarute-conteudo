"""Ano Novo 2027, versão C: no modelo da marca (creme, serifa, número dourado, faixa verde)."""
import sys, importlib.util
from PIL import ImageDraw
REPO = "/home/claude/santarute-conteudo"
spec = importlib.util.spec_from_file_location("r", REPO + "/sistema/render.py")
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
OUT = sys.argv[1]

TITULO = "Obrigado por confiar o seu chão a nós."
DEST = ["seu", "chão"]
SUB = "Que 2027 traga chuva na medida, terra fértil e paz para produzir."

im = r.papel(); r.marca_dagua(im); r.por_logo(im); d = ImageDraw.Draw(im)
fs = r.font(r.SANS_R, 40)
h = 230 + r.altura_titulo(d, TITULO, 86, 850) + 60 + r.altura(d, SUB, fs, 900, 1.42)
y0 = max(300, 250 + (r.H - r.FAIXA - 250 - h) // 2)
r.rotulo(d, 70, y0, "Feliz Ano Novo")
d.text((62, y0 + 30), "2027", font=r.font(r.SERIF_XB, 170), fill=r.OURO)
y = r.titulo(d, 70, y0 + 270, TITULO, 86, 850, DEST)
r.linha_marrom(d, 70, y + 28)
r.bloco(d, 70, y + 64, SUB, fs, r.TEXTO, 900, 1.42)
r.faixa(d, "Santa Rute · Engenharia Rural", "WhatsApp " + r.WHATSAPP)
im.convert("RGB").save(f"{OUT}/ano_novo_C_modelo.jpg", quality=93)
