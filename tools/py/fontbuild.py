"""MT Framework GFD+TEX(ETC1A4) 폰트 재구성"""
import struct, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import gfd, mttex, bclim
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'

def dec_alpha(tex):
    i = mttex.info(tex)
    return bclim._etc_decode(tex[20:], i['w'], i['h'], True)[..., 3]

def find_white_block(tex):
    d = tex[20:]
    import etc1
    cols = etc1.decode_all_blocks(d)
    for k in range(1, len(cols), 2):
        if (cols[k] >= 250).all(): return d[k*8:k*8+8]
    raise Exception('no white')

def enc_etc1a4(alpha, white):
    H, W = alpha.shape
    a = np.clip((alpha.astype(int) + 8) // 17, 0, 15).astype(np.uint64)
    # blocks order: tiles 8x8 row-major, sub z-order
    t = a.reshape(H // 8, 2, 4, W // 8, 2, 4).transpose(0, 3, 1, 4, 5, 2)  # ty,tx,sy,sx,x,y
    t = t.reshape(-1, 16)  # index i = x*4+y
    sh = (np.arange(16) * 4).astype(np.uint64)
    v = (t << sh).sum(1, dtype=np.uint64)
    out = np.zeros((len(v), 16), np.uint8)
    out[:, :8] = v.astype('<u8').view(np.uint8).reshape(-1, 8)
    out[:, 8:] = np.frombuffer(white, np.uint8)
    return out.tobytes()

def tex_header(orig_tex, w, h):
    hd = bytearray(orig_tex[:20]); a, b, c = struct.unpack_from('<III', hd, 4)
    b = (b & 0x3f) | (w << 6) | (h << 19); struct.pack_into('<I', hd, 8, b)
    return bytes(hd)

def render_glyph(ch, font, cw, ch_h, top, size_px, ss=4, adv=None):
    """returns (alpha array cw x ch_h)"""
    f = font
    im = Image.new('L', (cw * ss, ch_h * ss), 0)
    d = ImageDraw.Draw(im)
    bb = f.getbbox(ch)
    gw = bb[2] - bb[0]
    x = (cw * ss - gw) / 2 - bb[0]
    d.text((x, top * ss), ch, font=f, fill=255)
    return np.array(im.resize((cw, ch_h), Image.LANCZOS))

def build_font(gfd_bytes, tex_list, keep, newchars, ttf, opt):
    """opt: cell w/h pitch, glyph size; returns gfd bytes, [tex bytes]"""
    g = gfd.parse(gfd_bytes)
    pages = [dec_alpha(t) for t in tex_list]
    white = find_white_block(tex_list[0])
    old = {e['code']: e for e in g['ents']}
    PW, PH = opt['page']
    px, py = opt['pitch']
    cols, rows = PW // px, PH // py
    per = cols * rows
    kept = [old[c] for c in sorted(old) if keep(c)]
    newchars = [c for c in newchars if ord(c) not in old or not keep(ord(c))]
    total = len(kept) + len(newchars)
    npages = (total + per - 1) // per
    assert npages <= opt.get('maxpages', 99), (total, per)
    out = [np.zeros((PH, PW), np.uint8) for _ in range(npages)]
    ents = []; slot = 0
    def pos(s): return s // per, (s % per) % cols * px, (s % per) // cols * py
    for e in kept:
        p, x, y = pos(slot); slot += 1
        src = pages[e['tex']][e['y']:e['y'] + e['h'], e['x']:e['x'] + e['w']]
        out[p][y:y + src.shape[0], x:x + src.shape[1]] = src
        ne = dict(e); ne.update(tex=p, x=x, y=y); ents.append(ne)
    font = ImageFont.truetype(ttf, opt['size'] * 4)
    tmpl = opt['tmpl']
    for c in newchars:
        p, x, y = pos(slot); slot += 1
        gw = tmpl['w']
        if ord(c) < 0x1100:
            bb = font.getbbox(c); gw = min(tmpl['w'], int(np.ceil((bb[2] - bb[0]) / 4.0)) + 2)
        a = render_glyph(c, font, gw, tmpl['h'], opt['top'], opt['size'])
        if opt.get('gamma'): a = (255 * (a / 255.0) ** opt['gamma']).astype(np.uint8)
        out[p][y:y + tmpl['h'], x:x + gw] = a
        ne = dict(tmpl); ne.update(code=ord(c), tex=p, x=x, y=y, w=gw, adv=gw); ents.append(ne)
    gb = gfd.build(g, ents, ntex=npages)
    texs = [tex_header(tex_list[0], PW, PH) + enc_etc1a4(o, white) for o in out]
    return gb, texs, out
