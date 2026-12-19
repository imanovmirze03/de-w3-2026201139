import os

from sqlalchemy import text

from db import get_engine, student_id

path = f"warehouse_{student_id()}.duckdb"
if os.path.exists(path):
    os.remove(path)                       # təmiz başlanğıc

engine = get_engine()
ddl = open("schema.sql", encoding="utf-8").read()
with engine.begin() as conn:
    for stmt in ddl.split(";"):
        lines = [l for l in stmt.splitlines() if not l.strip().startswith("--")]
        if "".join(lines).strip():
            conn.execute(text(stmt))
    tables = conn.execute(text("SELECT table_name FROM information_schema.tables "
                               "WHERE table_schema = 'main' ORDER BY table_name")).scalars().all()
print("Yaradılan cədvəllər:", tables)
