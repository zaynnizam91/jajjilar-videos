import cairocffi as cairo, math
from PIL import Image
bg = Image.open('banner_bg.jpg').convert('RGB')
left = bg.crop((300, 0, 2560, 1440))
edge = bg.crop((1960, 0, 2560, 1440)).resize((900, 1440), Image.LANCZOS)
out = Image.new('RGB', (2560, 1440)); out.paste(left.crop((0, 0, 1660, 1440)), (0, 0)); out.paste(edge, (1660, 0))
out.save('banner_tmp.png')
surf = cairo.ImageSurface.create_from_png('banner_tmp.png'); c = cairo.Context(surf)
c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
def hexc(h): h = h.lstrip('#'); return [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
def draw(word, cx, y, size, cols, wave=10, lw=22):
    c.set_font_size(size)
    adv = [c.text_extents(l)[4] for l in word]; x = cx - sum(adv)/2
    for i, (l, a) in enumerate(zip(word, adv)):
        yy = y + wave*math.sin(i*1.1)
        col = cols[i % len(cols)]
        for p in range(3):
            c.save(); c.move_to(x + (5 if p == 0 else 0), yy + (8 if p == 0 else 0)); c.text_path(l); c.set_line_join(cairo.LINE_JOIN_ROUND)
            if p == 0: c.set_source_rgba(.25, .1, .3, .3); c.set_line_width(lw); c.stroke_preserve(); c.fill()
            elif p == 1: c.set_source_rgb(1, 1, 1); c.set_line_width(lw); c.stroke()
            else: c.set_source_rgb(*hexc(col)); c.fill()
            c.restore()
        x += a
draw('Jajjilar', 1680, 720, 170, ['#ff3d7f', '#ffb020', '#3ec1ff', '#7bdc5a', '#b77bff'])
draw('Har kuni yangi multik!', 1680, 850, 62, ['#ff3d7f'], wave=0, lw=14)
surf.write_to_png('Jajjilar_banner.png')
Image.open('Jajjilar_banner.png').convert('RGB').save('Jajjilar_banner.jpg', quality=92)
im = Image.open('Jajjilar_banner.jpg'); im.resize((1280, 720)).save('bprev.jpg')
