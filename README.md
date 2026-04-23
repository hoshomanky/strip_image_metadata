# cleanAIImages

Local privacy-cleaning utility for removing common embedded metadata from image files.

中文说明见 [README_ZH.md](./README_ZH.md).

This project does not promise to bypass moderation, review, or platform detection. It is intended to strip common metadata blocks such as EXIF, XMP, IPTC-adjacent container segments, PNG/WebP text metadata, and PNG `caBX` content-credential payloads from supported files.

## Supported formats

- `jpg` / `jpeg`
- `png`
- `webp`

## Usage

Requires Python 3.10+.

```bash
python scripts/strip_image_metadata.py ./images --scan-only --recursive
python scripts/strip_image_metadata.py input.jpg --output-dir cleaned
python scripts/strip_image_metadata.py ./images --output-dir ./cleaned --recursive
python scripts/strip_image_metadata.py ./images --output-dir ./cleaned --recursive --overwrite
```

## Behavior

- Writes cleaned files to the output directory.
- `--scan-only` performs inspection only and does not write any output files.
- Keeps the original files untouched unless you point the output directory somewhere that already contains matching names and pass `--overwrite`.
- Preserves image payload without intentional re-rendering when the container format allows direct metadata stripping.
- Prints a summary with processed, skipped, and failed counts.
