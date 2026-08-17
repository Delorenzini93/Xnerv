from PIL import Image, ImageTk
import math

SPHERE_1 = "sphere_layer_1.png"  # capa interior
SPHERE_2 = "sphere_layer_2.png"  # capa media
SPHERE_3 = "sphere_layer_3.png"  # capa exterior

class SphereEngine:
    def __init__(self, canvas, root, sw, sh):
        self.canvas = canvas
        self.root = root
        self.sw = sw
        self.sh = sh
        self.cx = sw // 2
        self.cy = sh // 2
        self.angulo1 = 0.0  # interior — más rápida
        self.angulo2 = 0.0  # media
        self.angulo3 = 0.0  # exterior — más lenta

        # Cargar las tres capas
        size = int(sh * 0.55)
        self.img1_raw = Image.open(SPHERE_1).resize((size, size), Image.LANCZOS).convert("RGBA")
        self.img2_raw = Image.open(SPHERE_2).resize((size, size), Image.LANCZOS).convert("RGBA")
        self.img3_raw = Image.open(SPHERE_3).resize((size, size), Image.LANCZOS).convert("RGBA")

        # Items en canvas — orden importa: 3 abajo, 1 arriba
        self.item3 = self.canvas.create_image(self.cx, self.cy, anchor="center")
        self.item2 = self.canvas.create_image(self.cx, self.cy, anchor="center")
        self.item1 = self.canvas.create_image(self.cx, self.cy, anchor="center")

        self._tk1 = None
        self._tk2 = None
        self._tk3 = None

    def animar(self):
        # Rotar cada capa a distinta velocidad
        img1 = self.img1_raw.rotate(self.angulo1, resample=Image.BICUBIC, expand=False)
        img2 = self.img2_raw.rotate(self.angulo2, resample=Image.BICUBIC, expand=False)
        img3 = self.img3_raw.rotate(self.angulo3, resample=Image.BICUBIC, expand=False)

        self._tk1 = ImageTk.PhotoImage(img1)
        self._tk2 = ImageTk.PhotoImage(img2)
        self._tk3 = ImageTk.PhotoImage(img3)

        self.canvas.itemconfig(self.item1, image=self._tk1)
        self.canvas.itemconfig(self.item2, image=self._tk2)
        self.canvas.itemconfig(self.item3, image=self._tk3)

        self.angulo1 = (self.angulo1 + 1.2) % 360  # interior más rápida
        self.angulo2 = (self.angulo2 + 0.60) % 360  # media
        self.angulo3 = (self.angulo3 + 0.30) % 360  # exterior más lenta

        self.root.after(50, self.animar)