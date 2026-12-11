from pathlib import Path

import relate


def open_db(path: str | Path, read_only: bool = False):
    return relate.connect(str(path), read_only=read_only)
