"""Render a scene's frame(t) to mp4 on all cores.  python3 clip.py <scene.py> <seconds> <out.mp4> [fps] [SS] [audio]"""
import sys, os, subprocess, importlib.util, multiprocessing as mp
def load(p):
    global M; sp = importlib.util.spec_from_file_location('scene', p); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
def one(a): return M.frame(a[0], a[1]).array().tobytes()
if __name__ == '__main__':
    src, sec, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]; fps = int(sys.argv[4]) if len(sys.argv) > 4 else 24; SS = int(sys.argv[5]) if len(sys.argv) > 5 else 2
    au = ['-i', sys.argv[6], '-c:a', 'aac', '-b:a', '192k', '-shortest'] if len(sys.argv) > 6 else []
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(fps), '-i', '-', *au,
                           '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    with mp.Pool(os.cpu_count(), load, (os.path.abspath(src),)) as p:
        for b in p.imap(one, [(i / fps, SS) for i in range(round(sec * fps))], 2): ff.stdin.write(b)
    ff.stdin.close(); sys.exit(ff.wait())
