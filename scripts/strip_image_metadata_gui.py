#!/usr/bin/env python3
"""Double-click GUI wrapper for stripping image metadata in the current folder."""

from __future__ import annotations

import sys
from pathlib import Path
from tkinter import Tk, messagebox

import strip_image_metadata as core


OUTPUT_DIR_NAME = "cleaned_output"


def get_target_directory() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path.cwd().resolve()


def ask_recursive() -> bool | None:
    return messagebox.askyesnocancel(
        "选择处理范围",
        "是否递归处理子文件夹中的图片？\n\n是：处理当前目录和所有下层文件夹\n否：只处理当前目录\n取消：退出",
    )


def ask_overwrite(output_dir: Path) -> bool:
    if not output_dir.exists():
        return False
    return messagebox.askyesno(
        "输出目录已存在",
        f"检测到输出目录已存在：\n{output_dir}\n\n是否覆盖其中同名文件？",
    )


def main() -> int:
    root = Tk()
    root.withdraw()

    target_dir = get_target_directory()
    output_dir = target_dir / OUTPUT_DIR_NAME

    recursive = ask_recursive()
    if recursive is None:
        messagebox.showinfo("已取消", "未执行任何处理。")
        return 0

    overwrite = ask_overwrite(output_dir)
    scope = "当前目录及子目录" if recursive else "仅当前目录"
    confirmed = messagebox.askokcancel(
        "开始处理",
        f"输入目录：\n{target_dir}\n\n输出目录：\n{output_dir}\n\n处理范围：{scope}\n\n将保留原图并输出到新目录。",
    )
    if not confirmed:
        messagebox.showinfo("已取消", "未执行任何处理。")
        return 0

    exit_code = core.process_path(
        target_dir,
        output_dir,
        recursive=recursive,
        overwrite=overwrite,
        scan_only=False,
    )

    if exit_code == 0:
        messagebox.showinfo(
            "处理完成",
            f"图片处理完成。\n\n输入目录：\n{target_dir}\n\n输出目录：\n{output_dir}",
        )
    else:
        messagebox.showwarning(
            "处理结束",
            "处理过程中存在失败文件，请查看控制台输出了解详情。",
        )
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
