from __future__ import annotations

import argparse
import json
import shutil
import zipfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def find_inputs(root: Path) -> tuple[list[Path], list[Path]]:
    json_files = [path for path in sorted(root.glob("*.json")) + sorted(RAW_DIR.glob("*.json")) if "0302010000_105" in path.name or path.name == "ofs_cross_border_workers.json"]
    map_files = (
        sorted(root.glob("*swissboundaries*.zip"))
        + sorted(root.glob("*swissBOUNDARIES*.zip"))
        + sorted(root.glob("*.gdb.zip"))
        + sorted(root.glob("*.gdb"))
        + sorted(RAW_DIR.glob("*swissboundaries*.zip"))
        + sorted(RAW_DIR.glob("*swissBOUNDARIES*.zip"))
        + sorted(RAW_DIR.glob("*.gdb.zip"))
        + sorted(RAW_DIR.glob("*.gdb"))
    )
    return list(dict.fromkeys(json_files)), list(dict.fromkeys(map_files))


def find_px_inputs(root: Path) -> list[Path]:
    return list(dict.fromkeys(sorted(root.glob("*.px")) + sorted(RAW_DIR.glob("*.px"))))


def describe_json(path: Path) -> None:
    with path.open("r", encoding="utf-8-sig") as handle:
        payload = json.load(handle)
    dataset = payload.get("dataset", payload)
    dims = dataset.get("dimension", {})
    ids = dims.get("id", dataset.get("id", []))
    sizes = dims.get("size", dataset.get("size", []))
    print(f"JSON: {path}")
    print(f"  label: {dataset.get('label', 'unknown')}")
    print(f"  dimensions: {list(zip(ids, sizes))}")


def describe_map(path: Path) -> None:
    print(f"MAP: {path}")
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
        gdb_roots = sorted({name.split("/")[0] for name in names if ".gdb/" in name})
        shp_files = [name for name in names if name.lower().endswith(".shp")]
        print(f"  gdb roots: {gdb_roots[:5]}")
        print(f"  shapefiles: {shp_files[:10]}")
    else:
        print("  file geodatabase directory")


def organize_inputs(root: Path, copy: bool = False) -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    json_files, map_files = find_inputs(root)
    json_files = [path for path in json_files if path.name != "ofs_cross_border_workers.json"]
    map_files = [path for path in map_files if path.name != "swissboundaries3d_2026.zip"]
    if json_files:
        destination = RAW_DIR / "ofs_cross_border_workers.json"
        action = shutil.copy2 if copy else shutil.move
        action(json_files[0], destination)
        print(f"{'Copied' if copy else 'Moved'} {json_files[0]} -> {destination}")
    if map_files:
        source = map_files[0]
        destination = RAW_DIR / ("swissboundaries3d_2026.zip" if source.suffix.lower() == ".zip" else source.name)
        action = shutil.copytree if source.is_dir() and copy else shutil.move
        if source.is_dir() and copy:
            if destination.exists():
                shutil.rmtree(destination)
            action(source, destination)
        else:
            (shutil.copy2 if copy else shutil.move)(source, destination)
        print(f"{'Copied' if copy else 'Moved'} {source} -> {destination}")
    px_files = [path for path in find_px_inputs(root) if path.name == "px-x-0602010000_101.px" and path.parent != RAW_DIR]
    if px_files:
        destination = RAW_DIR / "px-x-0602010000_101.px"
        (shutil.copy2 if copy else shutil.move)(px_files[0], destination)
        print(f"{'Copied' if copy else 'Moved'} {px_files[0]} -> {destination}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect raw OFS and swisstopo inputs.")
    parser.add_argument("--root", type=Path, default=PROJECT_ROOT)
    parser.add_argument("--organize", action="store_true", help="Move discovered root inputs into data/raw with stable names.")
    parser.add_argument("--copy", action="store_true", help="Copy instead of moving when used with --organize.")
    args = parser.parse_args()
    if args.organize:
        organize_inputs(args.root, copy=args.copy)

    json_files, map_files = find_inputs(args.root)
    px_files = find_px_inputs(args.root)
    print(f"Project root: {args.root.resolve()}")
    print(f"Raw dir: {RAW_DIR}")
    if not json_files:
        print("No JSON files found.")
    for path in json_files:
        describe_json(path)
    if not map_files:
        print("No swissBOUNDARIES3D zip or GDB found.")
    for path in map_files:
        describe_map(path)
    if not px_files:
        print("No PX files found.")
    for path in px_files:
        print(f"PX: {path}")
        if path.name == "px-x-0602010000_103.px":
            print("  warning: STATENT 103 is intentionally not used for this video.")
        if path.name == "px-x-0602010000_101.px":
            print("  selected STATENT jobs source for V2.")


if __name__ == "__main__":
    main()
