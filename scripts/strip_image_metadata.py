#!/usr/bin/env python3
"""Batch strip common metadata blocks from JPEG, PNG, and WebP images.

This tool is intended for privacy cleanup. It removes common container metadata
without intentionally altering image pixels.
"""

from __future__ import annotations

import argparse
import hashlib
import struct
import sys
from pathlib import Path


SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
JPEG_SOI = b"\xff\xd8"
WEBP_RIFF = b"RIFF"
WEBP_SIGNATURE = b"WEBP"

PNG_REMOVE_CHUNKS = {b"tEXt", b"zTXt", b"iTXt", b"eXIf", b"caBX"}
WEBP_REMOVE_CHUNKS = {b"EXIF", b"XMP ", b"ICCP"}
JPEG_METADATA_MARKERS = {
    0xE0: "APP0",
    0xE1: "APP1",
    0xE2: "APP2",
    0xE3: "APP3",
    0xE4: "APP4",
    0xE5: "APP5",
    0xE6: "APP6",
    0xE7: "APP7",
    0xE8: "APP8",
    0xE9: "APP9",
    0xEA: "APP10",
    0xEB: "APP11",
    0xEC: "APP12",
    0xED: "APP13",
    0xEE: "APP14",
    0xEF: "APP15",
    0xFE: "COM",
}


class MetadataStripError(Exception):
    """Raised when an image cannot be parsed safely."""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Strip common metadata from JPEG, PNG, and WebP files."
    )
    parser.add_argument("input", help="Input image file or directory.")
    parser.add_argument(
        "--output-dir",
        help="Directory where cleaned files will be written.",
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Recurse into subdirectories when the input is a directory.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow overwriting files that already exist in the output directory.",
    )
    parser.add_argument(
        "--scan-only",
        action="store_true",
        help="Report suspicious metadata/container markers without writing output files.",
    )
    return parser.parse_args()


def iter_image_files(input_path: Path, recursive: bool) -> list[Path]:
    if input_path.is_file():
        return [input_path]
    pattern = "**/*" if recursive else "*"
    return sorted(
        path
        for path in input_path.glob(pattern)
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    )


def _is_relative_to(path: Path, other: Path) -> bool:
    try:
        path.relative_to(other)
        return True
    except ValueError:
        return False


def strip_jpeg_metadata(data: bytes) -> bytes:
    if not data.startswith(JPEG_SOI):
        raise MetadataStripError("Invalid JPEG signature")

    out = bytearray(data[:2])
    pos = 2
    data_len = len(data)

    while pos < data_len:
        if data[pos] != 0xFF:
            raise MetadataStripError("Expected JPEG marker")

        while pos < data_len and data[pos] == 0xFF:
            pos += 1
        if pos >= data_len:
            raise MetadataStripError("Truncated JPEG marker")

        marker = data[pos]
        pos += 1

        if marker == 0xD9:
            out.extend(b"\xff\xd9")
            break

        if marker == 0xDA:
            if pos + 2 > data_len:
                raise MetadataStripError("Truncated JPEG SOS segment")
            length = struct.unpack(">H", data[pos : pos + 2])[0]
            if length < 2 or pos + length > data_len:
                raise MetadataStripError("Invalid JPEG SOS segment length")
            out.extend(b"\xff\xda")
            out.extend(data[pos : pos + length])
            out.extend(data[pos + length :])
            return bytes(out)

        if marker in {0x01} or 0xD0 <= marker <= 0xD8:
            out.extend(b"\xff" + bytes([marker]))
            continue

        if pos + 2 > data_len:
            raise MetadataStripError("Truncated JPEG segment length")
        length = struct.unpack(">H", data[pos : pos + 2])[0]
        if length < 2 or pos + length > data_len:
            raise MetadataStripError("Invalid JPEG segment length")

        segment = data[pos - 2 : pos + length]
        pos += length

        if 0xE0 <= marker <= 0xEF or marker == 0xFE:
            continue
        out.extend(segment)

    return bytes(out)


def scan_jpeg_metadata(data: bytes) -> list[str]:
    if not data.startswith(JPEG_SOI):
        raise MetadataStripError("Invalid JPEG signature")

    findings: list[str] = []
    pos = 2
    data_len = len(data)

    while pos < data_len:
        if data[pos] != 0xFF:
            raise MetadataStripError("Expected JPEG marker")

        while pos < data_len and data[pos] == 0xFF:
            pos += 1
        if pos >= data_len:
            raise MetadataStripError("Truncated JPEG marker")

        marker = data[pos]
        pos += 1

        if marker == 0xD9:
            break
        if marker == 0xDA:
            break
        if marker in {0x01} or 0xD0 <= marker <= 0xD8:
            continue

        if pos + 2 > data_len:
            raise MetadataStripError("Truncated JPEG segment length")
        length = struct.unpack(">H", data[pos : pos + 2])[0]
        if length < 2 or pos + length > data_len:
            raise MetadataStripError("Invalid JPEG segment length")

        if marker in JPEG_METADATA_MARKERS:
            findings.append(f"{JPEG_METADATA_MARKERS[marker]} ({length - 2} bytes)")
        pos += length

    return findings


