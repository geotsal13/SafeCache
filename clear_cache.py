import os
import platform
import shutil
import tempfile
from pathlib import Path

def get_size(path: Path) -> int:
    total = 0
    if path.is_file():
        return path.stat().st_size
    for dirpath, _, filenames in os.walk(path):
        for f in filenames:
            fp = Path(dirpath) / f
            if not fp.is_symlink():
                try:
                    total += fp.stat().st_size
                except OSError:
                    pass
    return total

def clear_directory(target: Path) -> int:
    freed_bytes = 0
    if not target.exists():
        return 0

    for item in target.iterdir():
        try:
            item_size = get_size(item)
            if item.is_file() or item.is_symlink():
                item.unlink()
            elif item.is_dir():
                shutil.rmtree(item)
            freed_bytes += item_size
        except (PermissionError, OSError):
            # Παραλείπει αρχεία που χρησιμοποιούνται ενεργά από το σύστημα
            continue
    return freed_bytes

def main():
    system = platform.system()
    targets = [Path(tempfile.gettempdir())]

    if system == "Windows":
        local_app_data = os.getenv("LOCALAPPDATA")
        if local_app_data:
            targets.append(Path(local_app_data) / "Temp")
    elif system == "Darwin":  # macOS
        targets.append(Path.home() / "Library" / "Caches")
    elif system == "Linux":
        targets.append(Path.home() / ".cache")

    # Αφαίρεση διπλότυπων διαδρομών
    unique_targets = list(dict.fromkeys(targets))

    print(f"Detected OS: {system}")
    total_freed = 0

    for path in unique_targets:
        print(f"Cleaning: {path} ...")
        freed = clear_directory(path)
        total_freed += freed

    mb_freed = total_freed / (1024 * 1024)
    print(f"\nDone! Freed approximately {mb_freed:.2f} MB of cache/temp files.")

if __name__ == "__main__":
    main()
