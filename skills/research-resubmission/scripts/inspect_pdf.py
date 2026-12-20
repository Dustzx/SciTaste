#!/usr/bin/env python3
"""Read-only PDF/source inspection and optional page previews; no layout approval."""

import argparse
import datetime
import hashlib
import json
import re
import shutil
import subprocess
import zipfile
from pathlib import Path, PurePosixPath


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def run(args):
    return subprocess.check_output(args, text=True, stderr=subprocess.PIPE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--log", type=Path)
    parser.add_argument("--source-zip", type=Path)
    parser.add_argument("--main", default="main.tex")
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    pdf = args.pdf.resolve(strict=True)
    out = args.out.resolve()
    if out.exists() and any(out.iterdir()):
        parser.error("--out must be absent or empty; preserve previous reports")
    required = ["pdfinfo", "pdftotext"] + (["pdftoppm"] if args.render else [])
    missing = [x for x in required if not shutil.which(x)]
    if missing:
        parser.error("Missing local tools: " + ", ".join(missing))
    if args.render:
        try:
            from PIL import Image, ImageDraw
        except ImportError:
            parser.error("--render requires Pillow in the chosen Python environment")
    info = run(["pdfinfo", str(pdf)])
    pages = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
    paper = re.search(r"^Page size:\s+(.+)", info, re.M)
    text = run(["pdftotext", "-layout", str(pdf), "-"])
    report = {
        "created_at_utc": datetime.datetime.now(datetime.UTC).isoformat(),
        "pdf": {
            "path": str(pdf),
            "sha256": sha(pdf),
            "pages": pages,
            "page_size": paper.group(1) if paper else None,
        },
        "layout_text_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "log": None,
        "source_zip": None,
        "previews": [],
        "page_signals": [],
        "manual_review_required": True,
        "submission_readiness": "not_determined",
        "interpretation": "No log warning is not a visual pass. Sparse pages may be valid. "
        "Check table labels, row/column mapping, final font size, first "
        "discussion, float order, page limits and task scope manually.",
    }
    if args.log:
        log = args.log.resolve(strict=True)
        lines = log.read_text(errors="replace").splitlines()
        report["log"] = {
            "path": str(log),
            "sha256": sha(log),
            "overfull": [x for x in lines if "Overfull" in x],
            "references": [
                x for x in lines if "undefined" in x.lower() or "multiply defined" in x.lower()
            ],
            "errors": [x for x in lines if x.startswith("!")],
            "note": "Bound source log only; this script does not establish its build lineage.",
        }
    if args.source_zip:
        archive = args.source_zip.resolve(strict=True)
        with zipfile.ZipFile(archive) as z:
            names = z.namelist()
        unsafe = [
            n
            for n in names
            if PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts or "\\" in n
        ]
        report["source_zip"] = {
            "path": str(archive),
            "sha256": sha(archive),
            "entries": len(names),
            "main_at_root": args.main in names,
            "unsafe_paths": unsafe,
            "clean_rebuild": "not_performed_by_this_script",
        }
    out.mkdir(parents=True, exist_ok=True)
    if args.render:
        prefix = out / "page"
        subprocess.run(
            ["pdftoppm", "-scale-to", "700", "-png", str(pdf), str(prefix)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        images = sorted(out.glob("page-*.png"))
        if len(images) != pages:
            raise RuntimeError("Rendered page count does not match pdfinfo")
        for i, path in enumerate(images, 1):
            with Image.open(path) as im:
                im = im.convert("L")
                im.thumbnail((180, 240))
                w, h = im.size
                # Central content excludes common review rulers and page headers/footers.
                area = im.crop((int(w * 0.15), int(h * 0.12), int(w * 0.85), int(h * 0.90)))
                aw, ah = area.size
                marked = []
                for row in range(ah):
                    ink = sum(x < 235 for x in area.crop((0, row, aw, row + 1)).getdata())
                    marked.append(ink >= max(2, int(aw * 0.01)))
                longest = current = 0
                used = [j for j, x in enumerate(marked) if x]
                for x in marked[min(used) : max(used) + 1] if used else marked:
                    current = 0 if x else current + 1
                    longest = max(longest, current)
                occupancy = sum(marked) / max(1, ah)
                gap = longest / max(1, ah)
                report["page_signals"].append(
                    {
                        "page": i,
                        "occupied_row_fraction": round(occupancy, 3),
                        "longest_internal_blank_fraction": round(gap, 3),
                        "review_candidate": occupancy < 0.28 or gap > 0.30,
                        "signal_is_not_a_defect_verdict": True,
                    }
                )
        for start in range(0, len(images), 12):
            subset = images[start : start + 12]
            rows = (len(subset) + 3) // 4
            canvas = Image.new("RGB", (1440, rows * 490), "#cccccc")
            draw = ImageDraw.Draw(canvas)
            for j, path in enumerate(subset):
                with Image.open(path) as im:
                    im = im.convert("RGB")
                    im.thumbnail((350, 460))
                    x = j % 4 * 360 + (360 - im.width) // 2
                    y = j // 4 * 490 + 22
                    canvas.paste(im, (x, y))
                draw.text(
                    (j % 4 * 360 + 6, j // 4 * 490 + 4), f"Page {start + j + 1}", fill="black"
                )
            contact = out / f"contact_{start // 12 + 1}.png"
            canvas.save(contact)
            report["previews"].append(contact.name)
    (out / "REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(
        json.dumps(
            {
                "report": str(out / "REPORT.json"),
                "pages": pages,
                "manual_review_required": True,
                "submission_readiness": "not_determined",
            }
        )
    )


if __name__ == "__main__":
    main()
