import json, sys, cv2, numpy as np, textwrap
d = sys.argv[1]; L = json.load(open(d + '/list.json')); per = int(sys.argv[2]) if len(sys.argv) > 2 else 20; cols = 5; W, H = 380, 300
for s in range(0, len(L), per):
    q = L[s:s+per]; rows = -(-len(q) // cols); im = np.full((rows * (H + 46), cols * W, 3), 255, np.uint8)
    for i, t in enumerate(q):
        a = cv2.imread(f"{d}/{t['f']}"); h, w = a.shape[:2]; k = min(W / w, H / h); a = cv2.resize(a, (int(w * k), int(h * k)), interpolation=cv2.INTER_AREA); x, y = i % cols * W, i // cols * (H + 46); im[y:y + a.shape[0], x + (W - a.shape[1]) // 2:x + (W - a.shape[1]) // 2 + a.shape[1]] = a
        if t['on']: cv2.circle(im, (int(x + (W - a.shape[1]) // 2 + t['x'] * a.shape[1]), int(y + t['y'] * a.shape[0])), 6, (0, 0, 255), 2)
        for j, l in enumerate(textwrap.wrap(f"{s+i} {t['k']}: {t['text']}", 62)[:3]): cv2.putText(im, l.replace('’', "'").replace('–', '-').replace('°', ' '), (x + 3, y + H + 12 + 14 * j), cv2.FONT_HERSHEY_SIMPLEX, .38, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.imwrite(f"{d}/sheet{s // per}.jpg", im, [1, 82]); print(f"{d}/sheet{s // per}.jpg")
