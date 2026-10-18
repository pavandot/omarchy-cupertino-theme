import numpy as np
from PIL import Image
import sys
W, H = 3840, 2160
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
u, v = x / W, y / H

def lerp(a, b, t):
    return a + (b - a) * t[..., None]

def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32) / 255

# Night-sky base: deep navy at top to near-black indigo at bottom.
img = lerp(hexc('0b1026'), hexc('05060d'), np.clip(v * 1.1, 0, 1))

# Flowing layered waves, back to front: (colorA, colorB, baseline, amp, freq, phase, tilt)
layers = [
    ('1b2a6b', '3a2a8f', 0.42, 0.060, 1.30, 0.4, -0.10),
    ('3b2f9e', '7a3fb8', 0.52, 0.070, 1.10, 1.7,  0.06),
    ('6a3cc0', 'd0568f', 0.62, 0.065, 0.95, 3.1, -0.04),
    ('c2508a', 'f08a4b', 0.72, 0.055, 1.20, 4.6,  0.08),
    ('1a1f4a', '2b3a8a', 0.84, 0.045, 1.45, 2.2, -0.05),
]
for ca, cb, base, amp, freq, ph, tilt in layers:
    edge = (base + tilt * (u - 0.5)
            + amp * np.sin(2 * np.pi * freq * u + ph)
            + amp * 0.35 * np.sin(2 * np.pi * freq * 2.3 * u + ph * 1.7))
    d = v - edge                      # >0 below the crest
    mask = 1 / (1 + np.exp(-d * H / 6))  # anti-aliased fill
    fill = lerp(hexc(ca), hexc(cb), np.clip(u * 0.9 + 0.05, 0, 1))
    # Shade each band darker with depth below its crest for a satin look.
    shade = np.exp(-np.clip(d, 0, None) * 5.5)[..., None]
    fill = fill * (0.35 + 0.65 * shade)
    # Soft luminous rim just along the crest.
    rim = np.exp(-(d * H / 18) ** 2)[..., None] * 0.35
    fill = fill + rim * hexc('ffd9c2')
    img = img * (1 - mask[..., None]) + fill * mask[..., None]

# Gentle glow behind the waves and a vignette.
glow = np.exp(-(((u - 0.62) / 0.35) ** 2 + ((v - 0.58) / 0.22) ** 2))[..., None]
img = img + glow * hexc('5a3db5') * 0.18
vig = 1 - 0.45 * (((u - 0.5) * 1.2) ** 2 + ((v - 0.5) * 1.4) ** 2)
img = img * np.clip(vig, 0.5, 1)[..., None]

# Dither to avoid banding.
img = img + (np.random.default_rng(7).random(img.shape, dtype=np.float32) - 0.5) / 255
out = (np.clip(img, 0, 1) ** (1 / 1.05) * 255).astype(np.uint8)
Image.fromarray(out).save(sys.argv[1], quality=93, subsampling=0)
