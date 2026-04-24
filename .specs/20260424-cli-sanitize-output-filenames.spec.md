# Spec: Sanitize Cleaned Output Filenames

- Spec File: `.specs/20260424-cli-sanitize-output-filenames.spec.md`
- Status: `done`
- Updated At: `2026-04-24 09:42`
- Constraints: max 2 references in section 2; 5-8 checklist items in section 4; use repo-relative paths.

## 1. Goal and Scope (do / do-not)
- Do:
  - Ensure cleaned image outputs do not keep source filename text such as `ChatGPT Image ...`.
  - Keep extensions so the cleaned files remain easy to open as image files.
  - Preserve existing metadata stripping behavior and overwrite semantics.
- Do not:
  - Rename or modify the original input files.
  - Add third-party dependencies or change GUI flow beyond the output naming behavior inherited from the core processor.
  - Re-render images or alter pixels.

## 2. Dependency Search (max 2 references)
- Reference 1: `scripts/strip_image_metadata.py` (reuse point: `output_path_for` centralizes destination path selection)
- Reference 2: `.specs/20260423-cli-strip-image-metadata.spec.md` (reuse point: established CLI/GUI metadata cleaning scope and regression entries)

## 3. Impacted Files (repo-relative paths)
- [x] `.specs/20260424-cli-sanitize-output-filenames.spec.md` (new)
- [x] `scripts/strip_image_metadata.py` (modified)

## 4. Task Checklist (5-8 items, class or method granularity)
- [x] `.specs/20260424-cli-sanitize-output-filenames.spec.md` -> `document`: define the output filename privacy scope. Completion criteria: spec has all 5 required sections.
- [x] `scripts/strip_image_metadata.py` -> `safe_output_name`: add neutral deterministic output filename generation. Completion criteria: source names containing `ChatGPT` produce destinations without that text.
- [x] `scripts/strip_image_metadata.py` -> `output_path_for`: route both single-file and directory inputs through neutral destination naming. Completion criteria: processed output paths no longer include the original basename.
- [x] `scripts/strip_image_metadata.py` -> `process_path`: keep overwrite and skip behavior compatible with the new deterministic destinations. Completion criteria: rerunning without `--overwrite` skips existing cleaned outputs.
- [x] `scripts/strip_image_metadata.py` -> `manual regression`: run a local sample with a `ChatGPT` filename and verify output name plus scan behavior. Completion criteria: command output and directory listing show no `ChatGPT` in cleaned filename.

## 5. Risks and Regression
- Risks:
  - Users may be used to original filenames in the output directory; neutral names trade readability for privacy.
  - Deterministic names must remain stable so overwrite prompts and skip behavior stay understandable.
- Regression (main flow):
  - `python scripts/strip_image_metadata.py <input> --output-dir <dir>`
  - `python scripts/strip_image_metadata.py <input-dir> --output-dir <dir> --recursive`
  - Verified with `tmp_filename_privacy_check/input/ChatGPT Image 2026年4月24日 09_19_25.png`: output was `cleaned_090d1c33e1c0.png`.
- Regression (failure flow):
  - Existing output without overwrite should still be skipped instead of silently replaced.
  - Verified rerun without `--overwrite`: existing neutral output was skipped.
- Regression (impacted entries):
  - `scripts/strip_image_metadata.py`