def strip_png_metadata(data: bytes) -> bytes:
    if not data.startswith(PNG_SIGNATURE):
        raise MetadataStripError("Invalid PNG signature")

    out = bytearray(PNG_SIGNATURE)
    pos = len(PNG_SIGNATURE)
    saw_iend = False

    while pos < len(data):
        if pos + 8 > len(data):
            raise MetadataStripError("Truncated PNG chunk header")
        length = struct.unpack(">I", data[pos : pos + 4])[0]
        chunk_type = data[pos + 4 : pos + 8]
        chunk_start = pos
        chunk_end = pos + 12 + length
        if chunk_end > len(data):
            raise MetadataStripError("Truncated PNG chunk data")
        chunk = data[chunk_start:chunk_end]
        pos = chunk_end

        if chunk_type not in PNG_REMOVE_CHUNKS:
            out.extend(chunk)
        if chunk_type == b"IEND":
            saw_iend = True
            break

    if not saw_iend:
        raise MetadataStripError("PNG missing IEND chunk")
    return bytes(out)


def scan_png_metadata(data: bytes) -> list[str]:
    if not data.startswith(PNG_SIGNATURE):
        raise MetadataStripError("Invalid PNG signature")

    findings: list[str] = []
    pos = len(PNG_SIGNATURE)
    saw_iend = False

    while pos < len(data):
        if pos + 8 > len(data):
            raise MetadataStripError("Truncated PNG chunk header")
        length = struct.unpack(">I", data[pos : pos + 4])[0]
        chunk_type = data[pos + 4 : pos + 8]
        chunk_end = pos + 12 + length
        if chunk_end > len(data):
            raise MetadataStripError("Truncated PNG chunk data")

        if chunk_type in PNG_REMOVE_CHUNKS:
            name = chunk_type.decode("latin1")
            if chunk_type == b"caBX":
                findings.append(f"{name} ({length} bytes, content credentials payload)")
            else:
                findings.append(f"{name} ({length} bytes)")

        pos = chunk_end
        if chunk_type == b"IEND":
            saw_iend = True
            break

    if not saw_iend:
        raise MetadataStripError("PNG missing IEND chunk")
    return findings


def _set_vp8x_flags(payload: bytes, removed: set[bytes]) -> bytes:
    if len(payload) < 10:
        raise MetadataStripError("Invalid VP8X payload")
    flags = payload[0]
    if b"ICCP" in removed:
        flags &= ~0b0010_0000
    if b"EXIF" in removed:
        flags &= ~0b0000_1000
    if b"XMP " in removed:
        flags &= ~0b0000_0100
    return bytes([flags]) + payload[1:]


def strip_webp_metadata(data: bytes) -> bytes:
    if len(data) < 12 or data[:4] != WEBP_RIFF or data[8:12] != WEBP_SIGNATURE:
        raise MetadataStripError("Invalid WebP signature")

    pos = 12
    chunks: list[tuple[bytes, bytes]] = []
    removed: set[bytes] = set()

    while pos + 8 <= len(data):
        chunk_type = data[pos : pos + 4]
        chunk_size = struct.unpack("<I", data[pos + 4 : pos + 8])[0]
        data_start = pos + 8
        data_end = data_start + chunk_size
        padded_end = data_end + (chunk_size % 2)
        if padded_end > len(data):
            raise MetadataStripError("Truncated WebP chunk")
        payload = data[data_start:data_end]
        pos = padded_end

        if chunk_type in WEBP_REMOVE_CHUNKS:
            removed.add(chunk_type)
            continue
        chunks.append((chunk_type, payload))

    updated_chunks: list[tuple[bytes, bytes]] = []
    for chunk_type, payload in chunks:
        if chunk_type == b"VP8X" and removed:
            payload = _set_vp8x_flags(payload, removed)
        updated_chunks.append((chunk_type, payload))

    body = bytearray()
    for chunk_type, payload in updated_chunks:
        body.extend(chunk_type)
        body.extend(struct.pack("<I", len(payload)))
        body.extend(payload)
        if len(payload) % 2:
            body.append(0)

    riff_size = 4 + len(body)
    return WEBP_RIFF + struct.pack("<I", riff_size) + WEBP_SIGNATURE + body


