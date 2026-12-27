#!/usr/bin/env python3
"""Preview or sort loose files into category folders beside them."""

import argparse
import os
import shutil
from pathlib import Path

GROUPS = {
    "Documents": ".pdf .doc .docx .txt .xlsx .xls .csv .ppt .pptx .rtf .md",
    "Images": ".jpg .jpeg .png .gif .svg .webp .heic .bmp .tiff",
    "Videos": ".mp4 .mov .avi .mkv .webm .m4v",
    "Archives": ".zip .rar .7z .tar .gz .bz2 .xz",
    "Code": ".py .cpp .c .h .java .js .ts .html .css .sql .sh .ipynb",
}
CATEGORY = {ext: group for group, extensions in GROUPS.items()
            for ext in extensions.split()}
OUTPUTS = {name.lower() for name in GROUPS} | {"other"}
# Finder displays these directories as single apps, downloads or documents.
BUNDLES = {".app", ".download", ".pages", ".numbers", ".key", ".photoslibrary",
           ".bundle", ".framework", ".pkg", ".rtfd"}
SCRIPT = Path(__file__).resolve()


def relocate(source, apply):
    group = CATEGORY.get(source.suffix.lower(), "Other")
    folder = source.parent / group
    if folder.is_symlink():
        raise OSError(f"Refusing linked destination {folder}")
    if folder.exists() and not folder.is_dir():
        raise FileExistsError(f"{folder} is already a file")
    if apply:
        folder.mkdir(exist_ok=True)

    # Reserve a fresh name exclusively so existing files keep their contents.
    target = folder / source.name
    number = 1
    while True:
        try:
            if apply:
                target.touch(exist_ok=False)
            elif os.path.lexists(target):
                raise FileExistsError
            break
        except FileExistsError:
            target = folder / f"{source.stem} ({number}){source.suffix}"
            number += 1

    if apply:
        try:
            shutil.move(str(source), str(target))
        except OSError:
            # Remove only an empty reservation if the move failed.
            if source.exists() and target.is_file() and target.stat().st_size == 0:
                target.unlink()
            raise
    return target


def organize(root, apply=False, recursive=False):
    root = Path(root)
    location = root.resolve()
    if root.is_symlink() or any(p.suffix.lower() in BUNDLES
                                for p in (location, *location.parents)):
        print(f"ERROR  Refusing linked folder or package | {root}")
        return 0, 0, 1
    pending = [root]
    count = skipped = errors = 0
    while pending:
        folder = pending.pop()
        try:
            # Snapshot entries before creating any new directories.
            with os.scandir(folder) as entries:
                items = sorted(entries, key=lambda item: item.name)
        except OSError as error:
            print(f"ERROR  {folder} | {error}")
            errors += 1
            continue

        for entry in items:
            path = Path(entry.path)
            try:
                if entry.is_symlink() or entry.name.startswith("."):
                    skipped += 1
                    continue
                if entry.is_dir(follow_symlinks=False):
                    if path.suffix.lower() in BUNDLES:
                        skipped += 1
                    elif recursive and entry.name.lower() not in OUTPUTS and not path.is_mount():
                        pending.append(path)
                    continue
                if (entry.name.lower() in OUTPUTS or not entry.is_file(follow_symlinks=False) or path.resolve() == SCRIPT
                        or path.suffix.lower() in {".part", ".crdownload", ".download", ".tmp"}):
                    skipped += 1
                    continue
                target = relocate(path, apply)
                count += 1
                print("MOVED" if apply else "PLAN ", path, "->", target)
            except OSError as error:
                # Permission errors or blocked destinations should not stop other files.
                errors += 1
                print(f"ERROR  {path} | {error}")

    label = "Files moved" if apply else "Planned moves"
    print(f"\n{label} {count}  |  Skipped entries {skipped}  |  Errors {errors}")
    return count, skipped, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Directory to organize")
    parser.add_argument("--apply", action="store_true", help="Move files after previewing separately")
    parser.add_argument("--recursive", action="store_true", help="Sort subfolders in place too")
    args = parser.parse_args()
    selected = args.folder.expanduser()
    if selected.is_symlink():
        parser.error("Choose a folder directly instead of a symbolic link.")
    root = selected.resolve()
    if not root.is_dir() or root in (Path.home().resolve(), Path(root.anchor)):
        parser.error("Choose an existing folder below the filesystem root or home directory.")
    if not args.apply:
        print("PREVIEW | No files will be moved.")
    _, _, errors = organize(root, args.apply, args.recursive)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
