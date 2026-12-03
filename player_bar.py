import tkinter as tk
from tkinter import ttk, messagebox
import player


# Convert seconds to minutes and seconds
def format_time(seconds):
    seconds = int(seconds)

    return f"{seconds // 60}:{seconds % 60:02d}"


# Create the global player bar
def create_player_bar(root):

    # Player bar container
    player_frame = tk.Frame(
        root,
        relief="groove",
        borderwidth=1
    )

    player_frame.pack(
        side="bottom",
        fill="x"
    )

    # Prevent the progress slider from moving while dragging
    dragging = False

    # Current song information
    song_frame = tk.Frame(player_frame)
    song_frame.pack(side="left", padx=20, pady=10)

    song_title = tk.Label(
        song_frame,
        text="No song playing",
        font=("Arial", 14, "bold"),
        width=22,
        anchor="w"
    )
    song_title.pack(anchor="w")

    artist_label = tk.Label(
        song_frame,
        text="",
        font=("Arial", 11)
    )
    artist_label.pack(anchor="w")

    # Playback controls
    center_frame = tk.Frame(player_frame)
    center_frame.pack(
        side="left",
        fill="x",
        expand=True,
        padx=10,
        pady=5
    )

    controls = tk.Frame(center_frame)
    controls.pack(pady=5)

    # Play or pause current song
    def toggle_play():

        try:
            if player.current_path is not None:

                if player.paused or player.is_playing():
                    player.toggle_pause()
                else:
                    player.play_queue(player.queue_index)

            elif player.queue:
                player.play_queue(
                    max(0, player.queue_index)
                )

        except Exception as error:
            messagebox.showerror(
                "Playback Error",
                str(error)
            )

    # Play the previous song
    def previous_song():
        try:
            player.previous_song()

        except Exception as error:
            messagebox.showerror(
                "Playback Error",
                str(error)
            )

    # Play the next song
    def next_song():
        try:
            player.next_song()

        except Exception as error:
            messagebox.showerror(
                "Playback Error",
                str(error)
            )

    # Previous button
    previous_button = tk.Button(
        controls,
        text="Previous",
        command=previous_song
    )
    previous_button.pack(side="left", padx=5)

    # Play and pause button
    play_button = tk.Button(
        controls,
        text="Play",
        width=8,
        command=toggle_play
    )
    play_button.pack(side="left", padx=5)

    # Next button
    next_button = tk.Button(
        controls,
        text="Next",
        command=next_song
    )
    next_button.pack(side="left", padx=5)

    # Stop button
    tk.Button(
        controls,
        text="Stop",
        command=player.stop
    ).pack(side="left", padx=5)

    # Progress bar
    progress_frame = tk.Frame(center_frame)
    progress_frame.pack(fill="x")

    current_time = tk.Label(
        progress_frame,
        text="0:00"
    )
    current_time.pack(side="left", padx=5)

    progress = ttk.Scale(
        progress_frame,
        from_=0,
        to=1,
        orient="horizontal"
    )
    progress.pack(
        side="left",
        fill="x",
        expand=True
    )

    total_time = tk.Label(
        progress_frame,
        text="0:00"
    )
    total_time.pack(side="left", padx=5)

    # Start dragging the progress slider
    def start_seek(event):
        nonlocal dragging

        dragging = True

    # Seek when the slider is released
    def finish_seek(event):
        nonlocal dragging

        try:
            if player.current_path is not None:
                player.seek(progress.get())

        except Exception as error:
            messagebox.showerror(
                "Seek Error",
                str(error)
            )

        finally:
            dragging = False

    progress.bind("<ButtonPress-1>", start_seek)
    progress.bind("<ButtonRelease-1>", finish_seek)

    # Volume controls
    volume_frame = tk.Frame(player_frame)
    volume_frame.pack(side="right", padx=20)

    volume_label = tk.Label(
        volume_frame,
        text="Volume: 75%"
    )
    volume_label.pack()

    def change_volume(value):

        value = float(value)

        player.set_volume(value / 100)

        volume_label.config(
            text=f"Volume: {int(value)}%"
        )

    volume_slider = ttk.Scale(
        volume_frame,
        from_=0,
        to=100,
        orient="horizontal",
        command=change_volume
    )

    volume_slider.set(player.volume * 100)
    volume_slider.pack(pady=5)

    # Update the player bar
    def update_player_bar():

        # Automatically play the next song
        if (
            player.current_path is not None
            and not player.paused
            and not player.is_playing()
        ):
            try:
                if not player.next_song():
                    player.stop()

            except Exception as error:
                player.stop()
                messagebox.showerror(
                    "Playback Error",
                    str(error)
                )

        # Update song information
        if player.current_song is not None:

            song_title.config(
                text=player.current_song["title"]
            )

            artist_label.config(
                text=player.current_song["artist"]
            )

        else:
            song_title.config(text="No song playing")
            artist_label.config(text="")

        # Update play or pause button
        if player.is_playing():
            play_button.config(text="Pause")
        else:
            play_button.config(text="Play")

        # Update playback time
        position = player.get_position()
        length = player.duration

        current_time.config(
            text=format_time(position)
        )

        total_time.config(
            text=format_time(length)
        )

        # Update slider
        if not dragging:
            progress.configure(
                to=max(1, length)
            )
            progress.set(position)

        # Enable or disable seeking
        if (
            player.current_path
            and player.current_path.lower().endswith(
                (".mp3", ".ogg")
            )
            and length > 0
        ):
            progress.state(["!disabled"])
        else:
            progress.state(["disabled"])

        # Update again after 250 milliseconds
        player_frame.after(250, update_player_bar)

    update_player_bar()

    return player_frame