from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "site-dist"


def main() -> None:
    OUTPUT.mkdir(exist_ok=True)
    html = (ROOT / "docs" / "base64-image.html").read_text()
    html = html.replace("../dist/Sojournal", "Sojournal")
    (OUTPUT / "index.html").write_text(html)

    for name in ("SojournalGrayscale-Regular.ttf", "SojournalColor-Regular.ttf"):
        shutil.copy2(ROOT / "dist" / name, OUTPUT / name)


if __name__ == "__main__":
    main()
