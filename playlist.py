import tkinter as tk
from tkinter import messagebox, simpledialog, filedialog
import json
import os
import player
import library

playlists = {}


# Save playlists
def save_playlists():
    with open("playlists.json", "w") as file:
        json.dump(playlists, file)


# Load playlists
def load_playlists():
    global playlists

    try:
        with open("playlists.json", "r") as file:
            playlists = json.load(file)
    except FileNotFoundError:
        playlists = {}

    # Convert older songs (stored as plain file paths) into song records
    for name, songs in playlists.items():
        for i, song in enumerate(songs):
            if isinstance(song, str):
                songs[i] = {
                    "path": song,
                    "title": os.path.splitext(os.path.basename(song))[0],
                    "artist": "",
                    "description": ""
                }


def open_playlist(root, main_frame, show_home):
    load_playlists()
    for widget in main_frame.winfo_children():
        widget.destroy()

    playlist_frame = tk.Frame(main_frame, bg="#f1ffec")
    playlist_frame.grid(row=0, column=0, sticky="nsew")

    main_frame.grid_rowconfigure(0, weight=1)
    main_frame.grid_columnconfigure(0, weight=1)

    # Back to main page
    def go_back():
        show_home()

    # Create playlist
    def create_playlist():
        name = simpledialog.askstring(
            "Create Playlist",
            "Enter playlist name:",
            parent=root
        )

        if name is None:
            return

        name = name.strip()

        if name == "":
            messagebox.showwarning(
                "Warning",
                "Please enter a playlist name."
            )

        elif name in playlists:
            messagebox.showwarning(
                "Warning",
                "Playlist already exists."
            )

        else:
            playlists[name] = []
            save_playlists()
            show_playlists()

    # Show all playlists
    def show_playlists():
        for widget in playlist_frame.winfo_children():
            widget.destroy()

        # Top bar
        top_bar = tk.Frame(playlist_frame, bg="#f1ffec")
        top_bar.pack(fill="x", padx=10, pady=10)

        back_button = tk.Button(
            top_bar,
            text="Back",
            command=go_back
        )
        back_button.pack(side="left")

        create_button = tk.Button(
            top_bar,
            text="Create Playlist",
            command=create_playlist
        )
        create_button.pack(side="right")

        # Page title
        title = tk.Label(
            playlist_frame,
            text="My Playlists",
            font=("Arial", 18, "bold"),
            bg="#f1ffec",
            fg="#0b2f05"
        )
        title.pack(pady=20)

        # Display playlists
        # TODO: Replace buttons with a more natural list layout
        #       and add support for custom playlist cover images later.
        if playlists:
            for name in playlists:
                button = tk.Button(
                    playlist_frame,
                    text=name,
                    command=lambda n=name: show_detail(n)
                )
                button.pack(pady=5)
        else:
            label = tk.Label(
                playlist_frame,
                text="No playlists"
            )
            label.pack(pady=10)

    # Rename playlist
    def rename_playlist(name):
        new_name = simpledialog.askstring(
            "Rename Playlist",
            "Enter new playlist name:",
            initialvalue=name,
            parent=root
        )

        if new_name is None:
            return

        new_name = new_name.strip()

        if new_name == "":
            messagebox.showwarning(
                "Warning",
                "Please enter a playlist name."
            )

        elif new_name in playlists and new_name != name:
            messagebox.showwarning(
                "Warning",
                "Playlist already exists."
            )

        elif new_name != name:
            updated = {}

            for key, songs in playlists.items():
                if key == name:
                    updated[new_name] = songs
                else:
                    updated[key] = songs

            playlists.clear()
            playlists.update(updated)

            save_playlists()
            show_detail(new_name)

    # Delete playlist
    def delete_playlist(name):
        confirm = messagebox.askyesno(
            "Delete Playlist",
            "Are you sure you want to delete this playlist?",
            parent=root
        )

        if confirm:
            del playlists[name]
            save_playlists()
            show_playlists()

    # Delete song
    def delete_song(name, index):
        confirm = messagebox.askyesno(
            "Delete Song",
            "Are you sure you want to delete this song?",
            parent=root
        )

        if confirm:
            del playlists[name][index]
            save_playlists()
            show_detail(name)

    # Add or edit song form
    def show_song_form(name, index=None):
        for widget in playlist_frame.winfo_children():
            widget.destroy()

        editing = index is not None
        existing = playlists[name][index] if editing else {
            "path": "",
            "title": "",
            "artist": "",
            "description": ""
        }

        selected_file = tk.StringVar(value=existing["path"])

        def choose_file():
            path = filedialog.askopenfilename(
                parent=root,
                title="Choose an MP4 or MP3 file",
                filetypes=[("Audio/Video", "*.mp3 *.mp4"), ("All files", "*.*")]
            )
            if path:
                selected_file.set(path)
                file_label.config(text=os.path.basename(path))

        def pick_from_library():
            library.load_library()

            if not library.songs:
                messagebox.showinfo(
                    "Library Empty",
                    "Add some songs to the Music Library first.",
                    parent=root
                )
                return

            picker = tk.Toplevel(root)
            picker.title("Choose from Library")
            picker.geometry("600x400")
            picker.transient(root)
            picker.grab_set()

            items = list(library.songs)
            listbox = tk.Listbox(picker, font=("Arial", 11))
            listbox.pack(fill="both", expand=True, padx=10, pady=10)

            for song in items:
                listbox.insert("end", f"{song['title']} — {song['artist']}")

            def choose(event=None):
                selection = listbox.curselection()
                if not selection:
                    return

                song = items[selection[0]]
                selected_file.set(song["path"])
                file_label.config(text=os.path.basename(song["path"]))

                title_entry.delete(0, "end")
                title_entry.insert(0, song["title"])

                artist_entry.delete(0, "end")
                artist_entry.insert(0, "" if song["artist"] == "Unknown Artist" else song["artist"])

                picker.destroy()

            listbox.bind("<Double-1>", choose)
            tk.Button(picker, text="Choose", command=choose).pack(pady=(0, 10))

        def save_song():
            path = selected_file.get()
            title_text = title_entry.get().strip()
            artist_text = artist_entry.get().strip()
            description_text = description_entry.get("1.0", "end").strip()

            if not path:
                messagebox.showwarning("Warning", "Please choose an mp4 or mp3 file.", parent=root)
                return
            if title_text == "":
                messagebox.showwarning("Warning", "Please enter a song title.", parent=root)
                return

            try:
                path = library.add_file_to_library(path)["path"]
            except Exception as error:
                messagebox.showerror("Can't add song", str(error), parent=root)
                return

            song = {
                "path": path,
                "title": title_text,
                "artist": artist_text,
                "description": description_text
            }

            if editing:
                playlists[name][index] = song
                save_playlists()
                show_song_detail(name, index)
            else:
                playlists[name].append(song)
                save_playlists()
                show_detail(name)

        # Top bar
        top_bar = tk.Frame(playlist_frame, bg="#f1ffec")
        top_bar.pack(fill="x", padx=10, pady=10)

        cancel_button = tk.Button(
            top_bar,
            text="Cancel",
            command=(lambda: show_song_detail(name, index)) if editing else (lambda: show_detail(name))
        )
        cancel_button.pack(side="left")

        save_button = tk.Button(
            top_bar,
            text="Save" if editing else "Add",
            command=save_song
        )
        save_button.pack(side="right")

        # Title
        tk.Label(
            playlist_frame,
            text="Edit Song" if editing else "Add Song",
            font=("Arial", 18, "bold"),
            bg="#f1ffec",
            fg="#0b2f05"
        ).pack(pady=15)

        # Form
        form = tk.Frame(playlist_frame, bg="#ffffff")
        form.pack(padx=20, pady=10, fill="x")

        tk.Label(form, text="add mp4/mp3").grid(row=0, column=0, sticky="w", pady=5)
        tk.Label(form, text="add mp4/mp3").grid(row=0, column=0, sticky="w", pady=5)
        file_frame = tk.Frame(form)
        file_frame.grid(row=0, column=1, sticky="w", pady=5)
        tk.Button(file_frame, text="Browse...", command=choose_file).pack(side="left")
        tk.Button(file_frame, text="From Library...", command=pick_from_library).pack(side="left", padx=5)
        file_label = tk.Label(
            file_frame,
            text=os.path.basename(existing["path"]) if existing["path"] else "No file chosen")
        file_label.pack(side="left", padx=10)

        tk.Label(form, text="song title").grid(row=1, column=0, sticky="w", pady=5)
        title_entry = tk.Entry(form, width=50)
        title_entry.insert(0, existing["title"])
        title_entry.grid(row=1, column=1, sticky="w", pady=5)

        tk.Label(form, text="artist").grid(row=2, column=0, sticky="w", pady=5)
        artist_entry = tk.Entry(form, width=50)
        artist_entry.insert(0, existing["artist"])
        artist_entry.grid(row=2, column=1, sticky="w", pady=5)

        tk.Label(form, text="description").grid(row=3, column=0, sticky="nw", pady=5)
        description_entry = tk.Text(form, width=50, height=5)
        description_entry.insert("1.0", existing["description"])
        description_entry.grid(row=3, column=1, sticky="w", pady=5)

    # Show selected song details
    def show_song_detail(name, index, autoplay=False):
        for widget in playlist_frame.winfo_children():
            widget.destroy()

        song = playlists[name][index]

        # Top bar
        top_bar = tk.Frame(playlist_frame, bg="#f1ffec")
        top_bar.pack(fill="x", padx=10, pady=10)

        back_button = tk.Button(
            top_bar,
            text="Back",
            command=lambda: show_detail(name)
        )
        back_button.pack(side="left")

        delete_button = tk.Button(
            top_bar,
            text="Delete",
            command=lambda: delete_song(name, index)
        )
        delete_button.pack(side="right")

        edit_button = tk.Button(
            top_bar,
            text="Edit",
            command=lambda: show_song_form(name, index)
        )
        edit_button.pack(side="right", padx=5)

        # Song title
        title = tk.Label(
            playlist_frame,
            text=song["title"],
            font=("Arial", 18, "bold"),
            bg="#f1ffec",
            fg="#0b2f05"
        )
        title.pack(pady=15)

        info = tk.Frame(playlist_frame, bg="#ffffff")
        info.pack(padx=20, pady=10, fill="x")

        tk.Label(info, text="Artist: " + (song["artist"] or "-")).pack(anchor="w", pady=5)
        tk.Label(info, text="File: " + os.path.basename(song["path"])).pack(anchor="w", pady=5)
        tk.Label(info, text="Description:").pack(anchor="w", pady=5)
        tk.Label(
            info,
            text=song["description"] or "-",
            wraplength=800,
            justify="left"
        ).pack(anchor="w", padx=10)

                # Playback controls
        controls = tk.Frame(playlist_frame, bg="#f1ffec")
        controls.pack(pady=20)

        status = tk.Label(playlist_frame, text="", bg="#f1ffec", fg="#61705f")
        status.pack()

        def play_song():
            try:
                player.play(song["path"])
                status.config(text="Playing: " + song["title"])
            except Exception as error:
                messagebox.showerror("Can't play song", str(error), parent=root)

        def pause_song():
            if player.toggle_pause():
                status.config(text="Paused")
            elif player.current_path:
                status.config(text="Playing: " + song["title"])

        def stop_song():
            player.stop()
            status.config(text="Stopped")

                # Skip to the previous / next song in this playlist and start playing it
        def skip_song(step):
            show_song_detail(name, index + step, autoplay=True)

        prev_button = tk.Button(controls, text="Previous", command=lambda: skip_song(-1))
        prev_button.pack(side="left", padx=5)

        tk.Button(controls, text="Play", command=play_song).pack(side="left", padx=5)
        tk.Button(controls, text="Pause / Resume", command=pause_song).pack(side="left", padx=5)
        tk.Button(controls, text="Stop", command=stop_song).pack(side="left", padx=5)

        next_button = tk.Button(controls, text="Next", command=lambda: skip_song(1))
        next_button.pack(side="left", padx=5)

        # No previous song on the first one, no next song on the last one
        if index == 0:
            prev_button.config(state="disabled")
        if index == len(playlists[name]) - 1:
            next_button.config(state="disabled")

        # When we got here by skipping, start the song right away
        if autoplay:
            play_song()

    # Show selected playlist details
    def show_detail(name):
        for widget in playlist_frame.winfo_children():
            widget.destroy()

        # Top bar
        top_bar = tk.Frame(playlist_frame, bg="#f1ffec")
        top_bar.pack(fill="x", padx=10, pady=10)

        back_button = tk.Button(
            top_bar,
            text="Back",
            command=show_playlists
        )
        back_button.pack(side="left")

        delete_button = tk.Button(
            top_bar,
            text="Delete",
            command=lambda: delete_playlist(name)
        )
        delete_button.pack(side="right")

        rename_button = tk.Button(
            top_bar,
            text="Rename",
            command=lambda: rename_playlist(name)
        )
        rename_button.pack(side="right", padx=5)

        add_song_button = tk.Button(
            top_bar,
            text="Add Song",
            command=lambda: show_song_form(name)
        )
        add_song_button.pack(side="right", padx=5)

        # Playlist title
        title = tk.Label(
            playlist_frame,
            text=name,
            font=("Arial", 18, "bold"),
            bg="#f1ffec",
            fg="#0b2f05"
        )
        title.pack(pady=15)

          # Search + sort controls
        controls = tk.Frame(playlist_frame, bg="#f1ffec")
        controls.pack(fill="x", padx=20, pady=5)

        tk.Label(controls, text="Search:").pack(side="left")
        search_text = tk.StringVar()
        tk.Entry(controls, textvariable=search_text, width=30).pack(side="left", padx=5)

        tk.Label(controls, text="Sort by:").pack(side="left", padx=(20, 0))
        sort_choice = tk.StringVar(value="Date added")
        tk.OptionMenu(controls, sort_choice, "Date added", "Title", "Artist").pack(side="left", padx=5)

        # Songs go in their own frame so we can redraw just the list
        song_list = tk.Frame(playlist_frame, bg="#f1ffec")
        song_list.pack(fill="both", expand=True)

        def refresh_songs(*args):
            for widget in song_list.winfo_children():
                widget.destroy()

            # Keep each song's original index so the detail page still opens the right one
            songs = list(enumerate(playlists[name]))

            # Search: keep songs whose title or artist contains the text
            text = search_text.get().strip().lower()
            if text:
                songs = [
                    (i, song) for i, song in songs
                    if text in song["title"].lower() or text in song["artist"].lower()
                ]

            # Sort
            if sort_choice.get() == "Title":
                songs.sort(key=lambda pair: pair[1]["title"].lower())
            elif sort_choice.get() == "Artist":
                songs.sort(key=lambda pair: pair[1]["artist"].lower())

            if not songs:
                message = "No matches" if playlists[name] else "No songs yet"
                tk.Label(song_list, text=message).pack(pady=20)
                return

            for i, song in songs:
                song_frame = tk.Frame(song_list, bg="#ffffff")
                song_frame.pack(fill="x", padx=20, pady=5)

                # Album cover placeholder (Can be updated to display an image later. Not sure yet)
                cover = tk.Label(
                    song_frame,
                    text="♪",
                    width=5,
                    height=2,
                    relief="flat",
                    bg="#e9fff8",
                    fg="#89e8da",
                    font=("Arial", 18, "bold")
                )
                cover.pack(side="left", padx=10)

                label = song["title"]
                if song["artist"]:
                    label += " — " + song["artist"]

                song_button = tk.Button(
                    song_frame,
                    text=label,
                    command=lambda i=i: show_song_detail(name, i),
                    bg="#ffffff",
                    fg="#0b2f05",
                    activebackground="#e3f7de",
                    relief="flat",
                    bd=0,
                    font=("Arial", 11, "bold"),
                    padx=10,
                    pady=8
                )
                song_button.pack(side="left")

        # Redraw the list whenever the search text or sort choice changes
        search_text.trace_add("write", refresh_songs)
        sort_choice.trace_add("write", refresh_songs)
        refresh_songs()



    # Display playlist page
    show_playlists()
