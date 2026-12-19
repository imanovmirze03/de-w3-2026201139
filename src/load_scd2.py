from datetime import date

import pandas as pd
from sqlalchemy import text

from db import csv_path, get_engine

BEGINNING = date(1900, 1, 1)      # ilk versiyanın başlanğıcı
FOREVER = date(9999, 12, 31)      # cari versiyanın sonu

people = pd.read_csv(csv_path("people"))
changes = pd.read_csv(csv_path("changes"), parse_dates=["changed_at"])
raw_n = len(changes)

# eyni şəxsin eyni gündə bir neçə dəyişikliyi: sonuncusu qüvvədə qalır
changes["order"] = range(len(changes))
changes = changes.sort_values(["person_id", "changed_at", "order"])
changes = changes.drop_duplicates(["person_id", "changed_at"], keep="last")
same_day_dropped = raw_n - len(changes)

versions, noop, applied = [], 0, 0
by_person = {pid: g for pid, g in changes.groupby("person_id")}
for r in people.itertuples():
    cur = dict(person_id=int(r.person_id), name=r.name, branch=r.branch, plan=r.plan, valid_from=BEGINNING)
    for c in by_person.get(r.person_id, pd.DataFrame()).itertuples():
        if c.new_branch == cur["branch"] and c.new_plan == cur["plan"]:
            noop += 1                                  # real dəyişiklik yoxdur: yeni versiya açılmır
            continue
        versions.append({**cur, "valid_to": c.changed_at.date(), "is_current": False})
        cur = dict(cur, branch=c.new_branch, plan=c.new_plan, valid_from=c.changed_at.date())
        applied += 1
    versions.append({**cur, "valid_to": FOREVER, "is_current": True})

engine = get_engine()
with engine.begin() as conn:
    conn.execute(text("INSERT INTO dim_person (person_id, name, branch, plan, valid_from, valid_to, is_current) "
                      "VALUES (:person_id, :name, :branch, :plan, :valid_from, :valid_to, :is_current)"), versions)
    n = conn.execute(text("SELECT COUNT(*) FROM dim_person")).scalar()
print(f"changes sətri: {raw_n}; eyni gün təkrarı atıldı: {same_day_dropped}; dəyişməyən (no-op): {noop}; tətbiq olunan: {applied}")
print(f"people: {len(people)} -> dim_person: {n} versiya ({len(people)} + {applied})")
