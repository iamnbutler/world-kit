# Working on world-kit with an AI coding assistant

Start with [docs/prompts/new-piece.md](docs/prompts/new-piece.md) to add or change a piece, and read
[CONVENTIONS.md](CONVENTIONS.md) before changing anything else; `make check` enforces most of it.

- Pieces are built from parts placed by hand in `families/<family>/build.py` (helpers in `shared/kitlib.py`).
  Never import, convert or download outside meshes or textures.
- Build with Blender 5.3.0 exactly: `make build FAMILY=<family>`. Commit the source and the rebuilt
  `export/<family>/` together; CI rebuilds everything and fails if they differ.
- Leave `blend/` alone; it is only refreshed at a release (`BLEND=1`).
- Look at what you made before calling it done: `make preview PIECE=<name>` (8 yaws, day and dusk), or
  `make look PIECES="<name>"` for a sheet.
- Keep comments to why, not history.
