import base64
import tkinter as tk
from tkinter import filedialog, messagebox
import cv2
from spotdiff_py.config import Config
from spotdiff_py.recognition import SpotDiffRecognizer, SpotDiffRequest
from spotdiff_ui.config_window import ConfigWindow


class SpotDiffApp:
    def __init__(self, root):
        self.root = root
        self.root.title("spotdiff ui")
        self.config = Config()
        self.recognizer = SpotDiffRecognizer(self.config)
        self.config_window = ConfigWindow(self.root, self.config, on_apply=self._on_config_applied)

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=10)
        self.btn_load = tk.Button(btn_frame, text="load image", command=self.load_files)
        self.btn_load.pack(side="left", padx=(0, 6))
        tk.Button(btn_frame, text="settings", command=self.config_window.open).pack(side="left")

        self.count_var = tk.StringVar(value="diff: -")
        tk.Label(root, textvariable=self.count_var, font=("Arial", 11, "bold")).pack(pady=(0, 6))

        self.diff_items = []  # (id_str, pair_idx, bbox)
        self.images = []  # keep PhotoImage references alive
        self.frames_data = []  # store (pair_idx, title, frame_bgr, bboxes)

        self.gallery_columns = 2
        self.gallery_column_spacing = 12
        self.gallery_row_spacing = 12
        self.gallery_min_width = 300
        self.gallery_max_height = 600

        self.annotation_circle_color = (0, 0, 255)
        self.annotation_circle_thickness = 3
        self.annotation_circle_radius_scale = 0.6

        main_frame = tk.Frame(root)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        list_container = tk.Frame(main_frame)
        list_container.pack(side="left", fill="y", padx=(0, 12))
        tk.Label(list_container, text="Differences", font=("Arial", 11, "bold")).pack(anchor="w")
        list_frame = tk.Frame(list_container)
        list_frame.pack(fill="y", expand=True)
        self.diff_list = tk.Listbox(list_frame, selectmode="extended", height=8)
        self.diff_list.pack(side="left", fill="both", expand=True)
        scrollbar = tk.Scrollbar(list_frame, orient="vertical", command=self.diff_list.yview)
        scrollbar.pack(side="right", fill="y")
        self.diff_list.config(yscrollcommand=scrollbar.set)
        self.diff_list.bind("<<ListboxSelect>>", self._on_select_diff)

        self.output_frame = tk.Frame(main_frame)
        self.output_frame.pack(side="left", fill="both", expand=True)

        self.image_canvas = tk.Canvas(self.output_frame, highlightthickness=0)
        self.image_canvas.pack(side="left", fill="both", expand=True)
        self.canvas_scrollbar = tk.Scrollbar(self.output_frame, orient="vertical", command=self.image_canvas.yview)
        self.canvas_scrollbar.pack(side="right", fill="y")
        self.image_canvas.configure(yscrollcommand=self.canvas_scrollbar.set)

        self.image_inner = tk.Frame(self.image_canvas)
        self.canvas_window = self.image_canvas.create_window((0, 0), window=self.image_inner, anchor="nw")
        self.image_inner.bind("<Configure>", self._on_inner_configure)
        self.image_canvas.bind("<Configure>", self._on_canvas_configure)

        self.root.bind("<Configure>", self._on_resize)

        self.file_paths = []

    def load_files(self):
        paths = filedialog.askopenfilenames()
        if paths:
            self.file_paths = list(paths)
            self.process()

    def process(self, show_summary=True):
        if not self.file_paths:
            return

        req = SpotDiffRequest(paths=self.file_paths)
        results = self.recognizer.run(req)

        if not results:
            messagebox.showerror("error", "No comparable frames found.")
            return

        # clear previous outputs
        self.frames_data.clear()
        self.diff_items.clear()
        self.diff_list.delete(0, tk.END)
        self._clear_output()

        total_diffs = 0
        for idx, res in enumerate(results, start=1):
            total_diffs += res.diff_count
            labeled_frames = [
                ("Reference", res.reference),
                ("Target", res.target),
                # ("Overlay", res.overlay),
            ]

            for title, frame_bgr in labeled_frames:
                if frame_bgr is None:
                    continue
                self.frames_data.append((idx, title, frame_bgr, res.bboxes))

            for j, bbox in enumerate(res.bboxes, start=1):
                item_id = f"{idx}:{j}"
                self.diff_items.append((item_id, idx, bbox))
                self.diff_list.insert(tk.END, f"{idx} pair - diff {j}")

        self.count_var.set(f"diff: {total_diffs}")

        self._render_frames()

        if show_summary:
            messagebox.showinfo("result", f"Displayed {len(results)} comparison pairs.")

    def _annotate(self, frame_bgr, bboxes, selected_ids, pair_idx):
        if frame_bgr is None:
            return frame_bgr

        annotated = frame_bgr.copy()
        active = bboxes
        if selected_ids:
            active = [b for i, b in enumerate(bboxes, start=1) if f"{pair_idx}:{i}" in selected_ids]

        for x, y, w, h in active:
            cx, cy = x + w // 2, y + h // 2
            radius = int(max(w, h) * self.annotation_circle_radius_scale)
            cv2.circle(
                annotated,
                (cx, cy),
                radius,
                self.annotation_circle_color,
                self.annotation_circle_thickness,
            )
        return annotated

    def _clear_output(self):
        for child in self.image_inner.winfo_children():
            child.destroy()
        self.images.clear()
        self.image_canvas.yview_moveto(0)

    def _render_frames(self):
        if not self.frames_data:
            return

        self._clear_output()

        columns = max(1, self.gallery_columns)
        column_gap = max(0, self.gallery_column_spacing)
        row_gap = max(0, self.gallery_row_spacing)
        max_h = self.gallery_max_height

        container_width = max(self.gallery_min_width * columns, self.output_frame.winfo_width())
        total_gap = column_gap * (columns - 1)
        available_w = max(self.gallery_min_width, (container_width - total_gap) / columns)

        selected = self._selected_ids()
        for col in range(columns):
            self.image_inner.grid_columnconfigure(col, weight=1)

        tile_row = 0
        tile_col = 0
        for idx, title, frame_bgr, bboxes in self.frames_data:
            annotated = self._annotate(frame_bgr, bboxes, selected, idx)
            frame_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
            h, w = frame_rgb.shape[:2]
            scale = min(available_w / w, max_h / h, 1.0)
            new_w, new_h = int(w * scale), int(h * scale)
            resized = cv2.resize(frame_rgb, (new_w, new_h))

            resized_bgr = cv2.cvtColor(resized, cv2.COLOR_RGB2BGR)
            success, buffer = cv2.imencode(".png", resized_bgr)
            if not success:
                continue

            img_b64 = base64.b64encode(buffer).decode("ascii")
            img_tk = tk.PhotoImage(data=img_b64, master=self.root)
            self.images.append(img_tk)

            tile = tk.Frame(self.image_inner)
            tk.Label(tile, text=f"{idx}. {title}", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 4))
            tk.Label(tile, image=img_tk).pack()
            tile.grid(row=tile_row, column=tile_col, padx=column_gap // 2, pady=row_gap // 2, sticky="n")

            tile_col += 1
            if tile_col >= columns:
                tile_col = 0
                tile_row += 1

        self.image_inner.update_idletasks()
        self.image_canvas.configure(scrollregion=self.image_canvas.bbox("all"))
        self.image_canvas.yview_moveto(0)

    def _on_config_applied(self):
        self.recognizer.config = self.config
        if self.file_paths:
            self.process(show_summary=False)

    def _on_inner_configure(self, event):
        self.image_canvas.configure(scrollregion=self.image_canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self.image_canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_resize(self, event):
        # Re-render images to fit new window width
        if event.widget is self.root and self.frames_data:
            self._render_frames()

    def _on_select_diff(self, event):
        self._render_frames()

    def _selected_ids(self):
        selected = set()
        for idx in self.diff_list.curselection():
            text = self.diff_list.get(idx)
            # text format: "{pair} pair - diff {j}"
            parts = text.replace(" pair - diff ", ":").split(":")
            if len(parts) >= 2:
                selected.add(f"{parts[0]}:{parts[1]}")
        return selected


def main():
    root = tk.Tk()
    app = SpotDiffApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
