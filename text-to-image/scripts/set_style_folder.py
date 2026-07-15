"""
查看 / 管理风格参考文件夹
用法: python set_style_folder.py [list|add <path>|clear]
"""

import sys
import shutil
from pathlib import Path

SKILL_DIR = Path(__file__).parent.parent
STYLE_FOLDER = SKILL_DIR / "assets" / "style_folder"


def ensure_folder():
    STYLE_FOLDER.mkdir(parents=True, exist_ok=True)


def list_images():
    """列出当前风格参考图"""
    ensure_folder()
    images = sorted([
        f for f in STYLE_FOLDER.iterdir()
        if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
    ])

    if not images:
        print("风格文件夹为空，请放入 JPG/PNG/WEBP 图片。")
        print(f"路径: {STYLE_FOLDER}")
        return

    print(f"当前风格参考图（共 {len(images)} 张）：")
    print(f"路径: {STYLE_FOLDER}\n")
    for i, img in enumerate(images, 1):
        size_kb = img.stat().st_size // 1024
        print(f"  [{i}] {img.name}  ({size_kb} KB)")


def add_image(src_path: str):
    """从指定路径复制图片到风格文件夹"""
    ensure_folder()
    src = Path(src_path)

    if not src.exists():
        print(f"ERROR: 文件不存在: {src_path}")
        return

    supported_exts = (".jpg", ".jpeg", ".png", ".webp")
    if src.suffix.lower() not in supported_exts:
        print(f"ERROR: 仅支持格式: {', '.join(supported_exts)}")
        return

    dest = STYLE_FOLDER / src.name
    shutil.copy2(src, dest)
    print(f"已添加: {src.name} → {STYLE_FOLDER}")


def clear_folder():
    """清空风格文件夹"""
    ensure_folder()
    for f in STYLE_FOLDER.iterdir():
        if f.is_file():
            f.unlink()
    print("风格文件夹已清空。")


def main():
    if len(sys.argv) < 2:
        list_images()
        return

    cmd = sys.argv[1].lower()

    if cmd == "list":
        list_images()
    elif cmd == "add" and len(sys.argv) >= 3:
        add_image(sys.argv[2])
    elif cmd == "clear":
        confirm = input("确认清空风格文件夹？输入 y 确认: ")
        if confirm.strip().lower() == "y":
            clear_folder()
        else:
            print("已取消。")
    else:
        print("用法:")
        print("  python set_style_folder.py list          # 查看当前风格图")
        print("  python set_style_folder.py add <path>    # 添加图片到风格文件夹")
        print("  python set_style_folder.py clear         # 清空风格文件夹")


if __name__ == "__main__":
    main()
