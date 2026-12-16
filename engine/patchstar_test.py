import sys, json
sys.argv = ['x', '--mode', 'C']
exec(open('/home/claude/m3d/ny2.py').read().split("if __name__ == '__main__':")[0])
import cv2, numpy as np
d = json.load(open('/home/claude/m3d/starpos_test.json'))
r.use_border = True; r.use_crop_to_border = True
r.image_settings.file_format = 'PNG'
W_, H_ = 960, 540
for k in sorted(d, key=int):
    f = int(k); x, y, rx, z = d[k]
    if not (-.1 < x < 1.1 and -.1 < y < 1.1) or z <= 0: continue
    animate(f/FPS); hide(star)
    half = max(.035, rx*2.2)
    x0, x1 = max(0, x - half), min(1, x + half); yb0, yb1 = max(0, (1 - y) - half*W_/H_), min(1, (1 - y) + half*W_/H_)
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, yb0, yb1
    r.filepath = '/tmp/patch.png'; bpy.ops.render.render(write_still=True)
    patch = cv2.imread('/tmp/patch.png'); img = cv2.imread(f'/home/claude/m3d/frames_ny2C/f{f:04d}.jpg')
    ph, pw = patch.shape[:2]; px = int(round(x0*W_)); py = int(round((1 - yb1)*H_))
    ph = min(ph, H_ - py); pw = min(pw, W_ - px); patch = patch[:ph, :pw]
    # feathered blend
    m = np.zeros((ph, pw), np.float32); cv2.rectangle(m, (4, 4), (pw - 5, ph - 5), 1, -1); m = cv2.GaussianBlur(m, (9, 9), 0)[:, :, None]
    roi = img[py:py+ph, px:px+pw].astype(np.float32)
    img[py:py+ph, px:px+pw] = (patch*m + roi*(1 - m)).astype(np.uint8)
    cv2.imwrite(f'/home/claude/m3d/frames_ny2C/f{f:04d}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 94])
    print('P', f, flush=True)
