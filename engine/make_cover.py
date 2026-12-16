"""Reel cover: python3 make_cover.py <frame.jpg> <out.jpg> "<Title>" "<hook>" [crop_x_center 0..1]"""
import cairocffi as cairo, cv2, numpy as np, math, sys
W, H = 1080, 1920
src, out, title, hook = sys.argv[1:5]
cx = float(sys.argv[5]) if len(sys.argv) > 5 else .5
img = cv2.imread(src); h, w = img.shape[:2]
if w > h:   # horizontal frame: crop a 9:16 window
    cw = int(h*9/16); x0 = int(clamp := max(0, min(w - cw, cx*w - cw/2))); img = img[:, x0:x0+cw]
img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
img = cv2.filter2D(img, -1, np.array([[0, -.25, 0], [-.25, 2, -.25], [0, -.25, 0]], np.float32))
# soft darkening behind the title area for contrast
yy = np.linspace(0, 1, H)[:, None, None]
shade = 1 - .38*np.clip((yy - .55)/.3, 0, 1)*np.clip((.95 - yy)/.1, 0, 1)
img = (img*shade).clip(0, 255).astype(np.uint8)
cv2.imwrite('/tmp/cover_bg.png', img)
surf = cairo.ImageSurface.create_from_png('/tmp/cover_bg.png'); c = cairo.Context(surf)
def hexc(hh): hh = hh.lstrip('#'); return [int(hh[i:i+2], 16)/255 for i in (0, 2, 4)]
def font(size): c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
def letters(word, cx_, y, size, cols, lw=24, wave=10):
    font(size); adv = [c.text_extents(l)[4] for l in word]; tot = sum(adv)
    if tot > 980: size = size*980/tot; font(size); adv = [c.text_extents(l)[4] for l in word]; tot = sum(adv)
    x = cx_ - tot/2
    for i, (l, a) in enumerate(zip(word, adv)):
        y_ = y + wave*math.sin(i*1.1)
        for p in range(3):
            c.save(); c.move_to(x + (6 if p == 0 else 0), y_ + (10 if p == 0 else 0)); c.text_path(l); c.set_line_join(cairo.LINE_JOIN_ROUND)
            if p == 0: c.set_source_rgba(.15, .05, .25, .45); c.set_line_width(lw); c.stroke_preserve(); c.fill()
            elif p == 1: c.set_source_rgb(1, 1, 1); c.set_line_width(lw); c.stroke()
            else: c.set_source_rgb(*hexc(cols[i % len(cols)])); c.fill()
            c.restore()
        x += a
    return size
def rr(x, y, w_, h_, r):
    c.new_sub_path(); c.arc(x+w_-r, y+r, r, -math.pi/2, 0); c.arc(x+w_-r, y+h_-r, r, 0, math.pi/2)
    c.arc(x+r, y+h_-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()
COLS = ['#ff3d7f', '#ffb020', '#3ec1ff', '#7bdc5a', '#b77bff']
# channel badge (top of the safe area)
logo = cairo.ImageSurface.create_from_png('/home/claude/m3d/Jajjilar_logo.png')
c.save(); c.translate(W/2 - 85, 330); c.scale(170/800, 170/800)
c.arc(400, 400, 400, 0, 2*math.pi); c.clip(); c.set_source_surface(logo, 0, 0); c.paint(); c.restore()
c.arc(W/2, 415, 85, 0, 2*math.pi); c.set_source_rgb(1, 1, 1); c.set_line_width(10); c.stroke()
# title: up to two lines
lines = [x.strip() for x in title.split('|')]
y = 1260 if len(lines) == 2 else 1330
for k, ln in enumerate(lines):
    letters(ln, W/2, y + k*175, 175, COLS[k*2:] + COLS[:k*2])
# hook pill
font(62); e = c.text_extents(hook); pw, ph = e[2] + 90, 118; py = y + len(lines)*175 - 10
rr(W/2 - pw/2 + 5, py + 8, pw, ph, ph/2); c.set_source_rgba(.1, .05, .2, .35); c.fill()
rr(W/2 - pw/2, py, pw, ph, ph/2); c.set_source_rgb(*hexc('#ff2e4d')); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(7); c.stroke()
c.move_to(W/2 - e[2]/2 - e[0], py + ph/2 - e[3]/2 - e[1]); c.set_source_rgb(1, 1, 1); c.show_text(hook)
surf.write_to_png('/tmp/cover_out.png')
cv2.imwrite(out, cv2.imread('/tmp/cover_out.png'), [cv2.IMWRITE_JPEG_QUALITY, 93])
