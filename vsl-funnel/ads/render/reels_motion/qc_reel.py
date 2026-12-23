"""Check finished vertical reels: python3 qc_reel.py SHEET.jpg A.mp4 ...   every frame: black, frozen, single odd frames; exact timing; picture and sound length, peak and loudness. Writes the odd frames with their neighbours to SHEET.jpg: look before fixing, a fast hand also flags."""
import sys, subprocess as sp, re, numpy as np, cv2
w, h = 90, 160; rows = []
for f in sys.argv[2:]:
    R = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', f, '-an', '-fps_mode', 'passthrough', '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout, np.uint8).reshape(-1, h, w, 3); X = R.reshape(len(R), -1).astype(np.int16)
    d1 = np.abs(X[1:] - X[:-1]).mean(1); d2 = np.abs(X[2:] - X[:-2]).mean(1); g = np.minimum(d1[:-1], d1[1:]) - d2; odd = [int(i + 1) for i in np.argsort(-g)[:4] if g[i] > 1.5]
    P = sorted(int(x) for x in sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.replace(',', '').split()); D = re.findall(r'[\d.]+', sp.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
    L = sp.run(['ffmpeg', '-hide_banner', '-i', f, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr[-900:]; print(f.split('/')[-1], len(R), 'frames | gaps', set(np.diff(P)), '| length', D, '| black', np.where(X.mean(1) < 3)[0][:9], 'frozen', np.where(d1 == 0)[0][:9], 'odd', odd, '|', re.findall(r'(?:I|Peak): +(-?[\d.]+)', L)[-2:], flush=True)
    for i in odd: rows.append(np.hstack([cv2.putText(cv2.resize(R[min(max(k, 0), len(R) - 1)], (180, 320)).copy(), str(k), (4, 14), 0, .45, (0, 255, 255), 1) for k in range(i - 2, i + 3)]))
if rows: rows += [rows[0] * 0] * (-len(rows) % 2); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(rows[k:k + 2]) for k in range(0, len(rows), 2)]))
