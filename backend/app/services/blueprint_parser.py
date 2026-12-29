import re

MAX_FILES = 40


def extract_file_list(blueprint: str) -> list[str]:
    """
    Extract file paths under '### FILE_LIST', tolerating code fences and bullet markers.
    """
    file_list: list[str] = []
    capture = False

    for line in blueprint.splitlines():
        stripped = line.strip()

        if not capture:
            capture = stripped.lstrip("#").strip().upper().startswith("FILE_LIST")
            continue

        if not stripped or stripped.startswith("```"):
            continue
        if stripped.startswith("#"):
            break

        path = re.sub(r"^(?:[-*+]\s+|\d+[.)]\s+)", "", stripped).strip("`* ")
        if path and not path.endswith("/") and path not in file_list:
            file_list.append(path)

    return file_list[:MAX_FILES]
