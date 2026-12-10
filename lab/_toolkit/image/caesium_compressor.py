"""
Created: 2026-11-30
Author: Victor Cheng
Email: hi@victor42.work
Description: 调用 Caesium CLI (caesiumclt) 原格式压缩图片，支持跨平台（Windows/WSL/macOS/Linux）
"""

import argparse
from collections import defaultdict
import glob
import os
import re
import shutil
import subprocess
import sys

current_dir = os.path.dirname(__file__)
sys.path.insert(0, os.path.dirname(current_dir))

from utils.basic import get_param_value, get_source_files
from utils.path import (
    PATH_DOWNLOADS,
    PATH_DOWNLOADS_FROM_WIN,
    get_platform,
    windows_username,
)

SUPPORTED_EXTENSIONS = ["jpg", "jpeg", "png", "webp", "gif"]
DEFAULT_QUALITY = 80


def normalize_input_path(path: str, platform_type: str) -> str:
    """清理用户输入路径，并在 WSL 下将 Windows 盘符路径转为 POSIX 路径。"""
    cleaned = path.strip().strip('"').strip("'")
    if platform_type == "wsl" and re.match(r"^[A-Za-z]:[\\/]", cleaned):
        try:
            res = subprocess.run(
                ["wslpath", "-u", cleaned],
                capture_output=True,
                text=True,
                stdin=subprocess.DEVNULL,
                check=False,
            )
            if res.returncode == 0 and res.stdout.strip():
                return res.stdout.strip()
        except FileNotFoundError:
            pass
        drive = cleaned[0].lower()
        rest = cleaned[2:].lstrip("\\/").replace("\\", "/")
        return f"/mnt/{drive}/{rest}" if rest else f"/mnt/{drive}"
    return os.path.expanduser(cleaned)


def _install_hint(platform_type: str) -> str:
    """返回对应平台的 Caesium CLI 安装提示。"""
    if platform_type in ("windows", "wsl"):
        return "winget install SaeraSoft.CaesiumCLT"
    if platform_type == "mac":
        return "brew install caesiumclt"
    return "cargo install caesiumclt"


def _find_first_existing(candidates) -> str | None:
    """从候选路径或可执行文件列表中返回第一个存在的路径。"""
    for candidate in candidates:
        if candidate and os.path.isfile(candidate):
            return candidate
    return None


def find_caesiumclt(platform_type: str) -> str:
    """按当前平台定位 caesiumclt 可执行文件；WSL 优先调用 Windows 侧 caesiumclt.exe。"""
    if platform_type == "windows":
        which_bin = shutil.which("caesiumclt") or shutil.which("caesiumclt.exe")
        if which_bin:
            return which_bin
        local_appdata = os.environ.get("LOCALAPPDATA", "")
        candidates = []
        if local_appdata:
            candidates.append(
                os.path.join(
                    local_appdata, "Microsoft", "WinGet", "Links", "caesiumclt.exe"
                )
            )
            winget_glob = os.path.join(
                local_appdata,
                "Microsoft",
                "WinGet",
                "Packages",
                "SaeraSoft.CaesiumCLT_*",
                "**",
                "caesiumclt.exe",
            )
            candidates.extend(sorted(glob.glob(winget_glob, recursive=True), reverse=True))
        found = _find_first_existing(candidates)
        if found:
            return found

    elif platform_type == "wsl":
        # WSL 下图片通常位于 Windows 侧且只在 Windows 侧安装 Caesium CLI，
        # 因此优先探测 Windows 侧 caesiumclt.exe。
        which_exe = shutil.which("caesiumclt.exe")
        if which_exe:
            return which_exe
        win_local_appdata = f"/mnt/c/Users/{windows_username}/AppData/Local"
        candidates = [
            os.path.join(
                win_local_appdata, "Microsoft", "WinGet", "Links", "caesiumclt.exe"
            )
        ]
        winget_glob = os.path.join(
            win_local_appdata,
            "Microsoft",
            "WinGet",
            "Packages",
            "SaeraSoft.CaesiumCLT_*",
            "**",
            "caesiumclt.exe",
        )
        candidates.extend(sorted(glob.glob(winget_glob, recursive=True), reverse=True))
        found = _find_first_existing(candidates)
        if found:
            return found
        which_linux = shutil.which("caesiumclt")
        if which_linux:
            return which_linux

    elif platform_type == "mac":
        which_bin = shutil.which("caesiumclt")
        if which_bin:
            return which_bin
        candidates = [
            "/opt/homebrew/bin/caesiumclt",
            "/usr/local/bin/caesiumclt",
            os.path.expanduser("~/.cargo/bin/caesiumclt"),
        ]
        found = _find_first_existing(candidates)
        if found:
            return found

    else:
        which_bin = shutil.which("caesiumclt")
        if which_bin:
            return which_bin
        candidates = [
            os.path.expanduser("~/.cargo/bin/caesiumclt"),
            "/usr/local/bin/caesiumclt",
        ]
        found = _find_first_existing(candidates)
        if found:
            return found

    raise FileNotFoundError(
        f"未找到 caesiumclt 可执行文件（当前平台: {platform_type}）。"
        f"请先安装: {_install_hint(platform_type)}"
    )


