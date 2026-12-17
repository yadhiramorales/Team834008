import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json
import os
from mutagen import File
import player
import random


# Library data
LIBRARY_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "library.json"
)

songs = []


# Save music library
def save_library():
    with open(LIBRARY_FILE, "w", encoding="utf-8") as file:
        json.dump(songs, file, indent=4, ensure_ascii=False)


# Load music library
def load_library():
    global songs

    try:
        with open(LIBRARY_FILE, "r", encoding="utf-8") as file:
            songs = json.load(file)

    except FileNotFoundError:
        songs = []


# Convert seconds to minutes and seconds
def format_duration(seconds):
    minutes = int(seconds) // 60
    seconds = int(seconds) % 60

    return f"{minutes}:{seconds:02d}"


# Extract music metadata
def get_music_info(path):
    audio = File(path, easy=True)

    if audio is None or audio.info is None:
        raise ValueError("Unable to read music file.")

    tags = audio.tags or {}

    title = tags.get(
        "title",
        [os.path.splitext(os.path.basename(path))[0]]
    )[0]

    artist = tags.get("artist", ["Unknown Artist"])[0]
    album = tags.get("album", ["Unknown Album"])[0]

    duration = int(audio.info.length)

    return {
        "title": title,
        "artist": artist,
        "album": album,
        "duration": duration,
        "path": os.path.realpath(path)
    }

PLAYLISTS_FILE = "playlists.json"  # same relative path playlist.py uses


def add_file_to_library(path):
    path = os.path.realpath(path)

    if not path.lower().endswith(player.SUPPORTED):
        raise ValueError("Only MP3, WAV and OGG files can be added.")

    load_library()

    for song in songs:
        if song["path"] == path:
            return song

    song = get_music_info(path)
    songs.append(song)
    save_library()
    return song


def import_playlist_songs():
    load_library()

    if not os.path.exists(PLAYLISTS_FILE):
        return

    try:
        with open(PLAYLISTS_FILE, "r", encoding="utf-8") as file:
            playlist_data = json.load(file)
    except (json.JSONDecodeError, OSError):
        return

    known = {song["path"] for song in songs}
    changed = False

    for entries in playlist_data.values():
        for entry in entries:
            path = entry["path"] if isinstance(entry, dict) else entry
            real = os.path.realpath(path)

            if real in known or not os.path.exists(real):
                continue
            if not real.lower().endswith(player.SUPPORTED):
                continue

            try:
                songs.append(get_music_info(real))
                known.add(real)
                changed = True
            except Exception:
                pass

    if changed:
        save_library()

