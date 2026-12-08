import tkinter as tk
from tkinter import ttk

from playlist import open_playlist
from library import open_library


class MusicApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Music App")
        self.root.geometry("1100x750")
        self.root.minsize(800, 600)

        self.setup_styles()
        self.build_layout()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Sidebar.TFrame",
            background="#0b2f05"
        )

        style.configure(
            "Main.TFrame",
            background="#f1ffec"
        )
        # TODO: maybe change font later
        style.configure(
            "Title.TLabel",
            background="#f1ffec",
            foreground="#0b2f05",
            font=("Arial", 26, "bold")
        )

        style.configure(
            "SidebarButton.TButton",
            background="#0b2f05",
            foreground="white",
            font=("Arial", 12),
            padding=12,
            borderwidth=0
        )

        style.configure(
            "Card.TFrame",
            background="white",
            relief="flat"
        )

        style.configure(
            "CardTitle.TLabel",
            background="white",
            foreground="#0b2f05",
            font=("Arial", 13, "bold")
        )

    def build_layout(self):
        self.root.columnconfigure(0, weight=0)
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)

        # Sidebar
        sidebar = ttk.Frame(self.root, style="Sidebar.TFrame", width=220)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        app_name = tk.Label(
            sidebar,
            text="♪ [Music App Name]",  # TODO: rename to actual app name
            bg="#0b2f05",
            fg="white",
            font=("Arial", 20, "bold")  # TODO: also change font style
        )
        app_name.pack(pady=(35, 45))

        ttk.Button(
            sidebar,
            text="⌂  Home",
            style="SidebarButton.TButton",
            command=self.show_home
        ).pack(fill="x", padx=20, pady=5)

        ttk.Button(
            sidebar,
            text="♫  Playlist",
            style="SidebarButton.TButton",
            command=lambda: open_playlist(
                self.root,
                self.main_area,
                self.show_home
            )
        ).pack(fill="x", padx=20, pady=5)

        ttk.Button(
            sidebar,
            text="▣  Music Library",
            style="SidebarButton.TButton",
            command=lambda: open_library(
                self.root,
                self.main_area,
                self.show_home
            )
        ).pack(fill="x", padx=20, pady=5)

        # Main area
        self.main_area = ttk.Frame(self.root, style="Main.TFrame")
        self.main_area.grid(row=0, column=1, sticky="nsew")
        self.main_area.columnconfigure(0, weight=1)
        self.main_area.rowconfigure(1, weight=1)

        self.show_home()

    def show_home(self):
        for widget in self.main_area.winfo_children():
            widget.destroy()

        # Header
        header = ttk.Frame(self.main_area, style="Main.TFrame")
        header.grid(row=0, column=0, sticky="ew", padx=35, pady=(30, 20))

        ttk.Label(
            header,
            text="Welcome back!",
            style="Title.TLabel"
        ).pack(anchor="w")

        # Content
        content = ttk.Frame(self.main_area, style="Main.TFrame")
        content.grid(row=1, column=0, sticky="nsew", padx=35, pady=10)

        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=2)
        content.rowconfigure(1, weight=1)

        ttk.Label(
            content,
            text="Suggestions",
            style="Title.TLabel",
            font=("Arial", 18, "bold")
        ).grid(row=0, column=0, sticky="w", padx=(40, 0), pady=(0, 15))

        ttk.Label(
            content,
            text="Favorites",
            style="Title.TLabel",
            font=("Arial", 18, "bold")
        ).grid(row=0, column=1, sticky="w", padx=(80, 0), pady=(0, 15))

        # Suggestions section
        suggestions = ttk.Frame(content, style="Main.TFrame")
        suggestions.grid(row=1, column=0, sticky="nsew", padx=(40, 0))

        for column in range(2):
            suggestions.columnconfigure(column, weight=1, uniform="cards")

        for row in range(3):
            suggestions.rowconfigure(row, weight=1)

        for row in range(3):
            for column in range(2):
                number = row * 2 + column + 1
                self.make_card(
                    suggestions,
                    f"Suggestion {number}",
                    row,
                    column,
                    padding=14
                )

        # Favorites section
        favorites = ttk.Frame(content, style="Main.TFrame")
        favorites.grid(
            row=1,
            column=1,
            sticky="nsew",
            padx=(80, 0)
        )

        favorites.rowconfigure((0, 1, 2), weight=1)

        for row in range(3):
            self.make_card(
                favorites,
                f"Favorite {row + 1}",
                row,
                0,
                padding=14
            )

    def make_card(self, parent, title, row, column, padding=8):
        card = ttk.Frame(parent, style="Card.TFrame")
        card.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=padding,
            pady=padding
        )

        card.columnconfigure(0, weight=1)
        card.rowconfigure(1, weight=1)

        # Placeholder for album art
        album_art = tk.Label(
            card,
            text="♪",
            bg="#ffffff",
            fg="#89e8da",
            font=("Arial", 36, "bold")
        )
        album_art.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=12,
            pady=(12, 8)
        )

        ttk.Label(
            card,
            text=title,
            style="CardTitle.TLabel"
        ).grid(
            row=1,
            column=0,
            sticky="sw",
            padx=12,
            pady=(0, 12)
        )


root = tk.Tk()
app = MusicApp(root)
root.mainloop()