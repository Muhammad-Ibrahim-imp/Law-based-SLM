"""Compile the local, non-repealed NY/federal corpus into an Android SQLite snapshot."""
import collections, hashlib, json, math, re, sqlite3
from pathlib import Path
from urllib.parse import urlparse

file=Path("android/out/models/law.db")
hosts={"www.nysenate.gov","uscode.house.gov","www.uscourts.gov","www.nycourts.gov","www.govinfo.gov","www.supremecourt.gov"}
db=sqlite3.connect(file)
db.executescript("""
DROP TABLE IF EXISTS docs;
DROP TABLE IF EXISTS postings;
CREATE TABLE docs(id INTEGER PRIMARY KEY,domain TEXT,state TEXT,citation TEXT,url TEXT,body TEXT,hash TEXT,status TEXT,snapshot TEXT);
CREATE TABLE postings(term TEXT,doc INTEGER,score REAL,PRIMARY KEY(term,doc)) WITHOUT ROWID;
""")
index=collections.defaultdict(list)
for line in Path("data/legal_corpus/chunks.jsonl").open(encoding="utf8"):
    d=json.loads(line)
    if d["status"] not in ("unknown","good_law") or d["state"] not in ("NY","federal"):continue
    if urlparse(d["source_url"]).hostname not in hosts:continue
    assert hashlib.sha256(d["text"].encode()).hexdigest()==d["content_hash"]
    row=db.execute("INSERT INTO docs VALUES(NULL,?,?,?,?,?,?,?,?)",tuple(d[k] for k in
        ("domain","state","citation","source_url","text","content_hash","status"))+(d["retrieved_at"][:10],)).lastrowid
    words=re.findall("[a-z0-9]+",d["text"].lower())
    # Prioritize headings and explicit section numbers over incidental mentions.
    title=set(words[:9])
    counts=collections.Counter(words+re.findall("[a-z0-9]+",d["citation"].lower())*4)
    if "degree" in title:counts["degrees"]+=1
    if "grounds" in words:counts["ground"]+=1
    if "ground" in words:counts["grounds"]+=1
    for term,count in counts.items():
        if len(term)>1:index[term].append((row,count*2.2/(count+1.2*(.25+.75*len(words)/350))+(3 if term in title else 0)))
for term,rows in index.items():
    idf=math.log(1+(row-len(rows)+.5)/(len(rows)+.5))
    if idf>.8:db.executemany("INSERT INTO postings VALUES(?,?,?)",[(term,i,s*idf) for i,s in rows])
db.commit()
print(row,db.execute("PRAGMA integrity_check").fetchone())
db.close()
