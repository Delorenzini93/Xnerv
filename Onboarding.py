import tkinter as tk
from PIL import Image, ImageTk
import threading
import sounddevice as sd
import numpy as np
import time
import os
import json
import soundfile as sf
from pythonosc import udp_client

LOGO = "xnerv-negro.png"
THEME = "Xnerv_play.wav"
XBASS = "XBass.wav"
IMG_1 = "imagen_paisaje.png"
IMG_2 = "imagen_abstracta.png"
IMG_3 = "imagen_gente.png"
B2_RAIN = "rainB2.wav"
B2_STATIC = "pulseB2.wav"
B2_IMG_A = "imagen_madera.png"
B2_IMG_B = "imagen_metal.png"
B2_IMG_C = "orange_B2.png"
B2_IMG_D = "blue_B2.png"
B2_SOUND1 = "pulsing_B2.wav"
B2_SOUND2 = "intermitentB2.wav"
B2_BEFORE = "BEFORE.wav"
B2_AFTER = "AFTER.wav"
B3_HAL = "imagen_grabando.png"
B4_SOUND = "confirmation_B4.wav"
AUDIO_FOLDER = "xnerv_recordings"
os.makedirs(AUDIO_FOLDER, exist_ok=True)
perfil = {
    "bloque1": {},
    "bloque2": {},
    "bloque3": {},
}
# AUDIO===============================================================================================
stop_loop = threading.Event()

def play_audio(path, block=False):
    try:
        data, fs = sf.read(path, dtype='float32')
        sd.play(data, fs)
        if block:
            sd.wait()
    except Exception as e:
        print(f"[Audio error] {path}: {e}")

def play_async(path):
    threading.Thread(target=play_audio, args=(path,), daemon=True).start()

def play_loop(path, volumen=1.0):
    try:
        data, fs = sf.read(path, dtype='float32')
        data = data * volumen
        while not stop_loop.is_set():
            sd.play(data, fs)
            sd.wait()
    except Exception as e:
        print(f"[Loop error] {path}: {e}")

