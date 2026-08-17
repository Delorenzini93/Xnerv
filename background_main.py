from PIL import Image, ImageTk
import numpy as np

FONDO = "fondoXnerv.png"

class BackgroundEngine:
    def __init__(self, canvas, sw, sh):
        self.canvas = canvas
        self.sw = sw
        self.sh = sh
        self.fondo_raw = Image.open(FONDO).resize((sw, sh), Image.LANCZOS).convert("RGB")
        self.fondo_array = np.array(self.fondo_raw, dtype=np.float32) / 255.0
        self.fondo_item = self.canvas.create_image(0, 0, anchor="nw")
        self.hue_shift = 0.0

    def shift_hue(self, array, shift):
        r, g, b = array[:, :, 0], array[:, :, 1], array[:, :, 2]
        mx = np.maximum(np.maximum(r, g), b)
        mn = np.minimum(np.minimum(r, g), b)
        df = mx - mn
        h = np.zeros_like(r)
        s = np.where(mx != 0, df / mx, 0)
        v = mx
        mask_r = (mx == r) & (df != 0)
        mask_g = (mx == g) & (df != 0)
        mask_b = (mx == b) & (df != 0)
        h[mask_r] = ((g[mask_r] - b[mask_r]) / df[mask_r]) % 6
        h[mask_g] = (b[mask_g] - r[mask_g]) / df[mask_g] + 2
        h[mask_b] = (r[mask_b] - g[mask_b]) / df[mask_b] + 4
        h = (h / 6 + shift) % 1.0
        i = (h * 6).astype(int)
        f = h * 6 - i
        p = v * (1 - s)
        q = v * (1 - f * s)
        t = v * (1 - (1 - f) * s)
        result = np.zeros_like(array)
        for idx, (r1, g1, b1) in enumerate([(v,t,p),(q,v,p),(p,v,t),(p,q,v),(t,p,v),(v,p,q)]):
            mask = i % 6 == idx
            result[:, :, 0][mask] = r1[mask]
            result[:, :, 1][mask] = g1[mask]
            result[:, :, 2][mask] = b1[mask]
        return (result * 255).astype(np.uint8)

    def animar(self, root):
        shifted = self.shift_hue(self.fondo_array, self.hue_shift)
        img = Image.fromarray(shifted)
        tk_img = ImageTk.PhotoImage(img)
        self._tk = tk_img
        self.canvas.itemconfig(self.fondo_item, image=tk_img)
        self.hue_shift = (self.hue_shift + 0.001) % 1.0
        root.after(100, lambda: self.animar(root))

    def animar_brillo(self, root):
        import math
        from PIL import ImageEnhance
        factor = 0.97 + 0.03 * math.sin(self.hue_shift * 50)
        img = ImageEnhance.Brightness(self.fondo_raw).enhance(factor)
        tk_img = ImageTk.PhotoImage(img)
        self._tk = tk_img
        self.canvas.itemconfig(self.fondo_item, image=tk_img)
        self.hue_shift += 0.02
        root.after(50, lambda: self.animar_brillo(root))