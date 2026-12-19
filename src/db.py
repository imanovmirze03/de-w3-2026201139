import glob
import sys

from sqlalchemy import create_engine


def student_id():
    if len(sys.argv) < 2:
        sys.exit("İstifadə: python src/<skript>.py <ID>")
    return int(sys.argv[1])


def get_engine():
    return create_engine(f"duckdb:///warehouse_{student_id()}.duckdb")


def csv_path(kind):
    files = glob.glob(f"*_{kind}_{student_id()}.csv")
    if len(files) != 1:
        sys.exit(f"{kind} CSV faylı tapılmadı: əvvəlcə python gen_w3.py {student_id()} işlədin")
    return files[0]
