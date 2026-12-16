import cv2, json, numpy as np, sys
d = json.load(open('starpos.json'))
frames = sys.argv[1:] if len(sys.argv) > 1 else list(d)
for k in frames:
    x, y, rx, z = d[str(k)]
    if not (-.1 < x < 1.1 and -.1 < y < 1.1) or z <= 0: continue
    p = f'frames_ny2C/f{int(k):04d}.jpg'; img = cv2.imread(p); h, w = img.shape[:2]
    cx, cy, rr = int(x*w), int(y*h), max(6, int(rx*w*1.35))
    mask = np.zeros((h, w), np.uint8); cv2.circle(mask, (cx, cy), rr, 255, -1)
    out = cv2.inpaint(img, mask, 7, cv2.INPAINT_TELEA)
    if len(sys.argv) > 1: cv2.imwrite(f'fixtest_{k}.jpg', np.hstack([img, out]))
    else: cv2.imwrite(p, out, [cv2.IMWRITE_JPEG_QUALITY, 94])
