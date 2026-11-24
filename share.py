"""Package the editable bakery and offline viewer into a single transferable ZIP."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent


def package(master=None):
    master = Path(master) if master else ROOT / "Feline.blend"
    files = [(master, "Feline.blend")]
    for name in ("Feline.glb", "README.md", "index.html", "preview.py", "share.py", "Open Feline.command"):
        files.append((ROOT / name, name))
    for folder in ("source", "viewer", "previews"):
        for path in sorted((ROOT / folder).rglob("*")):
            relative = path.relative_to(ROOT)
            if path.is_file() and not any(part.startswith(".") or part == "__pycache__" for part in relative.parts):
                files.append((path, relative.as_posix()))

    required = ("source/export.py", "viewer/feline.js", "viewer/vendor/three.js",
                "viewer/vendor/draco/draco_decoder.wasm", "viewer/vendor/draco/draco_wasm_wrapper.js",
                "previews/Courtyard.mp4")
    for name in required:
        if not (ROOT / name).is_file():
            raise FileNotFoundError(f"Missing handoff file: {name}")

    destination = ROOT.parent / "Feline.zip"
    with TemporaryDirectory(dir=destination.parent) as directory:
        temporary = Path(directory) / destination.name
        with ZipFile(temporary, "w", compression=ZIP_DEFLATED, compresslevel=7) as archive:
            for path, name in files:
                archive.write(path, "Feline/" + name)
        with ZipFile(temporary) as archive:
            bad_file = archive.testzip()
            if bad_file:
                raise OSError(f"Archive verification failed for {bad_file}")
        temporary.replace(destination)
    return destination


if __name__ == "__main__":
    print(f"Ready to send: {package()}")
