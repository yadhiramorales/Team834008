import tkinter as tk
from playlist import open_playlist
from library import open_library
from player_bar import create_player_bar

BOX_W = 200   # placeholder box width (px)
BOX_H = 200   # placeholder box height (px)
BOX_PAD = 20  # space between boxes

root = tk.Tk()
root.title("Music Player")
root.geometry("1100x750")

create_player_bar(root)

main_frame = tk.Frame(root)
main_frame.pack(fill="both", expand=True)

# welcome text
label = tk.Label(main_frame, text="Welcome to (insert creative app name)!")
label.pack(pady=5)

# Button to open the playlist page
button = tk.Button(
    main_frame,
    text="Playlist",
    command=lambda: open_playlist(root, main_frame)
)
button.pack(pady=20)

# Button to open the music library page
library_button = tk.Button(
    main_frame,
    text="Music Library",
    command=lambda: open_library(root, main_frame)
)
library_button.pack(pady=5)

# home content suggestions on left and favorites on the right
content = tk.Frame(main_frame)
content.pack(fill="both", expand=True)

# suggestions 2 x 3
suggestions_frame = tk.Frame(content)
suggestions_frame.grid(row=0, column=0, sticky="nsew")

# vertical divider
divider = tk.Frame(content, width=2, bg="grey")
divider.grid(row=0, column=1, sticky="ns", pady=20)

# favorites column 1 x 3
favorites_frame = tk.Frame(content)
favorites_frame.grid(row=0, column=2, sticky="nsew")


content.grid_columnconfigure(0, weight=3)
content.grid_columnconfigure(1, weight=0)
content.grid_columnconfigure(2, weight=1)
content.grid_rowconfigure(0, weight=1)


def make_box(parent, text, row, col):
    #this makes a fixed-size placeholder box at the given grid position
    box = tk.Frame(parent, width=BOX_W, height=BOX_H, bg="white",
                   highlightbackground="gray", highlightthickness=1)
    box.grid_propagate(False)
    box.grid(row=row, column=col, padx=BOX_PAD // 2, pady=BOX_PAD // 2)

    tk.Label(box, text=text, bg="white").place(relx=0.5, rely=0.5, anchor="center")
    return box


# Suggestions: 2 columns x 3 rows
for row in range(3):
    for col in range(2):
        n = row * 2 + col + 1
        make_box(suggestions_frame, f"Suggestion {n}", row, col)

# Favorites: 1 column x 3 rows
for row in range(3):
    make_box(favorites_frame, f"Favorite {row + 1}", row, 0)

root.mainloop()