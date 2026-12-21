"""M News post card (1080x1350, dark + yellow).
Usage:  python3 mnews_card.py spec.json out.jpg
spec.json: {"tag":"OB-HAVO","date":"21-dekabr, 2026","emoji":"❄️",
            "line1":"Bugun qor yoğadi,","line2":"şamol kuçayadi",
            "stats":[["21–22","dekabr: qor"],["13–18 m/s","şamol"],["Sariq","magnit böroni"]],
            "source":"Manba: Özgidromet"}
"""
import json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = "/usr/share/fonts/opentype/inter/"
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
W2, H2 = 1080, 1350
BG1, BG2 = (14, 14, 22), (32, 32, 50); Y = (255, 190, 40); WH = (255, 255, 255); MU = (185, 185, 205)

def emoji(img, ch, cx, cy, size):
    t = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((80, 80), ch, font=EMO, embedded_color=True, anchor="mm")
    t = t.resize((int(160 * size / 109),) * 2, Image.LANCZOS)
    img.alpha_composite(t, (int(cx - t.width / 2), int(cy - t.height / 2)))

def card(fn, tag, date, emo, l1, l2, stats, src):
    im = Image.new("RGBA", (W2, H2)); d = ImageDraw.Draw(im)
    for y in range(H2):
        t = y / H2; d.line([0, y, W2, y], fill=tuple(int(BG1[i] * (1 - t) + BG2[i] * t) for i in range(3)))
    g = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([290, 140, 790, 620], fill=(255, 190, 40, 40))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(110))); d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 36, 270, 96], 30, fill=Y); d.text((165, 66), "M NEWS", font=font("Black", 32), fill=BG1, anchor="mm")
    tw = d.textlength(tag, font=font("Black", 28)) + 60
    d.rounded_rectangle([290, 36, 290 + tw, 96], 30, fill=(120, 120, 150)); d.text((290 + tw / 2, 66), tag, font=font("Black", 28), fill=WH, anchor="mm")
    d.text((W2 - 60, 66), date, font=font("Bold", 28), fill=WH, anchor="rm")
    emoji(im, emo, 540, 380, 230)
    d = ImageDraw.Draw(im)
    for i, (t, c) in enumerate([(l1, WH), (l2, Y)]):
        f = font("Black", 74)
        while d.textlength(t, font=f) > 960: f = font("Black", f.size - 4)
        d.text((60, 660 + i * 92), t, font=f, fill=c, anchor="lm")
    n = len(stats); bw = (960 - (n - 1) * 24) / n
    for i, (big, lab) in enumerate(stats):
        x = 60 + i * (bw + 24)
        d.rounded_rectangle([x, 880, x + bw, 1120], 28, fill=(34, 34, 52), outline=(255, 190, 40), width=3)
        f = font("Black", 64)
        while d.textlength(big, font=f) > bw - 40: f = font("Black", f.size - 4)
        d.text((x + bw / 2, 975), big, font=f, fill=Y, anchor="mm")
        f2 = font("SemiBold", 30); words = lab.split(); lines = []; cur = ""
        for w in words:
            if d.textlength((cur + " " + w).strip(), font=f2) > bw - 30: lines.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        lines.append(cur)
        for j, l in enumerate(lines[:2]): d.text((x + bw / 2, 1050 + j * 36), l, font=f2, fill=MU, anchor="mm")
    d.text((60, 1190), src, font=font("Medium", 28), fill=MU, anchor="lm")
    d.line([60, 1230, W2 - 60, 1230], fill=(70, 70, 95), width=2)
    d.text((60, 1285), "M News", font=font("Bold", 36), fill=Y, anchor="lm")
    d.text((W2 - 60, 1285), tag.capitalize(), font=font("Medium", 34), fill=MU, anchor="rm")
    im.convert("RGB").save(fn, quality=92)

if __name__ == "__main__":
    s = json.load(open(sys.argv[1]))
    card(sys.argv[2], s["tag"], s["date"], s["emoji"], s["line1"], s["line2"], s["stats"], s["source"])