def to_cli_path(path: str, platform_type: str, binary_path: str) -> str:
    """将路径转换为目标 caesiumclt 二进制可识别的路径格式。"""
    use_windows_exe = platform_type == "wsl" and binary_path.lower().endswith(".exe")
    if not use_windows_exe:
        return os.path.abspath(path)

    if re.match(r"^(?:[A-Za-z]:\\|\\\\)", path):
        return path

    abs_path = os.path.abspath(path)
    try:
        res = subprocess.run(
            ["wslpath", "-w", abs_path],
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip()
    except FileNotFoundError:
        pass

    match = re.match(r"^/mnt/([a-zA-Z])(/.*)?$", abs_path)
    if match:
        drive = match.group(1).upper()
        rest = (match.group(2) or "").lstrip("/").replace("/", "\\")
        return f"{drive}:\\{rest}" if rest else f"{drive}:\\"

    raise RuntimeError(
        f"无法将非 /mnt/<drive> 路径转换为 Windows 路径（wslpath 不可用）: {abs_path}"
    )


def build_caesium_cmd(
    binary_path: str,
    input_files: list[str],
    output_dir: str,
    platform_type: str,
    quality: int | None = None,
    lossless: bool = False,
    max_size: str | None = None,
    exif: bool = False,
    keep_dates: bool = False,
    overwrite: str = "all",
) -> list[str]:
    """构造 caesiumclt 命令行参数列表（始终以原格式输出）。"""
    cmd = [binary_path, "--format", "original"]

    if lossless:
        cmd.append("--lossless")
    elif max_size is not None:
        cmd.extend(["--max-size", str(max_size)])
    else:
        effective_quality = DEFAULT_QUALITY if quality is None else quality
        cmd.extend(["-q", str(effective_quality)])

    if exif:
        cmd.append("-e")
    if keep_dates:
        cmd.append("--keep-dates")

    cmd.extend(["-O", overwrite])
    cmd.extend(["-o", to_cli_path(output_dir, platform_type, binary_path)])
    cmd.extend(to_cli_path(f, platform_type, binary_path) for f in input_files)
    return cmd


def group_files_by_output_dir(
    src_path: str,
    files: list[str],
    dst_folder: str,
    recursive: bool,
) -> list[tuple[str, list[str]]]:
    """按目标输出目录分组待压缩文件；递归目录模式保留相对子目录结构。"""
    if not recursive or os.path.isfile(src_path):
        return [(dst_folder, files)]

    groups: dict[str, list[str]] = defaultdict(list)
    for file_path in files:
        rel_dir = os.path.relpath(os.path.dirname(file_path), src_path)
        target_dir = (
            dst_folder if rel_dir == "." else os.path.join(dst_folder, rel_dir)
        )
        groups[target_dir].append(file_path)

    return sorted(groups.items(), key=lambda item: item[0])


def parse_args():
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="调用 Caesium CLI (caesiumclt) 原格式压缩图片，支持跨平台"
    )
    parser.add_argument(
        "--source",
        "-s",
        help="源图片文件或文件夹路径（必填）",
    )
    parser.add_argument(
        "--output",
        "-o",
        help="输出文件夹路径（可选，默认输出到下载目录 Img_compressed）",
    )
    parser.add_argument(
        "--quality",
        "-q",
        type=int,
        help=f"有损压缩质量 [0-100]（默认：{DEFAULT_QUALITY}，与 --lossless/--max-size 互斥）",
    )
    parser.add_argument(
        "--lossless",
        action="store_true",
        help="使用无损压缩（注意：caesiumclt 不支持 GIF 无损压缩）",
    )
    parser.add_argument(
        "--max-size",
        help="目标最大文件体积，如 500KB、1MB（与 --quality/--lossless 互斥）",
    )
    parser.add_argument(
        "--exif",
        "-e",
        action="store_true",
        help="保留 EXIF 元数据",
    )
    parser.add_argument(
        "--keep-dates",
        action="store_true",
        help="保留原始文件时间戳",
    )
    parser.add_argument(
        "--recursive",
        "-R",
        action="store_true",
        help="源路径为文件夹时递归扫描子目录并保留目录结构",
    )
    parser.add_argument(
        "--overwrite",
        "-O",
        choices=["all", "never", "bigger"],
        default="all",
        help="输出目录已有同名文件时的覆盖策略（默认：all）",
    )
    parser.add_argument(
        "--dry-run",
        "-d",
        action="store_true",
        help="演练模式：只打印计划执行的命令与文件数，不创建目录或写入文件",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    mode_count = (
        int(args.quality is not None)
        + int(args.lossless)
        + int(args.max_size is not None)
    )
    if mode_count > 1:
        print("错误：--quality、--lossless 与 --max-size 只能三选一")
        sys.exit(1)

    if args.quality is not None and not (0 <= args.quality <= 100):
        print(f"错误：--quality 必须在 0 到 100 之间，当前值: {args.quality}")
        sys.exit(1)

    platform_type = get_platform()
    src_raw = get_param_value(args, "source", prompt_text="源图片文件或文件夹路径")
    if not src_raw or not str(src_raw).strip():
        print("错误：未提供源路径")
        sys.exit(1)

    default_downloads = (
        PATH_DOWNLOADS_FROM_WIN if platform_type == "wsl" else PATH_DOWNLOADS
    )
    default_output = os.path.join(default_downloads, "Img_compressed")
    dst_raw = get_param_value(args, "output", script_default=default_output)

    src_path = normalize_input_path(str(src_raw), platform_type)
    dst_folder = normalize_input_path(str(dst_raw), platform_type)

    if not os.path.exists(src_path):
        print(f"错误：源路径不存在: {src_path}")
        sys.exit(1)

    files = get_source_files(
        src_path,
        allowed_extensions=SUPPORTED_EXTENSIONS,
        recursive=args.recursive,
    )
    if not files:
        if os.path.isfile(src_path):
            print(
                f"错误：不支持的图片格式: {src_path}（支持: {', '.join(SUPPORTED_EXTENSIONS)}）"
            )
            sys.exit(1)
        print(f"未在目录中找到支持的图片文件: {src_path}")
        sys.exit(0)

    if args.lossless and any(f.lower().endswith(".gif") for f in files):
        print("警告：caesiumclt 不支持 GIF 无损压缩，GIF 文件可能跳过或失败。")

    try:
        binary_path = find_caesiumclt(platform_type)
    except FileNotFoundError as exc:
        print(f"错误：{exc}")
        sys.exit(1)

    batches = group_files_by_output_dir(src_path, files, dst_folder, args.recursive)

    for target_dir, batch_files in batches:
        try:
            cmd = build_caesium_cmd(
                binary_path=binary_path,
                input_files=batch_files,
                output_dir=target_dir,
                platform_type=platform_type,
                quality=args.quality,
                lossless=args.lossless,
                max_size=args.max_size,
                exif=args.exif,
                keep_dates=args.keep_dates,
                overwrite=args.overwrite,
            )
        except RuntimeError as exc:
            print(f"错误：{exc}")
            sys.exit(1)

        if args.dry_run:
            print(f"[演练] 待压缩文件数: {len(batch_files)} -> 输出目录: {target_dir}")
            print(f"[演练] 命令: {subprocess.list2cmdline(cmd)}")
            continue

        os.makedirs(target_dir, exist_ok=True)
        # WSL 调用 Windows .exe 时必须关闭 stdin，避免互操作层阻塞等待标准输入。
        result = subprocess.run(cmd, stdin=subprocess.DEVNULL, check=False)
        if result.returncode != 0:
            print(f"错误：caesiumclt 执行失败（退出码: {result.returncode}）")
            sys.exit(result.returncode)


if __name__ == "__main__":
    main()
