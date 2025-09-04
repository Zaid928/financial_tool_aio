import os
import datetime
import pandas as pd

HISTORY_DIR = "history"

def ensure_history_dir():
    os.makedirs(HISTORY_DIR, exist_ok=True)

def timestamp(fmt="%Y%m%d_%H%M%S"):
    return datetime.datetime.now().strftime(fmt)

def timestamped_filename(base: str, ext: str = ".txt"):
    base = base.replace(ext, "")
    return f"{base}_{timestamp()}{ext}"

def save_text(lines, filename_base):
    ensure_history_dir()
    path = os.path.join(HISTORY_DIR, timestamped_filename(filename_base))
    with open(path, "w", encoding="utf-8") as f:
        if isinstance(lines, (list, tuple)):
            for ln in lines:
                f.write(str(ln) + "\n")
        else:
            f.write(str(lines))
    return path

def save_dataframe_csv(df: pd.DataFrame, filename_base: str):
    ensure_history_dir()
    path = os.path.join(HISTORY_DIR, timestamped_filename(filename_base, ".csv"))
    df.to_csv(path, index=False, encoding="utf-8")
    return path

def money(x: float) -> str:
    return f"${x:,.2f}"
