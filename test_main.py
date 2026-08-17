import tkinter as tk
from background_main import BackgroundEngine
from text_engine import TextEngine
from sphere_engine import SphereEngine

class TestMain:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("XNERV — Test")
        self.root.configure(bg="black")
        self.root.attributes("-fullscreen", True)
        self.root.bind("<Escape>", lambda e: self.root.destroy())

        self.sw = self.root.winfo_screenwidth()
        self.sh = self.root.winfo_screenheight()

        self.canvas = tk.Canvas(self.root, width=self.sw, height=self.sh,
                                bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.bg = BackgroundEngine(self.canvas, self.sw, self.sh)
        self.bg.animar_brillo(self.root)
        self.text = TextEngine(self.canvas, self.root, self.sw, self.sh)

        self.canvas.create_text(
            int(self.sw * 0.02), int(self.sh * 0.06),
            text="Xnerv",
            font=("SpaceX", 30, "bold"),
            fill="#e0e0e0",
            anchor="w"
        )

        self.sphere = SphereEngine(self.canvas, self.root, self.sw, self.sh)
        self.sphere.animar()
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = TestMain()
    app.run()