"""Lines each AI cartoon up exactly with its real photo (small scale/shift/tilt found automatically),
and makes an ink-only layer (the black outlines) for the "inking" step.
Writes assets/cartoon/<item>-aligned.png (same size as the photo) and assets/cartoon/<item>-ink.png."""
import cv2, numpy as np
ITEMS = ["donner-wrap", "mix-grill-starter", "kebab-roll", "nile-special", "hot-and-spicy-pizza"]
def prep(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    return cv2.GaussianBlur(g, (0, 0), 6)
for item in ITEMS:
    real = cv2.imread(f"assets/photos/{item}.jpg")
    cart = cv2.resize(cv2.imread(f"assets/cartoon/{item}.png"), (real.shape[1], real.shape[0]), interpolation=cv2.INTER_AREA)
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        _, warp = cv2.findTransformECC(prep(real), prep(cart), warp, cv2.MOTION_AFFINE,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), None, 5)
    except cv2.error as e:
        print(item, "alignment failed, kept as is:", e)
    al = cv2.warpAffine(cart, warp, (real.shape[1], real.shape[0]), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    cv2.imwrite(f"assets/cartoon/{item}-aligned.png", al)
    gray = cv2.cvtColor(al, cv2.COLOR_BGR2GRAY).astype(np.float32)
    ink = np.clip((90 - gray) / 50, 0, 1)
    out = np.zeros((*gray.shape, 4), np.uint8); out[..., 3] = (ink * 255).astype(np.uint8)
    cv2.imwrite(f"assets/cartoon/{item}-ink.png", out)
    sx = np.hypot(warp[0, 0], warp[1, 0]); print(f"{item}: scale {sx:.3f}, shift ({warp[0,2]:.1f}, {warp[1,2]:.1f})")
