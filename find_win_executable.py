import os
import shutil
import winreg
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger("find-win-executable")

def find_win_executable(name: str) -> Optional[Path]:
    exe_name = f"{name.lower()}.exe"

    logger.debug(f"Looking for {exe_name} ...")

    def check_registry_paths():
        exe_name = f"{name.lower()}.exe"
        results = set()

        # Collect all relevant MuiCache registry locations
        registry_paths = [
            (winreg.HKEY_CLASSES_ROOT, r"Local Settings\Software\Microsoft\Windows\Shell\MuiCache"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\Shell\MuiCache")
        ]

        # Iterate all resolved registry paths
        for hive, subkey in registry_paths:
            logger.debug(f"Searching in: {hive, subkey}")
            try:
                key = winreg.OpenKey(hive, subkey)
                for i in range(winreg.QueryInfoKey(key)[1]):
                    try:
                        value_name, _, _ = winreg.EnumValue(key, i)
                        if exe_name in value_name.lower():
                            path = Path(value_name).parent / exe_name
                            if path.is_file():
                                results.add(path)
                    except (OSError, PermissionError):
                        continue
            except (FileNotFoundError, PermissionError) as e:
                logger.debug(f"{type(e)} for {(hive, subkey)}")
                continue

        return list(results)



    def search_common_install_locations():
        common_paths = [
            Path("C:/Program Files"),
            Path("C:/Program Files (x86)"),
            Path(os.getenv("LOCALAPPDATA", "")) / "Programs",
            Path(os.getenv("LOCALAPPDATA", "")) / "Microsoft" / "WindowsApps"
        ]
        for base in common_paths:
            if base.exists():
                for dir in base.iterdir():
                    if name.lower() in dir.name.lower() and dir.is_dir():
                        for path in dir.rglob("*.exe"):
                            if path.name.lower() == exe_name:
                                return path
        return None

    def check_shutil():
        found = shutil.which(name)
        if found:
            return Path(found)
        return None

    # Try each method in order
    from_path = check_shutil()
    if from_path:
        logger.debug("Found in Path!")
        return from_path

    from_registry = check_registry_paths()
    if from_registry:
        logger.debug("Found in Registry!")
        return from_registry[0]

    from_fs = search_common_install_locations()
    if from_fs:
        logger.debug("Found on File System!")
        return from_fs

    return None


if __name__ == "__main__":
    print("Run this scipt as standalone only for testing!")
    logging.basicConfig(encoding='utf-8', level=logging.DEBUG)

    tests = ["gimp", "inkscape", "cmd", "magick", "Notepad++"]

    for i in tests:
        print(f"Looking for {i}")
        print(f"Result: {find_win_executable(i)}\n")
