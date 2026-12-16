"""python3 make_short_from.py in.mp4 start end "Title|line2" "hook" out.mp4"""
import cairocffi as cairo, math, subprocess, sys
src, a, b, title, hook, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6]
W, H = 1080, 1920
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
def hexc(h): h = h.lstrip('#'); return [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
def font(s): c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(s)
COLS = ['#ff3d7f', '#ffb020', '#3ec1ff', '#7bdc5a', '#b77bff']
def letters(word, y, size, off=0):
    font(size); adv = [c.text_extents(l)[4] for l in word]; tot = sum(adv)
    if tot > 1000: size *= 1000/tot; font(size); adv = [c.text_extents(l)[4] for l in word]; tot = sum(adv)
    x = W/2 - tot/2
    for i, (l, a_) in enumerate(zip(word, adv)):
        y_ = y + 10*math.sin(i*1.1)
        for p in range(3):
            c.save(); c.move_to(x + (6 if p == 0 else 0), y_ + (9 if p == 0 else 0)); c.text_path(l); c.set_line_join(cairo.LINE_JOIN_ROUND)
            if p == 0: c.set_source_rgba(.1, .05, .2, .45); c.set_line_width(22); c.stroke_preserve(); c.fill()
            elif p == 1: c.set_source_rgb(1, 1, 1); c.set_line_width(22); c.stroke()
            else: c.set_source_rgb(*hexc(COLS[(i + off) % 5])); c.fill()
            c.restore()
        x += a_
def pill(text, y, size, col='#ff2e4d'):
    font(size); e = c.text_extents(text); pw, ph = e[2] + 90, size*1.9
    def rr(x, y_, w, h, r):
        c.new_sub_path(); c.arc(x+w-r, y_+r, r, -math.pi/2, 0); c.arc(x+w-r, y_+h-r, r, 0, math.pi/2)
        c.arc(x+r, y_+h-r, r, math.pi/2, math.pi); c.arc(x+r, y_+r, r, math.pi, 1.5*math.pi); c.close_path()
    rr(W/2 - pw/2 + 5, y - ph/2 + 8, pw, ph, ph/2); c.set_source_rgba(.1, .05, .2, .35); c.fill()
    rr(W/2 - pw/2, y - ph/2, pw, ph, ph/2); c.set_source_rgb(*hexc(col)); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(7); c.stroke()
    c.move_to(W/2 - e[2]/2 - e[0], y - e[3]/2 - e[1]); c.set_source_rgb(1, 1, 1); c.show_text(hook if text == hook else text)
# badge
logo = cairo.ImageSurface.create_from_png('/home/claude/m3d/Jajjilar_logo.png')
c.save(); c.translate(W/2 - 70, 150); c.scale(140/800, 140/800); c.arc(400, 400, 400, 0, 2*math.pi); c.clip(); c.set_source_surface(logo, 0, 0); c.paint(); c.restore()
c.arc(W/2, 220, 70, 0, 2*math.pi); c.set_source_rgb(1, 1, 1); c.set_line_width(8); c.stroke()
lines = title.split('|')
for k, ln in enumerate(lines): letters(ln, 455 + k*135 - (len(lines) - 1)*60, 125, k*2)
pill(hook, 1440, 58)
c.move_to(0, 0)
font(60); e = c.text_extents("Obuna bo'ling!")
surf.write_to_png('/tmp/short_overlay.png')
d = b - a
fc = (f"[0:v]split[bg][fg];[bg]scale=-2:1920,crop=1080:1920,boxblur=20:2,eq=brightness=-0.06:saturation=1.2[bgb];"
      f"[fg]scale=1080:-2[fgs];[bgb][fgs]overlay=0:(H-h)/2-40[v1];[v1][1:v]overlay=0:0,format=yuv420p[v];"
      f"[0:a]afade=t=in:d=0.3,afade=t=out:st={d-0.6}:d=0.6[a]")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(a), '-t', str(d), '-i', src, '-loop', '1', '-t', str(d), '-i', '/tmp/short_overlay.png',
                '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-r', '24', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast',
                '-c:a', 'aac', '-b:a', '160k', out], check=True)
