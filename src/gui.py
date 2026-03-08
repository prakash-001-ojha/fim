import os
import time
import threading
import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk

from .core.file_scanner import FileScanner
from .core.database import BaselineStorage
from .core.reporter import IntegrityChecker
from .core.monitor import RealTimeMonitor


ctk.set_default_color_theme("blue")
ctk.set_appearance_mode("dark")


class FIMApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("FIM Guard Pro")
        self.geometry("1280x780")
        self.minsize(1100, 700)

        self.storage = BaselineStorage()
        self.scanner = FileScanner(ignore_dirs=[".git", "__pycache__", "venv", ".venv"])
        self.monitor = None

        self._build_ui()
        self._update_clock()
        self._set_status("Ready", "green")

    def _build_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=260, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(9, weight=1)

        self.logo = ctk.CTkLabel(
            self.sidebar,
            text="FIM Guard Pro",
            font=ctk.CTkFont(size=26, weight="bold")
        )
        self.logo.grid(row=0, column=0, padx=20, pady=(24, 8), sticky="w")

        self.subtitle = ctk.CTkLabel(
            self.sidebar,
            text="File Integrity Monitor",
            text_color=("gray40", "gray70")
        )
        self.subtitle.grid(row=1, column=0, padx=20, pady=(0, 16), sticky="w")

        self.theme_label = ctk.CTkLabel(self.sidebar, text="Appearance Mode")
        self.theme_label.grid(row=2, column=0, padx=20, pady=(8, 6), sticky="w")

        self.theme_switch = ctk.CTkSegmentedButton(
            self.sidebar,
            values=["Dark", "Light", "System"],
            command=self.change_theme
        )
        self.theme_switch.grid(row=3, column=0, padx=20, pady=(0, 16), sticky="ew")
        self.theme_switch.set("Dark")

        self.scale_label = ctk.CTkLabel(self.sidebar, text="UI Scale")
        self.scale_label.grid(row=4, column=0, padx=20, pady=(4, 6), sticky="w")

        self.scale_slider = ctk.CTkSlider(
            self.sidebar,
            from_=80,
            to=130,
            number_of_steps=10,
            command=self.change_scale
        )
        self.scale_slider.grid(row=5, column=0, padx=20, pady=(0, 6), sticky="ew")
        self.scale_slider.set(100)

        self.scale_value = ctk.CTkLabel(self.sidebar, text="100%")
        self.scale_value.grid(row=6, column=0, padx=20, pady=(0, 16), sticky="w")

        self.clock_label = ctk.CTkLabel(
            self.sidebar,
            text="--:--:--",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.clock_label.grid(row=7, column=0, padx=20, pady=(12, 4), sticky="w")

        self.status_badge = ctk.CTkLabel(
            self.sidebar,
            text="● Ready",
            fg_color=("#d1fae5", "#0f3d2e"),
            text_color=("#065f46", "#86efac"),
            corner_radius=16,
            padx=12,
            pady=8
        )
        self.status_badge.grid(row=8, column=0, padx=20, pady=(8, 12), sticky="w")

        self.footer = ctk.CTkLabel(
            self.sidebar,
            text="Modern monitoring UI\nwith light/dark theme",
            justify="left",
            text_color=("gray45", "gray70")
        )
        self.footer.grid(row=10, column=0, padx=20, pady=20, sticky="sw")

        self.main = ctk.CTkFrame(self, corner_radius=0)
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(3, weight=1)

        self.header = ctk.CTkFrame(self.main, height=90)
        self.header.grid(row=0, column=0, sticky="ew", padx=18, pady=18)
        self.header.grid_columnconfigure(0, weight=1)

        self.title_label = ctk.CTkLabel(
            self.header,
            text="Security Dashboard",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        self.title_label.grid(row=0, column=0, padx=18, pady=(16, 0), sticky="w")

        self.desc_label = ctk.CTkLabel(
            self.header,
            text="Track file changes, build baselines, and flag suspicious activity.",
            text_color=("gray35", "gray70")
        )
        self.desc_label.grid(row=1, column=0, padx=18, pady=(0, 16), sticky="w")

        self.cards = ctk.CTkFrame(self.main, fg_color="transparent")
        self.cards.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 12))
        for i in range(4):
            self.cards.grid_columnconfigure(i, weight=1)

        self.card_total = self._make_stat_card(self.cards, 0, "Scanned Files", "0", "blue")
        self.card_added = self._make_stat_card(self.cards, 1, "Added", "0", "green")
        self.card_modified = self._make_stat_card(self.cards, 2, "Modified", "0", "orange")
        self.card_deleted = self._make_stat_card(self.cards, 3, "Deleted", "0", "red")

        self.dir_panel = ctk.CTkFrame(self.main)
        self.dir_panel.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 12))
        self.dir_panel.grid_columnconfigure(0, weight=1)

        self.dir_title = ctk.CTkLabel(
            self.dir_panel,
            text="Directories",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.dir_title.grid(row=0, column=0, padx=16, pady=(14, 8), sticky="w")

        self.dir_list = tk.Listbox(
            self.dir_panel,
            height=5,
            bg="#111827",
            fg="#f9fafb",
            selectbackground="#2563eb",
            selectforeground="white",
            relief="flat",
            highlightthickness=0,
            borderwidth=0,
        )
        self.dir_list.grid(row=1, column=0, columnspan=4, sticky="ew", padx=16, pady=(0, 12))

        self.btn_add = ctk.CTkButton(self.dir_panel, text="Add Directory", command=self.add_directory)
        self.btn_add.grid(row=2, column=0, padx=(16, 8), pady=(0, 16), sticky="w")

        self.btn_remove = ctk.CTkButton(self.dir_panel, text="Remove Selected", command=self.remove_directory)
        self.btn_remove.grid(row=2, column=1, padx=8, pady=(0, 16), sticky="w")

        self.btn_demo = ctk.CTkButton(self.dir_panel, text="Add Demo Folder", command=self.add_demo_folder)
        self.btn_demo.grid(row=2, column=2, padx=8, pady=(0, 16), sticky="w")

        self.actions = ctk.CTkFrame(self.main)
        self.actions.grid(row=3, column=0, sticky="nsew", padx=18, pady=(0, 18))
        self.actions.grid_columnconfigure(0, weight=1)
        self.actions.grid_rowconfigure(2, weight=1)

        self.action_bar = ctk.CTkFrame(self.actions, fg_color="transparent")
        self.action_bar.grid(row=0, column=0, sticky="ew", padx=14, pady=(14, 10))

        self.btn_baseline = ctk.CTkButton(
            self.action_bar, text="Create Baseline", height=40, command=self.create_baseline_thread
        )
        self.btn_baseline.pack(side="left", padx=6)

        self.btn_check = ctk.CTkButton(
            self.action_bar, text="Check Integrity", height=40, command=self.check_integrity_thread
        )
        self.btn_check.pack(side="left", padx=6)

        self.btn_monitor = ctk.CTkButton(
            self.action_bar, text="Start Monitoring", height=40, command=self.start_monitoring
        )
        self.btn_monitor.pack(side="left", padx=6)

        self.btn_stop = ctk.CTkButton(
            self.action_bar,
            text="Stop Monitoring",
            height=40,
            fg_color=("#dc2626", "#7f1d1d"),
            hover_color=("#b91c1c", "#991b1b"),
            command=self.stop_monitoring
        )
        self.btn_stop.pack(side="left", padx=6)

        self.btn_export = ctk.CTkButton(
            self.action_bar, text="Export Log", height=40, command=self.export_log
        )
        self.btn_export.pack(side="right", padx=6)

        self.progress = ctk.CTkProgressBar(self.actions, mode="indeterminate")
        self.progress.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 10))
        self.progress.set(0)

        self.log_title = ctk.CTkLabel(
            self.actions,
            text="Live Activity / Threat Log",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.log_title.grid(row=2, column=0, sticky="nw", padx=18, pady=(0, 6))

        self.log_box = tk.Text(
            self.actions,
            wrap="word",
            bg="#0b1220",
            fg="#e5e7eb",
            insertbackground="white",
            relief="flat",
            padx=12,
            pady=12,
            font=("Consolas", 11),
            height=18
        )
        self.log_box.grid(row=2, column=0, sticky="nsew", padx=18, pady=(34, 18))

        self.log_box.tag_config("green", foreground="#22c55e")
        self.log_box.tag_config("red", foreground="#ef4444")
        self.log_box.tag_config("yellow", foreground="#f59e0b")
        self.log_box.tag_config("blue", foreground="#60a5fa")
        self.log_box.tag_config("white", foreground="#f8fafc")

        self.log("Application started.", "green")
        self.log("Tip: Add a folder, create a baseline, then modify a file and run Check Integrity.", "blue")

    def _make_stat_card(self, parent, col, title, value, color):
        colors = {
            "blue": (("#dbeafe", "#1e3a8a"), ("#1d4ed8", "#bfdbfe")),
            "green": (("#dcfce7", "#14532d"), ("#15803d", "#bbf7d0")),
            "orange": (("#ffedd5", "#7c2d12"), ("#ea580c", "#fed7aa")),
            "red": (("#fee2e2", "#7f1d1d"), ("#dc2626", "#fecaca")),
        }
        fg, txt = colors[color]

        frame = ctk.CTkFrame(parent)
        frame.grid(row=0, column=col, padx=6, pady=0, sticky="ew")
        frame.grid_columnconfigure(0, weight=1)

        label = ctk.CTkLabel(frame, text=title, text_color=("gray35", "gray70"))
        label.grid(row=0, column=0, padx=14, pady=(12, 2), sticky="w")

        value_label = ctk.CTkLabel(
            frame,
            text=value,
            font=ctk.CTkFont(size=28, weight="bold"),
            fg_color=fg,
            text_color=txt,
            corner_radius=16,
            padx=14,
            pady=8
        )
        value_label.grid(row=1, column=0, padx=14, pady=(0, 14), sticky="w")

        return value_label

    def change_theme(self, mode):
        ctk.set_appearance_mode(mode.lower())

    def change_scale(self, value):
        scale = int(value)
        ctk.set_widget_scaling(scale / 100)
        self.scale_value.configure(text=f"{scale}%")

    def _update_clock(self):
        self.clock_label.configure(text=time.strftime("%H:%M:%S"))
        self.after(1000, self._update_clock)

    def _set_status(self, text, color):
        styles = {
            "green": {
                "fg_color": ("#d1fae5", "#0f3d2e"),
                "text_color": ("#065f46", "#86efac"),
            },
            "red": {
                "fg_color": ("#fee2e2", "#3f1010"),
                "text_color": ("#991b1b", "#fca5a5"),
            },
            "yellow": {
                "fg_color": ("#fef3c7", "#3f2d06"),
                "text_color": ("#92400e", "#fde68a"),
            },
            "blue": {
                "fg_color": ("#dbeafe", "#102b52"),
                "text_color": ("#1d4ed8", "#93c5fd"),
            },
        }
        style = styles[color]
        self.status_badge.configure(
            text=f"● {text}",
            fg_color=style["fg_color"],
            text_color=style["text_color"]
        )

    def log(self, message, color="white"):
        timestamp = time.strftime("%H:%M:%S")
        self.log_box.insert("end", f"[{timestamp}] ", "blue")
        self.log_box.insert("end", message + "\n", color)
        self.log_box.see("end")

    def get_directories(self):
        return list(self.dir_list.get(0, tk.END))

    def add_directory(self):
        path = filedialog.askdirectory()
        if path:
            self.dir_list.insert(tk.END, path)
            self.log(f"Directory added: {path}", "green")

    def remove_directory(self):
        selected = self.dir_list.curselection()
        if selected:
            path = self.dir_list.get(selected[0])
            self.dir_list.delete(selected[0])
            self.log(f"Directory removed: {path}", "yellow")

    def add_demo_folder(self):
        demo = os.path.abspath("demo_folder")
        os.makedirs(demo, exist_ok=True)
        demo_file = os.path.join(demo, "sample.txt")
        if not os.path.exists(demo_file):
            with open(demo_file, "w", encoding="utf-8") as f:
                f.write("hello from demo folder\n")
        self.dir_list.insert(tk.END, demo)
        self.log(f"Demo folder ready: {demo}", "green")

    def set_busy(self, busy=True):
        if busy:
            self.progress.start()
            self._set_status("Working", "yellow")
        else:
            self.progress.stop()

    def create_baseline_thread(self):
        threading.Thread(target=self.create_baseline, daemon=True).start()

    def check_integrity_thread(self):
        threading.Thread(target=self.check_integrity, daemon=True).start()

    def create_baseline(self):
        dirs = self.get_directories()
        if not dirs:
            self.log("No directories selected.", "red")
            self._set_status("No Directories", "red")
            return

        self.set_busy(True)
        self.log("Creating baseline...", "yellow")

        all_records = []
        for d in dirs:
            try:
                ht = self.scanner.scan_directory(d)
                all_records.extend([v for _, v in ht.items()])
                self.log(f"Scanned: {d}", "green")
            except Exception as e:
                self.log(f"Scan error in {d}: {e}", "red")

        self.storage.save_to_json(all_records)
        self.storage.save_to_db(all_records)

        self.card_total.configure(text=str(len(all_records)))
        self.card_added.configure(text="0")
        self.card_modified.configure(text="0")
        self.card_deleted.configure(text="0")

        self.log(f"Baseline saved with {len(all_records)} files.", "green")
        self._set_status("Baseline Ready", "green")
        self.set_busy(False)

    def check_integrity(self):
        dirs = self.get_directories()
        if not dirs:
            self.log("No directories selected.", "red")
            self._set_status("No Directories", "red")
            return

        baseline = self.storage.load_from_db()
        if not baseline:
            self.log("No baseline found. Create baseline first.", "red")
            self._set_status("Missing Baseline", "red")
            return

        self.set_busy(True)
        self.log("Checking integrity...", "yellow")

        current_records = []
        for d in dirs:
            try:
                ht = self.scanner.scan_directory(d)
                current_records.extend([v for _, v in ht.items()])
            except Exception as e:
                self.log(f"Scan error in {d}: {e}", "red")

        changes = IntegrityChecker.compare(baseline, current_records)

        added = len(changes["added"])
        modified = len(changes["modified"])
        deleted = len(changes["deleted"])

        self.card_total.configure(text=str(len(current_records)))
        self.card_added.configure(text=str(added))
        self.card_modified.configure(text=str(modified))
        self.card_deleted.configure(text=str(deleted))

        if added == 0 and modified == 0 and deleted == 0:
            self.log("No unusual changes detected. System looks clean.", "green")
            self._set_status("Secure", "green")
        else:
            self.log("Unusual activity detected.", "red")
            self._set_status("Threat Detected", "red")

        for item in changes["added"]:
            self.log(f"ADDED    {item.path}", "green")

        for old, new in changes["modified"]:
            self.log(f"MODIFIED {old.path}", "yellow")

        for item in changes["deleted"]:
            self.log(f"DELETED  {item.path}", "red")

        self.set_busy(False)

    def start_monitoring(self):
        dirs = self.get_directories()
        if not dirs:
            self.log("No directories selected.", "red")
            self._set_status("No Directories", "red")
            return

        if self.monitor:
            self.log("Monitoring already running.", "yellow")
            return

        self.monitor = RealTimeMonitor(dirs)
        self.monitor.event_handler.callback = self.log_event
        self.monitor.start()
        self.log("Real-time monitoring started.", "green")
        self._set_status("Monitoring Live", "blue")

    def log_event(self, event_type, path):
        event_type = event_type.lower()
        color = "yellow"
        if event_type == "created":
            color = "green"
        elif event_type == "deleted":
            color = "red"
        elif event_type == "modified":
            color = "yellow"

        self.log(f"{event_type.upper():8} {path}", color)

    def stop_monitoring(self):
        if self.monitor:
            self.monitor.stop()
            self.monitor = None
            self.log("Monitoring stopped.", "yellow")
            self._set_status("Stopped", "yellow")

    def export_log(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt")]
        )
        if not path:
            return

        with open(path, "w", encoding="utf-8") as f:
            f.write(self.log_box.get("1.0", "end"))
        self.log(f"Log exported to {path}", "green")


def main():
    app = FIMApp()
    app.mainloop()


if __name__ == "__main__":
    main()
