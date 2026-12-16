"""Smoke checks against the SQL and local assets used by the Android app."""
import re, sqlite3, json, hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
db=sqlite3.connect((root/"out/models/law.db").as_uri()+"?mode=ro",uri=True)
code=(root/"src/LegalIndex.java").read_text()
query=code.split('String sql=')[1].split(';')[0]
query=re.sub(r'String.join\(.*?\)\)', '"TERMS"',query)
sql=''.join(re.findall('"([^"]*)"',query))
for role,terms,primary,expected in [
    ("family",["joint","custody"],"N.Y. Dom. Rel. Law \xa7 240","240"),
    ("family",["grounds","divorce"],"N.Y. Dom. Rel. Law \xa7 170","170"),
    ("criminal",["degrees","burglary"],"","140.20"),
    ("criminal",["bail"],"N.Y. Crim. Proc. Law \xa7 520.10","520.10"),
    ("family",["pizza"],"",None)]:
    rows=db.execute(sql.replace("TERMS",",".join("?" for _ in terms)),terms+[role,primary]).fetchall()
    print(terms,ascii([r[0] for r in rows[:2]]))
    assert (rows and rows[0][0].endswith(expected)) if expected else not rows
assert db.execute("SELECT COUNT(*) FROM docs WHERE status='repealed' OR state NOT IN ('NY','federal')").fetchone()==(0,)
for body,digest in db.execute("SELECT body,hash FROM docs"):
    assert hashlib.sha256(body.encode()).hexdigest()==digest
print("All bundled passage hashes verified.")
