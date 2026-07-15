from __future__ import annotations

import json
from pathlib import Path
import shutil
import statistics
import subprocess
import time

from fontTools.ttLib import TTFont


ROOT = Path(__file__).resolve().parents[1]
FONTS = (
    ROOT / "dist/SojournalGrayscale-Regular.ttf",
    ROOT / "dist/SojournalColor-Regular.ttf",
)


def benchmark_load(path: Path, repeats: int = 10) -> list[float]:
    timings = []
    for _ in range(repeats):
        start = time.perf_counter()
        font = TTFont(path, lazy=False)
        font.ensureDecompiled()
        font.close()
        timings.append((time.perf_counter() - start) * 1000)
    return timings


def benchmark_shape(path: Path, repeats: int = 5) -> list[float] | None:
    hb_shape = shutil.which("hb-shape")
    if hb_shape is None:
        return None
    text = "The quick brown fox jumps over the lazy dog 0123456789 " * 2000
    timings = []
    for _ in range(repeats):
        start = time.perf_counter()
        subprocess.run(
            [hb_shape, str(path), "--text-file=-", "--no-glyph-names"],
            input=text,
            text=True,
            stdout=subprocess.DEVNULL,
            check=True,
        )
        timings.append((time.perf_counter() - start) * 1000)
    return timings


def main() -> None:
    results = {}
    for path in FONTS:
        load = benchmark_load(path)
        shape = benchmark_shape(path)
        results[path.name] = {
            "bytes": path.stat().st_size,
            "fonttools_load_ms_median": round(statistics.median(load), 3),
            "harfbuzz_shape_108k_chars_ms_median": (
                round(statistics.median(shape), 3) if shape else None
            ),
        }
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
