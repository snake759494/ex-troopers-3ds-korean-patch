"""moflex 재인코딩: 원본 프레임 → (콜백으로 수정) → mobiclip, 오디오는 원본에서 재인코딩"""
import subprocess, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import mvio
def encode(src, dst, fn=None, crf=18, layout=1):
    cmd = [mvio.FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '400x240', '-r', '60', '-i', '-',
           '-i', src, '-map', '0:v', '-map', '1:a', '-c:v', 'mobiclip', '-crf', str(crf), '-pix_fmt', 'yuv420p',
           '-c:a', 'pcm_s16le', '-mo_audio', 'adpcm', '-mo_layout', str(layout), '-f', 'moflex', dst]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n, f in mvio.frames(src):
        if fn: f = fn(n, f)
        p.stdin.write(np.ascontiguousarray(f, np.uint8).tobytes())
    p.stdin.close(); return p.wait()
if __name__ == '__main__':
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype('D:/3ds/EX트루퍼스/NanumSquareNeo-eHv.ttf', 18)
    def fn(n, f):
        im = Image.fromarray(f); d = ImageDraw.Draw(im)
        d.text((20, 210), '테스트 한글 자막 %d' % n, font=font, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        return np.array(im)
    print(encode(sys.argv[1], sys.argv[2], fn, crf=float(sys.argv[3]) if len(sys.argv) > 3 else 18))
