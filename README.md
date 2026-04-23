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

## GUI / EXE

For a double-click workflow on Windows:

```bash
build_exe.bat
```

This creates:

```text
dist\strip_image_metadata_gui.exe
```

You can copy that `.exe` into any folder that contains images, then double-click it:

- It uses the executable's folder as the input directory.
- It asks whether to process subfolders recursively.
- It writes cleaned files into `cleaned_output` inside that same folder.
- It keeps original files untouched.

## Behavior

- Writes cleaned files to the output directory.
- `--scan-only` performs inspection only and does not write any output files.
- Keeps the original files untouched unless you point the output directory somewhere that already contains matching names and pass `--overwrite`.
- Preserves image payload without intentional re-rendering when the container format allows direct metadata stripping.
- Prints a summary with processed, skipped, and failed counts.
