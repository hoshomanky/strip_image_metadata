# cleanAIImages

English version: [README.md](./README.md)

一个本地图片隐私清理工具，用于移除图片文件中常见的嵌入式元数据。

本项目不承诺绕过任何平台的审核、风控或识别机制。它的目标是做本地隐私清理，删除常见的 EXIF、XMP、部分与 IPTC 相邻的容器元数据，以及 PNG / WebP 中常见的文本或内容凭证相关块。

## 支持格式

- `jpg` / `jpeg`
- `png`
- `webp`

## 使用方式

需要 Python 3.10 及以上版本。

先扫描，不修改文件：

```bash
python scripts/strip_image_metadata.py ./images --scan-only --recursive
```

清理单张图片：

```bash
python scripts/strip_image_metadata.py input.jpg --output-dir cleaned
```

清理整个目录：

```bash
python scripts/strip_image_metadata.py ./images --output-dir ./cleaned --recursive
```

允许覆盖输出目录中的同名文件：

```bash
python scripts/strip_image_metadata.py ./images --output-dir ./cleaned --recursive --overwrite
```

## 图形界面 / EXE

如果你希望直接双击使用，可以先打包：

```bash
build_exe.bat
```

打包完成后会生成：

```text
dist\strip_image_metadata_gui.exe
```

把这个 `.exe` 复制到你要处理图片的目录里，然后双击即可：

- 程序会自动把 exe 所在目录当作输入目录
- 会弹框询问是否递归处理下层文件夹
- 清理后的文件会输出到当前目录下的 `cleaned_output`
- 原图不会被直接覆盖

## 行为说明

- `--scan-only` 只扫描并报告可疑元数据或容器标记，不会写出任何文件。
- 默认将清理后的文件写入 `--output-dir` 指定目录，避免直接修改原图。
- 只有在你显式传入 `--overwrite` 时，才会覆盖输出目录中已有的同名文件。
- 在容器格式允许的前提下，工具会尽量直接移除元数据，而不主动重渲染像素内容。
- 命令执行后会输出摘要，包括扫描/处理数量、跳过数量和失败数量。

## 当前可识别/清理的内容

- JPEG 中的 `APP0` 到 `APP15`、`COM`
- PNG 中的 `tEXt`、`zTXt`、`iTXt`、`eXIf`、`caBX`
- WebP 中的 `EXIF`、`XMP `、`ICCP`

其中，PNG 的 `caBX` 常见于内容凭证负载，可能承载 CBOR / JUMBF / C2PA 相关数据。
