"""Names the supplied pizza photos (order confirmed by the user's file list) and cuts each one out as a
clean circle around its black tray, for the scrolling pizza ribbon. Photo pixels are untouched.
Output: assets/pizzas/discs/<id>.png (600 x 600, transparent outside the tray) + assets/pizzas/pizzas.json"""
import cv2, json, numpy as np
NAMES = ["Asian Style", "Pepperoni", "Pollo", "Meat Feast", "Margherita", "Donner Delight", "Chicken Tikka Special",
         "Hot and Spicy", "Nile Special", "Vegetarian Hot", "Vegetarian Sweet", "Caribbean", "Chicken and Pineapple",
         "Chicken Feast", "Mexican Special", "Hot Spicy Mince", "Hawaiian", "Steak Grill Mixed", "Pepperoni Special",
         "Vegetarian", "Seafood", "Tuna and Sweetcorn"]
SRC = list(range(71, 93))   # incoming/71.jpg ... 92.jpg, in the order sent
out = []
for name, n in zip(NAMES, SRC):
    pid = name.lower().replace(" ", "-")
    im = cv2.imread(f"assets/pizzas/incoming/{n}.jpg"); h, w = im.shape[:2]
    # the black tray rim: dark, low-saturation pixels; its largest ring-shaped piece gives the circle
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    dark = ((hsv[..., 2] < 90) & (hsv[..., 1] < 140)).astype(np.uint8)
    dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    k, lbl, st, _ = cv2.connectedComponentsWithStats(dark, 8)
    ring = (lbl == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    ys, xs = np.nonzero(ring)
    (cx, cy), (a1, a2), ang = cv2.fitEllipse(np.stack([xs, ys], 1).astype(np.float32))
    S = 4; mk = np.zeros((h * S, w * S), np.uint8)
    cv2.ellipse(mk, ((cx * S, cy * S), ((a1 - 6) * S, (a2 - 6) * S), ang), 255, -1, cv2.LINE_AA)
    a = cv2.resize(mk, (w, h), interpolation=cv2.INTER_AREA)
    R = int(max(a1, a2) / 2) + 2
    x0, y0 = int(cx) - R, int(cy) - R
    rgba = np.dstack([im, a])
    pad = cv2.copyMakeBorder(rgba, R, R, R, R, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    crop = pad[y0 + R:y0 + 3 * R, x0 + R:x0 + 3 * R]
    crop = cv2.resize(crop, (600, 600), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f"assets/pizzas/discs/{pid}.png", crop)
    out.append({"id": pid, "name": name.upper() + " PIZZA" if False else name})
    print(f"{name:24s} centre ({cx:.0f},{cy:.0f}) axes {a1:.0f}x{a2:.0f}")
json.dump(out, open("assets/pizzas/pizzas.json", "w"), indent=1)
