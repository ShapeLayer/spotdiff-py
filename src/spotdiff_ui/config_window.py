import tkinter as tk
from tkinter import messagebox
from spotdiff_py.config import Config


class ConfigWindow:
    def __init__(self, parent, config: Config, on_apply=None):
        self.parent = parent
        self.config = config
        self.on_apply = on_apply or (lambda: None)

    def open(self):
        win = tk.Toplevel(self.parent)
        win.title("settings")
        win.grab_set()

        entries = {}
        fields = [
            (
                "gaussian_ksize",
                "Gaussian ksize (W,H)",
                ",".join(map(str, self.config.gaussian_ksize)),
            ),
            ("diff_threshold", "Difference threshold", self.config.diff_threshold),
            ("min_contour_area", "Min contour area", self.config.min_contour_area),
        ]

        for i, (key, label, value) in enumerate(fields):
            tk.Label(win, text=label).grid(row=i, column=0, sticky="w", padx=8, pady=4)
            ent = tk.Entry(win)
            ent.insert(0, str(value))
            ent.grid(row=i, column=1, sticky="ew", padx=8, pady=4)
            entries[key] = ent

        win.columnconfigure(1, weight=1)

        def apply_config():
            try:
                updates = {}
                for key, ent in entries.items():
                    text = ent.get().strip()
                    if key == "gaussian_ksize":
                        parts = [int(p.strip()) for p in text.split(",") if p.strip()]
                        if len(parts) != 2:
                            raise ValueError("gaussian ksize must have two integers")
                        updates[key] = tuple(parts)
                    else:
                        updates[key] = int(text)

                self.config.update(**updates)
                self.on_apply()
                win.destroy()
            except ValueError:
                messagebox.showerror("error", "Invalid config value")

        btns = tk.Frame(win)
        btns.grid(row=len(fields) + 1, column=0, columnspan=2, pady=8)
        tk.Button(btns, text="apply", command=apply_config).pack(side="left", padx=4)
        tk.Button(btns, text="cancel", command=win.destroy).pack(side="left", padx=4)

        return win
