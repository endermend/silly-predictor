"""Extracts team's codes from zip_archive."""
import logging
import re
from collections.abc import Callable
from pathlib import Path
from typing import TypeVar
from zipfile import ZipFile, is_zipfile

import pandas as pd

logger = logging.getLogger(__name__)

T = TypeVar("T")


def read_to_pandas(zip_path: Path | str) -> pd.DataFrame:
    """Read zip archive to pandas format.

    Args:
        zip_path: Path to zip archive.

    Returns:
        Pandas dataframe.

    """
    return _read_zip(zip_path, _to_pandas)


def _read_zip[T](zip_path: Path | str, func: Callable[[ZipFile], T]) -> T:
    """Read zip archive to specified format.

    Args:
        zip_path: Path to zip archive.
        func: The function over zip archive

    Returns:
        Results of func over zip.

    Raises:
        FileNotFoundError: If file not found or it's not the zip archive.

    """
    if not is_zipfile(zip_path):
        logger.error("File %s was not found", zip_path)
        raise FileNotFoundError
    with ZipFile(zip_path, mode="r") as archive:
        return func(archive)


def _to_pandas(archive: ZipFile) -> pd.DataFrame:
    """Read zip archive to pandas format.

    Args:
        archive: Zip file.

    Returns:
        Pandas dataframe.

    """
    files = [x for x in archive.namelist() if not x.endswith("/")]
    df = pd.DataFrame(
        [
            r.groups()
            for file in files
            if (
                r := re.match(r"([^-]+)-([^/]+)/([^-]+)-([^-]+)-([^-]+)-([^-]+)", file)
            ) is not None
        ],
        columns=[
            "team_name", "team_code", "task", "subm_code", "subm_lang", "subm_res",
        ],
    )
    df["plain_code"] = [archive.read(file) for file in files]
    return df
