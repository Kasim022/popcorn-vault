<p align="center">
  <img src="assets/icon.png" width="128" alt="Popcorn Vault icon">
</p>

<h1 align="center">Popcorn Vault</h1>

<p align="center">
  A private, ad-free watchlist for movies and TV shows.<br>
  No accounts. No tracking. No bloat. Your lists stay on your PC.
</p>

---

## Screenshots

<!-- Add your screenshots to a "screenshots" folder and update the file names below -->
![Home](Screenshots/Home.png)
![Watchlist](Screenshots/Watchlist.png)
![Settings](Screenshots/Settings.png)


## Features

- **Browse** trending titles, popular movies and popular TV shows
- **Search** any movie or show
- **Details panel** with summary, genres, runtime or seasons, cast and reviews
- **Watchlist, Watched and Favourites**, saved instantly
- **Export a backup** of your library at any time
- **Dark, clean interface** built for Windows

## Download

1. Go to the [Releases](../../releases) page and download `PopcornVault-v1.0.0-windows.zip`
2. Extract the zip anywhere (e.g. your Documents folder)
3. Open **Popcorn Vault.exe**

> **"Windows protected your PC"?**
> Windows SmartScreen shows this for new apps that haven't been downloaded many times yet.
> Click **More info → Run anyway**. The full source code is in this repository if you'd like to check what the app does.

## Getting a free TMDB token

Popcorn Vault uses data from TMDB (The Movie Database). Each user uses their own free token, so your searches go straight from your PC to TMDB with no middleman server.

1. Create a free account at [themoviedb.org](https://www.themoviedb.org/) and verify your email
2. Go to **Settings → API** and request a **Developer** key (personal use)
3. Copy the long **API Read Access Token** (it starts with `eyJ...`)
4. In Popcorn Vault, open **Settings**, paste it and click **Save token**

## Privacy

Popcorn Vault is designed to keep your data yours:

- **No accounts, no analytics, no ads, no telemetry.**
- Your lists are stored in a single file on your PC: `%APPDATA%\PopcornVault\library.json`
- Your TMDB token is stored in **Windows Credential Manager**, not in a plain text file
- The only service the app talks to is **TMDB**, to search and load movie information and images. TMDB can see your IP address and what you search for, as with any website.
- Uninstalling is as simple as deleting the app folder and `%APPDATA%\PopcornVault`

## Building from source

Requires Python 3.12+.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

To build the Windows app (requires Visual Studio with the "Desktop development with C++" workload, and Git):

```bash
flet build windows
```

## Built with

- [Python](https://www.python.org/)
- [Flet](https://flet.dev/), Python UI framework built on Flutter
- [httpx](https://www.python-httpx.org/), HTTP client
- [keyring](https://pypi.org/project/keyring/), secure token storage

## Credits

- Movie and TV data and images provided by [TMDB](https://www.themoviedb.org/).
  *This product uses the TMDB API but is not endorsed or certified by TMDB.*
- Popcorn icon: [Boxicons](https://boxicons.com/) (MIT License)

## License

© 2026 Kasim. All rights reserved.

The source code is public for transparency. You may view it, but you may not copy, modify, or redistribute it without permission.
