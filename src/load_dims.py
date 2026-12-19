import calendar
from datetime import date, timedelta

import pandas as pd
from sqlalchemy import text

from db import csv_path, get_engine

AZ_MONTHS = ["Yanvar", "Fevral", "Mart", "Aprel", "May", "İyun", "İyul", "Avqust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr"]
engine = get_engine()
events = pd.read_csv(csv_path("events"), parse_dates=["event_date"])
items = pd.read_csv(csv_path("items"))

# dim_date: datanın ilk ayının 1-dən son ayının sonuna qədər
first = events["event_date"].min().date().replace(day=1)
last_d = events["event_date"].max().date()
last = last_d.replace(day=calendar.monthrange(last_d.year, last_d.month)[1])
days = [first + timedelta(d) for d in range((last - first).days + 1)]
date_rows = [dict(k=int(d.strftime("%Y%m%d")), d=d, y=d.year, q=(d.month - 1) // 3 + 1, m=d.month, mn=AZ_MONTHS[d.month - 1],
                  dd=d.day, dow=d.isoweekday(), we=d.isoweekday() >= 6) for d in days]
branches = sorted(events["branch"].unique())

with engine.begin() as conn:
    conn.execute(text("INSERT INTO dim_date VALUES (:k, :d, :y, :q, :m, :mn, :dd, :dow, :we)"), date_rows)
    conn.execute(text("INSERT INTO dim_branch (branch_name) VALUES (:b)"), [{"b": b} for b in branches])
    conn.execute(text("INSERT INTO dim_item (item_id, title, category, price) VALUES (:i, :t, :c, :p)"),
                 [dict(i=int(r.item_id), t=r.title, c=r.category, p=float(r.price)) for r in items.itertuples()])
    for t in ("dim_date", "dim_branch", "dim_item"):
        print(t, conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar())
print(f"dim_date aralığı: {first} .. {last}")
