import cairocffi as cairo, math
from PIL import Image
S = 800
ch = Image.open('logo_chars.png'); ch = ch.crop(ch.getbbox())
w = 560; ch = ch.resize((w, int(ch.height*w/ch.width)), Image.LANCZOS)
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(surf)
g = cairo.RadialGradient(S/2, S*0.42, 40, S/2, S/2, S*0.62)
g.add_color_stop_rgb(0, 1, .93, .55); g.add_color_stop_rgb(.6, 1, .72, .30); g.add_color_stop_rgb(1, .98, .45, .45)
c.set_source(g); c.paint()
# sun rays
c.save(); c.translate(S/2, S*0.42)
for i in range(16):
    c.rotate(math.pi*2/16)
    c.move_to(0, 0); c.line_to(S, -70); c.line_to(S, 70); c.close_path()
    c.set_source_rgba(1, 1, 1, .13 if i % 2 else 0); c.fill()
c.restore()
# soft hill
c.arc(S/2, S*1.35, S*0.78, 0, 2*math.pi); c.set_source_rgb(.45, .8, .35); c.fill()
surf.write_to_png('logo_bg.png')
bg = Image.open('logo_bg.png').convert('RGBA')
bg.alpha_composite(ch, ((S - ch.width)//2, 95))
bg.save('logo_tmp.png')
# text
surf = cairo.ImageSurface.create_from_png('logo_tmp.png'); c = cairo.Context(surf)
c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
word = 'Jajjilar'; cols = ['#ff3d7f', '#ffb020', '#3ec1ff', '#7bdc5a', '#b77bff', '#ff3d7f', '#ffb020', '#3ec1ff']
size = 150; c.set_font_size(size)
adv = [c.text_extents(ch_)[4] for ch_ in word]; total = sum(adv)
x = S/2 - total/2; y = 640
def hexc(h): h = h.lstrip('#'); return [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
for i, (l, a) in enumerate(zip(word, adv)):
    yy = y + 14*math.sin(i*1.1)
    for pass_ in range(3):
        c.save(); c.move_to(x + (6 if pass_ == 0 else 0), yy + (9 if pass_ == 0 else 0)); c.text_path(l)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        if pass_ == 0: c.set_source_rgba(.25, .1, .3, .35); c.set_line_width(26); c.stroke_preserve(); c.fill()
        elif pass_ == 1: c.set_source_rgb(1, 1, 1); c.set_line_width(26); c.stroke()
        else: c.set_source_rgb(*hexc(cols[i])); c.fill()
        c.restore()
    x += a
surf.write_to_png('Jajjilar_logo.png')
