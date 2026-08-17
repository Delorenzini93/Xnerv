import random
from base_de_datos_Xnerv import WORDS, PHRASES, QUESTIONS, HAIKUS, MEMORIES

class TextEngine:
    def __init__(self, canvas, root, sw, sh, memories_usuario=None):
        self.canvas = canvas
        self.root = root
        self.sw = sw
        self.sh = sh
        self.alpha = 0
        self.direccion = 1

        # Memories del usuario desde el JSON
        self.memories_usuario = memories_usuario or []

        self.sombra_item = self.canvas.create_text(
            sw // 2 + 2, int(sh * 0.20) + 2,
            text="",
            font=("Ethnocentric-Regular", 25),
            fill="black",
            tags="texto",
            justify="center",
            width=int(sw * 0.6)
        )

        # Texto principal (blanco)
        self.texto_item = self.canvas.create_text(
            sw // 2, int(sh * 0.20),
            text="",
            font=("Ethnocentric-Regular", 25),
            fill="#e0e0e0",
            tags="texto",
            justify="center",
            width=int(sw * 0.6)
        )

        self.texto_actual = self.elegir_texto()
        self.canvas.itemconfig(self.texto_item, text=self.texto_actual)
        self.root.after(1000, self.ciclo)

    def elegir_texto(self):
        roll = random.randint(1, 100)
        if roll <= 30:
            return random.choice(WORDS)
        elif roll <= 65:
            return random.choice(PHRASES)
        elif roll <= 95:
            return random.choice(QUESTIONS)
        elif roll <= 99:
            return random.choice(HAIKUS)
        else:
            if self.memories_usuario:
                return random.choice(self.memories_usuario)
            return random.choice(PHRASES)

    def get_color(self, alpha):
        if alpha < 85:
            return "#555555"  # casi invisible
        elif alpha < 170:
            return "#aaaaaa"  # medio
        else:
            return "#ffffff"  # blanco puro

    def ciclo(self):
        if self.direccion == 1:
            self.alpha += 8
            if self.alpha >= 255:
                self.alpha = 255
                self.root.after(6000, self.iniciar_fadeout)
                return
        elif self.direccion == -1:
            self.alpha -= 8
            if self.alpha <= 0:
                self.alpha = 0
                self.canvas.itemconfig(self.sombra_item, text="")  # ← acá
                self.texto_actual = self.elegir_texto()
                self.canvas.itemconfig(self.texto_item, text=self.texto_actual)
                self.direccion = 1
                self.root.after(500, self.ciclo)
                return

        self.canvas.itemconfig(self.sombra_item, text=self.texto_actual)
        sombra_alpha = max(0, min(255, int(self.alpha * 0.8)))
        self.canvas.itemconfig(self.sombra_item, fill=f"#{0:02x}{0:02x}{0:02x}" if sombra_alpha < 20 else "#000000")
        self.canvas.itemconfig(self.texto_item, fill=self.get_color(self.alpha))
        self.root.after(16, self.ciclo)

    def iniciar_fadeout(self):
        self.direccion = -1
        self.ciclo()