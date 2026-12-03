"""Music playback for the Music Player app.

Uses pygame-ce's mixer. Install with:  pip3 install pygame-ce
Supports .mp3 / .wav / .ogg. (.mp4 is not supported by pygame.)
"""
import os
import pygame
import time
from mutagen import File

SUPPORTED = (".mp3", ".wav", ".ogg")

_ready = False      # has the mixer been started?
paused = False      # is the current song paused?
current_path = None # path of the song loaded right now
current_song = None 

duration = 0
volume = 0.75
started_at = 0
start_position = 0
paused_position = 0

queue = []
queue_index = -1


def _start_mixer():
    """Start pygame's audio system the first time we need it."""
    global _ready
    if not _ready:
        pygame.mixer.init()
        pygame.mixer.music.set_volume(volume)
        _ready = True

def get_song_info(path):
    audio = File(path, easy=True)

    title = os.path.splitext(os.path.basename(path))[0]
    artist = "Unknown Artist"
    length = 0

    if audio is not None:
        tags = audio.tags or {}

        title = tags.get("title", [title])[0]
        artist = tags.get("artist", [artist])[0]

        if audio.info is not None:
            length = audio.info.length

    return {
        "title": title,
        "artist": artist,
        "duration": length,
        "path": path
    }

def play(path, song=None, playlist=None, index=None):
    """Load a song file and start playing it from the beginning."""
    global paused, current_path, current_song
    global duration, started_at
    global start_position, paused_position
    global queue, queue_index

    if not os.path.exists(path):
        raise FileNotFoundError("File not found:\n" + path)
    if not path.lower().endswith(SUPPORTED):
        raise ValueError("Only MP3, WAV and OGG files can be played.")

    path = os.path.abspath(path)
    info = get_song_info(path)

    if song is not None:
        info.update(song)

    info["path"] = path


    _start_mixer()
    pygame.mixer.music.load(path)
    pygame.mixer.music.play()
    paused = False
    current_path = path

    current_song = info
    duration = float(info["duration"])

    started_at = time.monotonic()
    start_position = 0
    paused_position = 0

    if playlist is not None:
        queue = list(playlist)
        queue_index = index if index is not None else 0
    else:
        queue = [info]
        queue_index = 0


def toggle_pause():
    """Pause if playing, resume if paused. Returns True if now paused."""
    global paused, paused_position, started_at, start_position


    if not _ready or current_path is None:
        return False

    if paused:
        pygame.mixer.music.unpause()

        start_position = paused_position
        started_at = time.monotonic()

        paused = False
    elif pygame.mixer.music.get_busy():

        paused_position = get_position()

        pygame.mixer.music.pause()
        paused = True

    return paused


def stop():
    """Stop playback completely."""
    global paused, current_path
    global current_song, duration, started_at
    global start_position, paused_position

    if _ready:
        pygame.mixer.music.stop()

    paused = False
    current_path = None

    current_song = None
    duration = 0
    started_at = 0
    start_position = 0
    paused_position = 0

def is_playing():
    """True while a song is actively playing (not paused, not finished)."""
    return _ready and not paused and pygame.mixer.music.get_busy()

def get_position():

    if current_path is None:
        return 0

    if paused:
        return paused_position

    position = start_position + (
        time.monotonic() - started_at
    )

    if duration > 0:
        return min(position, duration)

    return position

def seek(seconds):
    global started_at, start_position
    global paused_position

    if not _ready or current_path is None:
        return

    seconds = max(0, min(float(seconds), duration))

    if not current_path.lower().endswith((".mp3", ".ogg")):
        raise ValueError("Seeking is only available for MP3 and OGG.")

    pygame.mixer.music.play(start=seconds)

    start_position = seconds
    paused_position = seconds
    started_at = time.monotonic()

    if paused:
        pygame.mixer.music.pause()

def set_volume(value):
    global volume

    volume = max(0.0, min(1.0, float(value)))

    if _ready:
        pygame.mixer.music.set_volume(volume)


# [NEW] Play a song from the queue
def play_queue(index):

    if not queue or index < 0 or index >= len(queue):
        return False

    song = queue[index]

    play(
        song["path"],
        song,
        queue,
        index
    )

    return True


def next_song():
    return play_queue(queue_index + 1)


def previous_song():
    return play_queue(queue_index - 1)