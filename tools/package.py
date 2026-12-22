"""Build the user ZIP from an explicit list of files at the repository root."""
import json
import sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "MATLAB.bbdlm", "MATLAB-Light.bbColorScheme", "MATLAB-Dark.bbColorScheme",
    "matlabSyntaxGallery.m", "README.txt", "README.md", "CHANGELOG.md",
)


def build(destination):
    module = json.loads((ROOT / "MATLAB.bbdlm").read_text(encoding="utf-8"))
    version = module["BBLMVersionString"]
    names = list(FILES)
    if (ROOT / "LICENSE").is_file():
        names.append("LICENSE")
    destination.mkdir(parents=True, exist_ok=True)
    path = destination / f"MATLAB-BBEdit-{version}.zip"
    # Fixed metadata and stored entries give identical bytes across platforms.
    with ZipFile(path, "w") as archive:
        for name in names:
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, (ROOT / name).read_bytes())
    with ZipFile(path) as archive:
        if archive.testzip() or archive.namelist() != names:
            raise ValueError("Invalid release archive")
        for name in names:
            if archive.read(name) != (ROOT / name).read_bytes():
                raise ValueError(f"Contents differ for {name}")
    return path


if __name__ == "__main__":
    print(build(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist"))
