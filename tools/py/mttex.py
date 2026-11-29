import struct, numpy as np
def info(d):
    a, b, c = struct.unpack_from('<III', d, 4)
    return dict(ver=a & 0xffff, mips=b & 0x3f, w=(b >> 6) & 0x1fff, h=(b >> 19) & 0x1fff, fmt=(c >> 8) & 0xff, cnt=c & 0xff)
def _morton():
    m = np.zeros(64, int)
    for i in range(64):
        x = (i & 1) | ((i >> 1) & 2) | ((i >> 2) & 4)
        y = ((i >> 1) & 1) | ((i >> 2) & 2) | ((i >> 3) & 4)
        m[i] = y * 8 + x
    return m
M = _morton()
def untile8(buf, w, h):
    a = np.frombuffer(buf, np.uint8, w * h).reshape(h // 8, w // 8, 64)
    out = np.zeros((h // 8, w // 8, 64), np.uint8); out[:, :, M] = a
    return out.reshape(h // 8, w // 8, 8, 8).transpose(0, 2, 1, 3).reshape(h, w)
def tile8(img):
    h, w = img.shape
    t = img.reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3).reshape(h // 8, w // 8, 64)
    return t[:, :, M].tobytes()

def decode(d):
    """-> RGBA ndarray"""
    import bclim
    i = info(d); w, h, f = i['w'], i['h'], i['fmt']; body = d[20:]
    if f == 12: return bclim._etc_decode(body, w, h, True)
    if f == 11: return bclim._etc_decode(body, w, h, False)
    bpp = {3: 4, 1: 2}[f] if f in (3, 1) else None
    a = np.frombuffer(body, np.uint8, w * h * bpp).reshape(h // 8, w // 8, 64, bpp)
    o = np.zeros_like(a); o[:, :, M] = a
    px = o.reshape(h // 8, w // 8, 8, 8, bpp).transpose(0, 2, 1, 3, 4).reshape(h, w, bpp)
    if f == 3: return px[..., ::-1].copy()  # ABGR -> RGBA
    v = px[..., 0].astype(np.uint16) | (px[..., 1].astype(np.uint16) << 8)  # RGBA4444
    r = ((v >> 12) & 15) * 17; g = ((v >> 8) & 15) * 17; b = ((v >> 4) & 15) * 17; al = (v & 15) * 17
    return np.stack([r, g, b, al], -1).astype(np.uint8)

def encode(orig, rgba):
    """orig TEX bytes, rgba (h,w,4) -> new TEX bytes same format"""
    import bclim
    i = info(orig); w, h, f = i['w'], i['h'], i['fmt']
    if f in (11, 12):
        body = bclim._etc_encode(rgba, f == 12)
    elif f == 3:
        px = rgba[..., ::-1]
        t = px.reshape(h // 8, 8, w // 8, 8, 4).transpose(0, 2, 1, 3, 4).reshape(h // 8, w // 8, 64, 4)
        body = t[:, :, M].tobytes()
    else: raise Exception('fmt %d' % f)
    rest = orig[20 + len(body):]
    return orig[:20] + body + rest
