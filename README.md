# Echo Music App

Echo is a desktop music player, allowing you to listen to music offline. It provides a home page with favorite and suggestion pages, playlist management, and a music library with search, sorting, favorites, and playback controls.

## Features

- Create, rename, edit, and delete playlists
- Search and sort songs within a playlist
- Import music files into the music library
- Read song metadata such as title, artist, album, lyrics, and duration
- Search and sort the music library
- Mark library songs as favorites
- Play, pause, resume, stop, and navigate between playlist songs
- Save playlists and library data between launches

## Requirements

Install Python 3.13 before running the application. The project also uses these Python packages (need to install in terminal):

- `mutagen` for reading music metadata
- `pygame-ce` for music playback

Tkinter is included with many Python installations. But for some Linux systems, it needs to be installed separately through the system package manager.

## Installation

Open a terminal in the project folder and install the dependencies using the same Python version that will run the app:

```bash
python3.13 -m pip install mutagen pygame-ce
```

Using `python3.13 -m pip` is recommended because it installs the packages specifically for Python 3.13. If `pip` is not available, try:

```bash
python3.13 -m ensurepip --upgrade
python3.13 -m pip install mutagen pygame-ce
```

## Running the App

From the project folder, run:

```bash
python3.13 main.py
```

The `python` command may point to a different Python installation or version on your computer, which is why `python main.py` may not work. Using `python3.13 main.py` makes sure the application runs with the intended interpreter.

## Project Structure

```text
project-folder/
├── main.py       # Starts the application and builds the home page/sidebar
├── playlist.py   # Playlist creation, song details, playlist search, and controls
├── library.py    # Music importing, metadata, library search, sorting, and favorites
├── player.py     # Playback functions using pygame-ce
└── README.md     # Project documentation
```

## Data Files

The application creates these files automatically in the project folder when data is saved:

- `library.json` stores imported music library entries and favorite status.
- `playlists.json` stores playlist names and the songs added to each playlist.

These files should remain in the project folder so the app can load saved data the next time it starts. They can be deleted to reset the saved library or playlists.

## Supported Audio Formats

The music library and playback system support:

- MP3, WAV, and OGG

The playlist form may display an option for MP4 files from the original project code, but `player.py` only plays MP3, WAV, and OGG files.

## Troubleshooting

### `ModuleNotFoundError: No module named 'mutagen'`

Install the dependencies with:

```bash
python3.13 -m pip install mutagen pygame-ce
```

### The dependencies are installed, but Python still cannot find them

Make sure the installation and run commands use the same Python version:

```bash
python3.13 -m pip install mutagen pygame-ce
python3.13 main.py
```

### Tkinter is missing

Install the Tkinter system package for your operating system. For example, many Debian or Ubuntu systems use:

```bash
sudo apt install python3-tk
```

### A song will not play

Confirm that the file still exists at its saved location and that it uses MP3, WAV, or OGG format. Also make sure the audio file is not currently unavailable or moved.

## GitHub Repository
https://github.com/yadhiramorales/Team834008

## Future Work
- Add custom album artwork and playlist cover images.
- Connect app to a music API such as iTunes or Spotify.
- Make playlists dynamic, such as someone being able to listen to their playlist via the computer and also through their mobile device.
- Make algorithm or use API data to update 'Suggestions' on Home page depending on music in the Music Library.
- Add more playlist options such as shuffle, and filtering playlists by Favorited songs.
- Add mp4 compatability, and possibly other audio types as well.


#### CST 205, 16 Dec 2026
#### Yadhira Morales, Jake Walton, Sungmin Park, Eraclio Vargas