# CLASE PRINCIPAL====================================================================================
class XnervApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("XNERV")
        self.root.configure(bg="black")
        self.root.attributes("-fullscreen", True)
        self.root.attributes("-topmost", True)
        self.root.bind("<Escape>", lambda e: self.root.destroy())

        self.sw = self.root.winfo_screenwidth()
        self.sh = self.root.winfo_screenheight()

        self.canvas = tk.Canvas(self.root, width=self.sw, height=self.sh,
                                bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.widgets = []
        self.imgs_tk = []

        # Cargar logo============================================================================
        try:
            logo_raw = Image.open(LOGO)
            lw = int(self.sw * 0.5)
            lh = int(logo_raw.height * (lw / logo_raw.width))
            self.logo = logo_raw.resize((lw, lh), Image.LANCZOS)
        except Exception as e:
            print(f"[Logo error] {e}")
            self.logo = None

        self.logo_item = self.canvas.create_image(
            self.sw // 2, self.sh // 2, anchor="center"
        )

        self.root.after(200, self.startup_fadein)

    # STARTUP===================================================================================
    def _set_logo_alpha(self, alpha):
        if not self.logo:
            return
        alpha = max(0, min(255, int(alpha)))
        bg = Image.new("RGBA", self.logo.size, (0, 0, 0, 255))
        blended = Image.blend(bg, self.logo.convert("RGBA"), alpha / 255.0).convert("RGB")
        tk_img = ImageTk.PhotoImage(blended)
        self.imgs_tk.append(tk_img)
        self.canvas.itemconfig(self.logo_item, image=tk_img)

    def startup_fadein(self):
        play_async(THEME)
        steps = 60
        step_time = 1500 // steps

        def step(i):
            if i <= steps:
                self._set_logo_alpha(255 * i / steps)
                self.root.after(step_time, lambda: step(i + 1))
            else:
                self.root.after(2000, self.startup_fadeout)

        step(0)

    def startup_fadeout(self):
        steps = 60
        step_time = 1500 // steps

        def step(i):
            if i <= steps:
                self._set_logo_alpha(255 * (1 - i / steps))
                self.root.after(step_time, lambda: step(i + 1))
            else:
                self.canvas.delete("all")
                self.imgs_tk.clear()
                self.bienvenida()

        step(0)

    # BIENVENIDA===================================================================================
    def bienvenida(self):
        self.limpiar()

        # Arrancar XBASS en loop — suena durante todo el onboarding
        stop_loop.clear()
        threading.Thread(target=play_loop, args=(XBASS,),
                         kwargs={"volumen": 0.5}, daemon=True).start()

        self.label("XNERV", self.sh * 0.20, size=48, bold=True, familia="SpaceX")
        self.label("Adaptive Sound System", self.sh * 0.30, size=16, color="#888888")
        self.label("Before we begin, we need to know you.",
                   self.sh * 0.45, size=15, color="#cccccc")
        self.boton("BEGIN CALIBRATION", self.sh * 0.62, self.bloque1_intro)
        self.label("ESC to exit", self.sh * 0.92, size=10, color="#444444")

    # UTILIDADES
    def limpiar(self):
        for w in self.widgets:
            try:
                w.destroy()
            except:
                pass
        self.widgets.clear()
        self.canvas.delete("ui")
        self.imgs_tk.clear()

    def label(self, text, y, size=16, color="white", bold=False,
              familia="Ethnocentric-Regular"):
        weight = "bold" if bold else "normal"
        self.canvas.create_text(self.sw // 2, y, text=text,
                                font=(familia, size, weight),
                                fill=color, tags="ui",
                                justify="center", width=self.sw * 0.8)

    def boton(self, text, y, comando):
        frame = tk.Frame(self.root, bg="white", bd=0)
        tk.Button(frame, text=text, font=("Ethnocentric-Regular", 14, "bold"),
                  fg="black", bg="white", relief="flat",
                  padx=24, pady=10, cursor="hand2",
                  command=comando).pack()
        self.canvas.create_window(self.sw // 2, y, window=frame, tags="ui")
        self.widgets.append(frame)

    def imagen(self, path, x, y, pct=0.3):
        try:
            img = Image.open(path)
            w = int(self.sw * pct)
            h = int(img.height * (w / img.width))
            img = img.resize((w, h), Image.LANCZOS)
            tk_img = ImageTk.PhotoImage(img)
            self.imgs_tk.append(tk_img)
            self.canvas.create_image(x, y, image=tk_img,
                                     anchor="center", tags="ui")
        except Exception as e:
            print(f"[Img error] {path}: {e}")

    def campo_texto(self, y_ventana, y_canvas, ancho=58, alto=4):
        """Devuelve un Text widget posicionado en el canvas."""
        frame = tk.Frame(self.root, bg="black")
        box = tk.Text(frame, font=("Helvetica", 13),
                      fg="white", bg="#111111",
                      insertbackground="white",
                      width=ancho, height=alto,
                      relief="flat", padx=10, pady=8, wrap="word")
        box.pack()
        self.canvas.create_window(self.sw // 2, y_canvas,
                                  window=frame, tags="ui")
        self.widgets.append(frame)
        return box

    # BLOQUE 1 — IMÁGENES + TEXTO==============================================================
    def bloque1_intro(self):
        self.limpiar()
        self.label("Phase 1 — Images", self.sh * 0.15, size=28, bold=True)
        self.label("You will see three images.\nDescribe each one as if you were "
                   "telling it\nto someone who can't see it.",
                   self.sh * 0.38, size=15, color="#aaaaaa")
        self.boton("START", self.sh * 0.65, lambda: self.bloque1_imagen(0))

    def bloque1_imagen(self, idx):
        imagenes = [IMG_1, IMG_2, IMG_3]
        keys = ["image_1", "image_2", "image_3"]
        if idx >= len(imagenes):
            self.bloque2_intro()
            return

        self.limpiar()
        self.label(f"Image {idx + 1} of 3", self.sh * 0.07,
                   size=13, color="#666666")
        self.imagen(imagenes[idx], self.sw // 2, int(self.sh * 0.33), pct=0.32)
        self.label("Describe this as if you were telling it to someone who can't see it.",
                   self.sh * 0.60, size=13, color="#aaaaaa")

        texto_box = self.campo_texto(self.sh * 0.76, int(self.sh * 0.76))

        def siguiente():
            resp = texto_box.get("1.0", "end").strip()
            perfil["bloque1"][keys[idx]] = resp
            self.bloque1_imagen(idx + 1)

        self.boton("NEXT →", self.sh * 0.90, siguiente)

    # BLOQUE 2 — ELECCIONES BINARIAS (solo audio e imagen)==============================================
    def bloque2_intro(self):
        self.limpiar()
        self.label("Phase 2 — Choices", self.sh * 0.15, size=28, bold=True)
        self.label("You will be presented with pairs.\nChoose the one you prefer.",
                   self.sh * 0.38, size=15, color="#aaaaaa")
        self.boton("CONTINUE", self.sh * 0.65, lambda: self.bloque2_par(0))

    def bloque2_par(self, idx):
        pares = [
            {"tipo": "audio", "a": B2_RAIN, "b": B2_STATIC, "key": "rain_vs_static"},
            {"tipo": "imagen", "a": B2_IMG_A, "b": B2_IMG_B, "key": "wood_vs_metal"},
            {"tipo": "texto", "a": "Threshold", "b": "Core", "key": "threshold_vs_core"},
            {"tipo": "imagen", "a": B2_IMG_C, "b": B2_IMG_D, "key": "orange_vs_blue"},
            {"tipo": "audio", "a": B2_SOUND1, "b": B2_SOUND2, "key": "grave_vs_click"},
            {"tipo": "audio", "a": B2_BEFORE, "b": B2_AFTER, "key": "before_vs_after"},
        ]
        if idx >= len(pares):
            self.bloque3_intro()
            return

        par = pares[idx]
        self.limpiar()
        self.label(f"Choice {idx + 1} of {len(pares)}",
                   self.sh * 0.07, size=13, color="#666666")

        def elegir(op):
            perfil["bloque2"][par["key"]] = op
            self.bloque2_par(idx + 1)

        def btns(label_a, label_b):
            f = tk.Frame(self.root, bg="black")
            tk.Button(f, text=label_a, font=("Helvetica", 14, "bold"),
                      fg="black", bg="white", width=10, relief="flat",
                      command=lambda: elegir("a")).pack(side="left", padx=30)
            tk.Button(f, text=label_b, font=("Helvetica", 14, "bold"),
                      fg="black", bg="white", width=10, relief="flat",
                      command=lambda: elegir("b")).pack(side="left", padx=30)
            self.canvas.create_window(self.sw // 2, int(self.sh * 0.80),
                                      window=f, tags="ui")
            self.widgets.append(f)

        if par["tipo"] == "audio":
            self.label("▶  1", self.sh * 0.35, size=20, color="#cccccc")
            self.label("▶  2", self.sh * 0.52, size=20, color="#cccccc")
            play_async(par["a"])
            self.root.after(2500, lambda: play_async(par["b"]))
            btns("1", "2")

        elif par["tipo"] == "imagen":
            self.imagen(par["a"], int(self.sw * 0.27), int(self.sh * 0.42), pct=0.26)
            self.imagen(par["b"], int(self.sw * 0.73), int(self.sh * 0.42), pct=0.26)
            btns("◀", "▶")

        elif par["tipo"] == "texto":
            self.label(par["a"], self.sh * 0.35, size=34, bold=True)
            self.label(par["b"], self.sh * 0.55, size=34, bold=True)
            btns(par["a"], par["b"])

    # BLOQUE 3 — PREGUNTAS (solo texto, sin grabación)=====================================================
    def bloque3_intro(self):
        self.limpiar()
        self.label("Phase 3 — Questions", self.sh * 0.15, size=28, bold=True)
        self.label("You will receive three questions.\nAnswer each one in writing.",
                   self.sh * 0.38, size=15, color="#aaaaaa")
        self.boton("I'M READY", self.sh * 0.65,
                   lambda: self.bloque3_pregunta(0))

    def bloque3_pregunta(self, idx):
        preguntas = [
            {"texto": "Imagine you discover that a specific sound — one you heard "
                      "once in your life — has the ability to stop time for everyone "
                      "except you. You don't know what it is. What do you do about it?",
             "key": "pregunta_A"},
            {"texto": "Recall the last time a physical space — a room, a place — "
                      "evoked an immediate feeling in you before you could explain why. "
                      "Describe it.",
             "key": "pregunta_B"},
            {"texto": "Xnerv already knows you better than you know yourself. "
                      "Write something you think about frequently but would never say "
                      "in a normal conversation.",
             "key": "pregunta_C"},
        ]
        if idx >= len(preguntas):
            self.bloque4()
            return

        p = preguntas[idx]
        self.limpiar()

        # Ícono HAL
        try:
            hal_raw = Image.open(B3_HAL).resize((55, 55), Image.LANCZOS)
            hal_tk = ImageTk.PhotoImage(hal_raw)
            self.imgs_tk.append(hal_tk)
            self.canvas.create_image(self.sw // 2, int(self.sh * 0.12),
                                     image=hal_tk, anchor="center", tags="ui")
        except:
            pass

        self.label(f"Question {idx + 1} of 3", self.sh * 0.20,
                   size=13, color="#666666")

        # Tipeo del texto de la pregunta
        texto_item = self.canvas.create_text(
            self.sw // 2, int(self.sh * 0.38),
            text="", font=("SpaceX", 15),
            fill="white", tags="ui",
            justify="center", width=int(self.sw * 0.72)
        )

        completo = p["texto"]

        def tipear(i=0):
            if i <= len(completo):
                self.canvas.itemconfig(texto_item, text=completo[:i])
                if i < len(completo):
                    self.root.after(25, lambda: tipear(i + 1))
                else:
                    self.root.after(300, mostrar_input)

        def mostrar_input():
            texto_box = self.campo_texto(self.sh * 0.68, int(self.sh * 0.68),
                                         ancho=60, alto=4)

            def siguiente():
                resp = texto_box.get("1.0", "end").strip()
                perfil["bloque3"][p["key"]] = resp
                self.bloque3_pregunta(idx + 1)

            self.boton("NEXT →", self.sh * 0.88, siguiente)

        tipear()

    # BLOQUE 4 — LAUNCH================================================================================
    def bloque4(self):
        stop_loop.set()
        sd.stop()
        self.limpiar()
        self.label("Please be silent for 10 seconds.",
                   self.sh * 0.42, size=22, color="white")
        self.root.after(10000, lambda: [self.procesar_perfil(), self.launch_screen()])

    def procesar_perfil(self):
        resultado = {}

        # BLOQUE 1 — Waveforms por conteo de palabras
        thresholds = [
            {"key": "image_1", "voz": "voz_1",
             "rangos": [(0, 1, "noise"), (2, 10, "sine"), (11, 25, "square"), (26, 999, "saw")]},
            {"key": "image_2", "voz": "voz_2",
             "rangos": [(0, 0, "noise"), (1, 5, "sine"), (6, 20, "square"), (21, 999, "saw")]},
            {"key": "image_3", "voz": "voz_3",
             "rangos": [(0, 1, "noise"), (2, 20, "sine"), (21, 40, "square"), (41, 999, "saw")]},
        ]
        for t in thresholds:
            texto = perfil["bloque1"].get(t["key"], "")
            palabras = len(texto.split())
            waveform = "sine"
            for min_p, max_p, wave in t["rangos"]:
                if min_p <= palabras <= max_p:
                    waveform = wave
                    break
            resultado[t["voz"]] = {"waveform": waveform}

        # BLOQUE 2 — Hz ranges
        import random
        hz_map = {
            "rain_vs_static": {"a": (20, 65), "b": (65, 110), "voz": "voz_1", "param": "hz_min"},
            "wood_vs_metal": {"a": (110, 230), "b": (230, 350), "voz": "voz_2", "param": "hz_min"},
            "threshold_vs_core": {"a": (350, 675), "b": (675, 1000), "voz": "voz_3", "param": "hz_min"},
            "orange_vs_blue": {"a": (200, 300), "b": (300, 400), "voz": "voz_1", "param": "hz_max"},
            "grave_vs_click": {"a": (400, 600), "b": (600, 800), "voz": "voz_2", "param": "hz_max"},
            "before_vs_after": {"a": (1000, 2000), "b": (2000, 3000), "voz": "voz_3", "param": "hz_max"},
        }
        for key, data in hz_map.items():
            eleccion = perfil["bloque2"].get(key, "a")
            rango = data[eleccion]
            valor = round(random.uniform(rango[0], rango[1]), 2)
            resultado[data["voz"]][data["param"]] = valor

        # BLOQUE 3 — Intervalos de silencio
        for key, voz in [("pregunta_A", "voz_1"), ("pregunta_B", "voz_2"), ("pregunta_C", "voz_3")]:
            texto = perfil["bloque3"].get(key, "")
            palabras = len(texto.split())
            puntos_suspensivos = texto.count("...")
            comas = texto.count(",")
            puntos = texto.count(".")
            fragmentacion = puntos_suspensivos * 3 + comas + puntos

            if palabras < 20:
                silencio_base = "largo"
            elif palabras < 60:
                silencio_base = "moderado"
            else:
                silencio_base = "corto"

            resultado[voz]["silencio"] = silencio_base
            resultado[voz]["fragmentacion"] = fragmentacion

        perfil["resultado"] = resultado
        return resultado

    def launch_screen(self):
        self.limpiar()
        self.label("Xnerv ready to launch.", self.sh * 0.38,
                   size=30, bold=True, familia="SpaceX")

        def launch():
            play_async(B4_SOUND)
            with open("xnerv_perfil.json", "w") as f:
                json.dump(perfil, f, indent=2)
            try:
                client = udp_client.SimpleUDPClient("127.0.0.1", 57120)
                client.send_message("/xnerv/launch", 1)
                print(f"Mandando OSC a puerto 57120")
            except Exception as e:
                print(f"Error OSC: {e}")
            self.root.after(3000, self.root.destroy)

        self.boton("LAUNCH", self.sh * 0.58, launch)

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = XnervApp()
    app.run()