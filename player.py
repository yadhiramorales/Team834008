"""Music playback for the Music Player app.

Uses pygame-ce's mixer. Install with:  pip3 install pygame-ce
Supports .mp3 / .wav / .ogg. (.mp4 is not supported by pygame.)
"""
import os
import pygame

SUPPORTED = (".mp3", ".wav", ".ogg")

_ready = False      # has the mixer been started?
paused = False      # is the current song paused?
current_path = None # path of the song loaded right now


def _start_mixer():
    """Start pygame's audio system the first time we need it."""
    global _ready
    if not _ready:
        pygame.mixer.init()
        _ready = True


def play(path):
    """Load a song file and start playing it from the beginning."""
    global paused, current_path

    if not os.path.exists(path):
        raise FileNotFoundError("File not found:\n" + path)
    if not path.lower().endswith(SUPPORTED):
        raise ValueError("Only MP3, WAV and OGG files can be played.")

    _start_mixer()
    pygame.mixer.music.load(path)
    pygame.mixer.music.play()
    paused = False
    current_path = path


def toggle_pause():
    """Pause if playing, resume if paused. Returns True if now paused."""
    global paused

    if not _ready or current_path is None:
        return False

    if paused:
        pygame.mixer.music.unpause()
        paused = False
    else:
        pygame.mixer.music.pause()
        paused = True
    return paused


def stop():
    """Stop playback completely."""
    global paused, current_path

    if _ready:
        pygame.mixer.music.stop()
    paused = False
    current_path = None


def is_playing():
    """True while a song is actively playing (not paused, not finished)."""
    return _ready and pygame.mixer.music.get_busy()