def scan_webp_metadata(data: bytes) -> list[str]:
    if len(data) < 12 or data[:4] != WEBP_RIFF or data[8:12] != WEBP_SIGNATURE:
        raise MetadataStripError("Invalid WebP signature")

    findings: list[str] = []
    pos = 12

    while pos + 8 <= len(data):
        chunk_type = data[pos : pos + 4]
        chunk_size = struct.unpack("<I", data[pos + 4 : pos + 8])[0]
        data_start = pos + 8
        data_end = data_start + chunk_size
        padded_end = data_end + (chunk_size % 2)
        if padded_end > len(data):
            raise MetadataStripError("Truncated WebP chunk")

        if chunk_type in WEBP_REMOVE_CHUNKS:
            findings.append(f"{chunk_type.decode('latin1')} ({chunk_size} bytes)")
        pos = padded_end

    return findings


def strip_metadata(data: bytes, suffix: str) -> bytes:
    suffix = suffix.lower()
    if suffix in {".jpg", ".jpeg"}:
        return strip_jpeg_metadata(data)
    if suffix == ".png":
        return strip_png_metadata(data)
    if suffix == ".webp":
        return strip_webp_metadata(data)
    raise MetadataStripError(f"Unsupported file type: {suffix}")


def scan_metadata(data: bytes, suffix: str) -> list[str]:
    suffix = suffix.lower()
    if suffix in {".jpg", ".jpeg"}:
        return scan_jpeg_metadata(data)
    if suffix == ".png":
        return scan_png_metadata(data)
    if suffix == ".webp":
        return scan_webp_metadata(data)
    raise MetadataStripError(f"Unsupported file type: {suffix}")


def safe_output_name(source: Path, input_root: Path) -> str:
    if input_root.is_file():
        identity = str(source.resolve())
    else:
        identity = source.relative_to(input_root).as_posix()
    digest = hashlib.sha256(identity.encode("utf-8", "surrogatepass")).hexdigest()[:12]
    return f"cleaned_{digest}{source.suffix.lower()}"


def output_path_for(source: Path, input_root: Path, output_dir: Path) -> Path:
    return output_dir / safe_output_name(source, input_root)


def process_path(
    input_path: Path,
    output_dir: Path,
    recursive: bool,
    overwrite: bool,
    scan_only: bool,
) -> int:
    files = iter_image_files(input_path, recursive)
    if not files:
        print("No supported image files found.", file=sys.stderr)
        return 1

    processed = 0
    skipped = 0
    failed = 0
    flagged = 0

    for source in files:
        if not scan_only and _is_relative_to(source, output_dir):
            skipped += 1
            print(f"SKIP  {source} (inside output directory)")
            continue

        try:
            data = source.read_bytes()
            if scan_only:
                findings = scan_metadata(data, source.suffix)
                if findings:
                    flagged += 1
                    print(f"FLAG  {source}")
                    for finding in findings:
                        print(f"      {finding}")
                else:
                    print(f"CLEAN {source}")
                processed += 1
                continue

            destination = output_path_for(source, input_path, output_dir)
            destination.parent.mkdir(parents=True, exist_ok=True)

            if destination.exists() and not overwrite:
                skipped += 1
                print(f"SKIP  {source} -> {destination} (exists)")
                continue

            cleaned = strip_metadata(data, source.suffix)
            destination.write_bytes(cleaned)
            processed += 1
            print(f"OK    {source} -> {destination}")
        except (OSError, MetadataStripError) as exc:
            failed += 1
            print(f"FAIL  {source} ({exc})", file=sys.stderr)

    if scan_only:
        print(
            f"Summary: scanned={processed} flagged={flagged} failed={failed} total={len(files)}"
        )
    else:
        print(
            f"Summary: processed={processed} skipped={skipped} failed={failed} total={len(files)}"
        )
    return 0 if failed == 0 else 2


def main() -> int:
    args = parse_args()
    input_path = Path(args.input).expanduser().resolve()

    if not input_path.exists():
        print(f"Input path does not exist: {input_path}", file=sys.stderr)
        return 1

    if not args.scan_only and not args.output_dir:
        print("--output-dir is required unless --scan-only is used.", file=sys.stderr)
        return 1

    output_dir = (
        Path(args.output_dir).expanduser().resolve()
        if args.output_dir
        else Path.cwd()
    )

    if not args.scan_only:
        output_dir.mkdir(parents=True, exist_ok=True)
    return process_path(
        input_path, output_dir, args.recursive, args.overwrite, args.scan_only
    )


if __name__ == "__main__":
    sys.exit(main())