# Open Music Library page
def open_library(root, main_frame, show_home):

    import_playlist_songs()

    for widget in main_frame.winfo_children():
        widget.destroy()

    library_frame = tk.Frame(main_frame, bg="#f1ffec")
    library_frame.grid(row=0, column=0, sticky="nsew")

    main_frame.grid_rowconfigure(0, weight=1)
    main_frame.grid_columnconfigure(0, weight=1)

    # Top navigation bar
    top_frame = tk.Frame(library_frame, bg="#f1ffec")
    top_frame.pack(fill="x", padx=20, pady=10)

    # Return to main page
    def go_back():
        show_home()

    tk.Button(
        top_frame,
        text="Back",
        command=go_back,
        bg="#ffffff",
        fg="#0b2f05",
        relief="flat",
        padx=14,
        pady=8
    ).pack(side="left")

    # Page title
    tk.Label(
        library_frame,
        text="Music Library",
        font=("Arial", 24, "bold"),
        bg="#f1ffec",
        fg="#0b2f05"
    ).pack(pady=15)

    # Search and sort controls
    controls = tk.Frame(library_frame, bg="#f1ffec")
    controls.pack(fill="x", padx=20, pady=10)

    search_text = tk.StringVar()

    tk.Label(
        controls,
        text="Search:",
        bg="#f1ffec",
        fg="#0b2f05"
    ).pack(side="left")

    tk.Entry(
        controls,
        textvariable=search_text,
        width=30,
        bg="#ffffff",
        fg="#0b2f05",
        relief="flat"
    ).pack(side="left", padx=5)

    sort_choice = tk.StringVar(value="Date Added")

    tk.Label(
        controls,
        text="Sort by:",
        bg="#f1ffec",
        fg="#0b2f05"
    ).pack(side="left", padx=(20, 5))

    tk.OptionMenu(
        controls,
        sort_choice,
        "Date Added",
        "Title",
        "Artist",
        "Album",
        "Duration"
    ).pack(side="left")

    # Music table
    table_frame = tk.Frame(library_frame, bg="#ffffff")
    table_frame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )

    columns = (
        "Title",
        "Artist",
        "Album",
        "Duration",
        "Favorite"
    )

    song_table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        selectmode="browse"
    )

    for column in columns:
        song_table.heading(column, text=column)

    song_table.column("Title", width=250)
    song_table.column("Artist", width=180)
    song_table.column("Album", width=180)
    song_table.column("Duration", width=90, anchor="center")
    song_table.column("Favorite", width=80, anchor="center")

    song_table.pack(side="left", fill="both", expand=True)

    # Scrollbar
    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=song_table.yview
    )

    scrollbar.pack(side="right", fill="y")

    song_table.configure(
        yscrollcommand=scrollbar.set
    )

    # Status message
    status = tk.Label(
        library_frame,
        text="",
        bg="#f1ffec",
        fg="#61705f"
    )

    status.pack(pady=5)

    # Refresh the music table
    def refresh_library(*args):

        # Remove existing rows
        for item in song_table.get_children():
            song_table.delete(item)

        # Keep original indices after searching and sorting
        displayed_songs = list(enumerate(songs))

        # Search songs
        query = search_text.get().strip().lower()

        if query:
            displayed_songs = [
                (i, song)
                for i, song in displayed_songs
                if query in song["title"].lower()
                or query in song["artist"].lower()
                or query in song["album"].lower()
            ]

        # Sort songs
        choice = sort_choice.get()

        if choice == "Title":
            displayed_songs.sort(
                key=lambda pair: pair[1]["title"].lower()
            )

        elif choice == "Artist":
            displayed_songs.sort(
                key=lambda pair: pair[1]["artist"].lower()
            )

        elif choice == "Album":
            displayed_songs.sort(
                key=lambda pair: pair[1]["album"].lower()
            )

        elif choice == "Duration":
            displayed_songs.sort(
                key=lambda pair: pair[1]["duration"]
            )

        # Display songs
        for i, song in displayed_songs:

            song_table.insert(
                "",
                "end",
                iid=str(i),
                values=(
                    song["title"],
                    song["artist"],
                    song["album"],
                    format_duration(song["duration"]),
                    "★" if song.get("favorite") else ""
                )
            )

        status.config(
            text=f"{len(displayed_songs)} of {len(songs)} songs"
        )

    # Import music files
    def add_music():

        paths = filedialog.askopenfilenames(
            title="Select Music Files",
            filetypes=[
                ("Audio Files", "*.mp3 *.wav *.ogg"),
                ("MP3 Files", "*.mp3"),
                ("WAV Files", "*.wav"),
                ("OGG Files", "*.ogg")
            ]
        )

        if not paths:
            return

        added = 0
        duplicates = 0
        failed = []

        for path in paths:

            path = os.path.realpath(path)

            # Check supported file formats
            if not path.lower().endswith(player.SUPPORTED):
                failed.append(os.path.basename(path))
                continue

            # Prevent duplicate music files
            if any(song["path"] == path for song in songs):
                duplicates += 1
                continue

            try:
                song = get_music_info(path)
                songs.append(song)
                added += 1

            except Exception:
                failed.append(os.path.basename(path))

        save_library()
        refresh_library()

        message = (
            f"Added: {added}\n"
            f"Duplicates skipped: {duplicates}\n"
            f"Failed: {len(failed)}"
        )

        if failed:
            message += "\n\n" + "\n".join(failed)

        messagebox.showinfo("Import Music", message)

    # Get selected song index
    def get_selected_index():

        selected = song_table.selection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select a song."
            )
            return None

        return int(selected[0])

    # Play selected music
    # Play selected music, or a random song if nothing is selected
    def play_music(event=None):

        if not songs:
            return

        selected = song_table.selection()

        if selected:
            index = int(selected[0])
        else:
            index = random.randrange(len(songs))

            # highlights the random pick so the user can see which song is playing
            if song_table.exists(str(index)):
                song_table.selection_set(str(index))
                song_table.see(str(index))

        song = songs[index]

        try:
            player.play(song["path"])

            status.config(
                text=f"Playing: {song['title']}"
            )

        except Exception as error:
            messagebox.showerror(
                "Playback Error",
                str(error)
            )

    # Pause or resume music
    def pause_music():

        if player.current_path is None:
            return

        paused = player.toggle_pause()

        if paused:
            status.config(text="Paused")
        else:
            status.config(text="Playing")

    # Stop music
    def stop_music():
        player.stop()
        status.config(text="Stopped")

    def skip_music():

        if not songs:
            return

        current = next(
            (i for i, song in enumerate(songs) if song["path"] == player.current_path),
            None
        )

        next_index = 0 if current is None else (current + 1) % len(songs)
        song = songs[next_index]

        try:
            player.play(song["path"])
            status.config(text=f"Playing: {song['title']}")

            if song_table.exists(str(next_index)):
                song_table.selection_set(str(next_index))
                song_table.see(str(next_index))

        except Exception as error:
            messagebox.showerror("Playback Error", str(error))

    # Remove selected song from library
    def delete_music():

        index = get_selected_index()

        if index is None:
            return

        song = songs[index]

        confirmed = messagebox.askyesno(
            "Delete Music",
            f"Remove '{song['title']}' from the library?"
        )

        if confirmed:

            if player.current_path == song["path"]:
                player.stop()

            songs.pop(index)

            save_library()
            refresh_library()

    # Toggle favorite on the selected song
    def toggle_favorite():

        index = get_selected_index()

        if index is None:
            return

        songs[index]["favorite"] = not songs[index].get("favorite", False)

        save_library()
        refresh_library()
        if song_table.exists(str(index)):
            song_table.selection_set(str(index))

    # Add Music button
    tk.Button(
        top_frame,
        text="Add Music",
        command=add_music,
        bg="#0b2f05",
        fg="white",
        relief="flat",
        padx=14,
        pady=8
    ).pack(side="right", padx=5)

    # Delete Music button
    tk.Button(
        top_frame,
        text="Delete Music",
        command=delete_music,
        bg="#ffffff",
        fg="#0b2f05",
        relief="flat",
        padx=14,
        pady=8
    ).pack(side="right", padx=5)

    # Playback controls
    player_frame = tk.Frame(library_frame, bg="#f1ffec")
    player_frame.pack(pady=15)

    tk.Button(
        player_frame,
        text="Play",
        command=play_music,
        bg="#0b2f05",
        fg="white",
        relief="flat",
        padx=14,
        pady=8
    ).pack(side="left", padx=5)

    tk.Button(
        player_frame,
        text="Pause / Resume",
        command=pause_music,
        bg="#ffffff",
        fg="#0b2f05",
        relief="flat",
        padx=14,
        pady=8
    ).pack(side="left", padx=5)

    tk.Button(
        player_frame,
        text="Stop",
        command=stop_music,
        bg="#ffffff",
        fg="#0b2f05",
        relief="flat",
        padx=14,
        pady=8
    ).pack(side="left", padx=5)

    tk.Button(
        player_frame,
        text="Skip",
        command=skip_music,
        bg="#ffffff",
        fg="#0b2f05",
        relief="flat",
        padx=14,
        pady=8
    ).pack(side="left", padx=5)

    tk.Button(
        player_frame,
        text="Favorite",
        command=toggle_favorite,
        bg="#ffffff",
        fg="#0b2f05",
        relief="flat",
        padx=14,
        pady=8
    ).pack(side="left", padx=5)

    # Play music when double-clicking a song
    song_table.bind("<Double-1>", play_music)

    # Refresh when search or sort changes
    search_text.trace_add("write", refresh_library)
    sort_choice.trace_add("write", refresh_library)

    # Display saved music
    refresh_library()
