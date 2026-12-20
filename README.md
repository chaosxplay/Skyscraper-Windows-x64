<div align="center">

<img src="docs/resources/skyscraper_banner.png" alt="Skyscraper" width="640">

# Skyscraper 3.21.1 — Windows x64

**Independent Windows x64 command-line build of [Skyscraper](https://github.com/Gemba/Skyscraper).**

[![Release](https://img.shields.io/github/v/release/chaosxplay/Skyscraper-Windows-x64?label=Download)](https://github.com/chaosxplay/Skyscraper-Windows-x64/releases/latest)
[![Build](https://img.shields.io/github/actions/workflow/status/chaosxplay/Skyscraper-Windows-x64/build-windows.yml?branch=master)](https://github.com/chaosxplay/Skyscraper-Windows-x64/actions)
[![License](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](LICENSE)

</div>

---

## Download

**[Download Skyscraper 3.21.1 for Windows x64](https://github.com/chaosxplay/Skyscraper-Windows-x64/releases/download/v3.21.1-windows-x64/Skyscraper-3.21.1-Windows-x64.zip)**

[View all releases](https://github.com/chaosxplay/Skyscraper-Windows-x64/releases)

Extract the ZIP archive and run `Skyscraper.exe` from the extracted directory. The package includes the required Qt runtime dependencies.

This is a **command-line (CLI) build**, not a graphical application. Run `Skyscraper.exe --help` in a terminal to see the available options.

## Need a graphical interface? Try Game Metadata Manager (GMM)

If you prefer a Windows desktop application instead of command-line operation, take a look at **[Game Metadata Manager (GMM)](https://github.com/chaosxplay/GameMetadataManager)**.

GMM is a free and open-source Windows x64 application for scanning and identifying ROMs, scraping game metadata and media from multiple providers, managing game lists, and editing ES-DE-compatible `gamelist.xml` files.

- **Graphical Windows interface** — manage your game collection without working through command-line options.
- **Multiple metadata providers** — including ScreenScraper, TheGamesDB, LaunchBox, ArcadeDB, GitHub Raw, SteamGridDB, Steam, GOG, and GameTDB.
- **Media and game-list management** — organize provider-specific metadata, artwork, and ES-DE game lists.
- **Portable package** — the official release is self-contained; no separate .NET Runtime installation is required.

**[Visit the GMM project](https://github.com/chaosxplay/GameMetadataManager)** · **[Download the latest GMM release](https://github.com/chaosxplay/GameMetadataManager/releases/latest)**

Choose the project that fits your workflow:

| Project | Best for |
|---|---|
| **Skyscraper-Windows-x64** | Users who want Skyscraper's command-line workflow on Windows x64. |
| **Game Metadata Manager (GMM)** | Users who want a graphical interface for ROM scanning, metadata scraping, media management, and ES-DE game-list editing. |

GMM is a separate project. It is not a GUI bundled with this Skyscraper build.

## Build information

| Component | Version / Details |
|---|---|
| Skyscraper | 3.21.1 |
| Platform | Windows x64 |
| Qt | 6.8.2 |
| Compiler | LLVM-MinGW 17.0.6 |
| Build environment | GitHub Actions, Windows Server 2022 |
| Build type | Release, command-line |
| Runtime | Required Qt runtime libraries included |

The build is based on the upstream **Skyscraper 3.21.1** source release and is produced by this repository's GitHub Actions workflow.

## Included changes

- Windows x64 build and deployment workflow.
- Required Qt runtime dependencies bundled with the release.
- ScreenScraper titlescreen extension patch.

This repository intentionally does not include the upstream GUI-specific build workflow or the previously explored SOCKS5 proxy patch.

## Building from source

The Windows x64 release is built automatically by GitHub Actions when changes are pushed to the `master` branch.

The workflow downloads the upstream [Skyscraper 3.21.1 source archive](https://github.com/Gemba/Skyscraper/archive/refs/tags/3.21.1.zip), applies the repository's maintained patch, and builds the Windows x64 command-line executable using Qt 6.8.2 and LLVM-MinGW 17.0.6.

To inspect the build process or reproduce it, see the workflow files in [`.github/workflows/`](.github/workflows/).

## Upstream project and attribution

- **Upstream project:** [Gemba/Skyscraper](https://github.com/Gemba/Skyscraper)
- **Upstream release:** [Skyscraper 3.21.1](https://github.com/Gemba/Skyscraper/releases/tag/3.21.1)
- **Upstream documentation:** [Skyscraper User Manual](https://gemba.github.io/skyscraper/)

Skyscraper is an open-source project originally created by Lars Muldjord and currently maintained by its upstream contributors. This repository provides an independent Windows x64 build; it is **not an official upstream Windows release** and is not affiliated with or endorsed by the upstream maintainers.

The upstream project is distributed under the **GNU General Public License v3.0 (GPL-3.0)**. See the [LICENSE](LICENSE) file and the upstream repository for license terms and attribution.

## Disclaimer

This build is provided as-is. Please consult the upstream documentation for Skyscraper's configuration, scraping modules, command-line options, and supported frontends. Availability and behavior of third-party scraping services are subject to their respective terms and API limits.
