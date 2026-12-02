#!/usr/bin/env python3
"""Tightly crop one unrotated figure PDF without rasterizing its contents."""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

from PyPDF2 import PdfReader, PdfWriter
from PyPDF2.generic import RectangleObject


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def crop(source, target, padding=0.2, receipt=None):
    source, target = Path(source).resolve(), Path(target).resolve()
    if source == target:
        raise ValueError("Use a distinct output path; retain the source or its editable original.")
    if padding < 0:
        raise ValueError("Padding must be nonnegative.")
    if not shutil.which("gs"):
        raise RuntimeError("Ghostscript (gs) is required for visible-content bounds.")
    reader = PdfReader(str(source))
    if len(reader.pages) != 1:
        raise ValueError("This helper is for a single figure page, not a multipage manuscript.")
    page = reader.pages[0]
    if int(page.get("/Rotate", 0)) % 360:
        raise ValueError("Normalize page rotation before using this helper.")
    media = [float(v) for v in page.mediabox]
    result = subprocess.run(
        [
            "gs",
            "-q",
            "-dSAFER",
            "-dNOPAUSE",
            "-dBATCH",
            "-dFirstPage=1",
            "-dLastPage=1",
            "-sDEVICE=bbox",
            str(source),
        ],
        text=True,
        capture_output=True,
        check=True,
        timeout=90,
    )
    matches = re.findall(
        r"%%HiResBoundingBox:\s*([-+\d.eE]+)\s+([-+\d.eE]+)\s+([-+\d.eE]+)\s+([-+\d.eE]+)",
        result.stderr + result.stdout,
    )
    if len(matches) != 1:
        raise ValueError("Expected exactly one high-resolution content bounding box.")
    ink = [float(v) for v in matches[0]]
    if ink[2] <= ink[0] or ink[3] <= ink[1]:
        raise ValueError("The page has no detectable visible content.")
    # Ghostscript bbox coordinates are relative to the displayed page origin.
    ink = [ink[0] + media[0], ink[1] + media[1], ink[2] + media[0], ink[3] + media[1]]
    bounds = [
        max(media[0], ink[0] - padding),
        max(media[1], ink[1] - padding),
        min(media[2], ink[2] + padding),
        min(media[3], ink[3] + padding),
    ]
    if bounds[2] <= bounds[0] or bounds[3] <= bounds[1]:
        raise ValueError("Content bounding box does not intersect the page.")
    stream = page.get_contents().get_data()
    for name in ["mediabox", "cropbox", "trimbox", "bleedbox", "artbox"]:
        setattr(page, name, RectangleObject(bounds))
    writer = PdfWriter()
    writer.add_page(page)
    metadata = {k: str(v) for k, v in (reader.metadata or {}).items() if isinstance(v, str)}
    if metadata:
        writer.add_metadata(metadata)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("wb") as output:
        writer.write(output)
    check = PdfReader(str(target)).pages[0]
    if check.get_contents().get_data() != stream:
        raise RuntimeError("PDF content stream changed unexpectedly.")
    report = {
        "source_sha256": digest(source),
        "output_sha256": digest(target),
        "original_media_box_pt": media,
        "visible_content_box_pt": ink,
        "cropped_media_box_pt": bounds,
        "padding_pt": padding,
        "size_mm": [(bounds[2] - bounds[0]) * 25.4 / 72, (bounds[3] - bounds[1]) * 25.4 / 72],
        "content_stream_unchanged": True,
        "rasterized": False,
        "boundary_review_required": True,
    }
    if receipt:
        Path(receipt).write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument(
        "--padding-pt",
        type=float,
        default=0.2,
        help="Tiny stroke-safety allowance, not a decorative margin (default0.2pt).",
    )
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    print(json.dumps(crop(args.source, args.target, args.padding_pt, args.receipt)))
