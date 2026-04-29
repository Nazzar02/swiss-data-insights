from __future__ import annotations

import argparse
from pathlib import Path

import imageio.v2 as imageio


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description="Encode rendered PNG frames to MP4.")
    parser.add_argument("--frames", type=Path, default=PROJECT_ROOT / "exports" / "frames_tmp")
    parser.add_argument("--output", type=Path, default=PROJECT_ROOT / "exports" / "swiss_cross_border_flows.mp4")
    parser.add_argument("--fps", type=int, default=24)
    args = parser.parse_args()

    frames = sorted(args.frames.glob("frame_*.png"))
    if not frames:
        raise SystemExit(f"No frames found in {args.frames}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with imageio.get_writer(args.output, fps=args.fps, codec="libx264", quality=8, macro_block_size=1) as writer:
        for frame in frames:
            writer.append_data(imageio.imread(frame))
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
