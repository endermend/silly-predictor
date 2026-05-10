"""Start of the program."""
import logging
import shutil
from pathlib import Path

import pandas as pd

from utils.llm_task import review_code
from utils.zip_reader import read_to_pandas

logger = logging.getLogger(name=__name__)


def main() -> None:
    """Start of the program."""
    df = read_to_pandas("data/submissions.zip")
    df[["ai_confidence", "comment"]] = df["plain_code"].map(lambda x: x.decode("utf-8"),
                                                            ).apply(review_code).apply(pd.Series)
    logger.info("\n %s", df.sort_values("ai_confidence", ascending=False))
    df.to_csv("results.csv")


if __name__ == "__main__":
    temp_path = Path("./temp")
    if not temp_path.is_dir():
        temp_path.mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO)
    logging.getLogger("openai").disabled = True
    logging.getLogger("openai._base_client").disabled = True
    logging.getLogger("httpx").disabled = True
    logging.getLogger("httpcore").disabled = True
    shutil.rmtree(temp_path)
    main()
