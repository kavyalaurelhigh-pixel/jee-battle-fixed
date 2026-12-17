"""Run: python3 question_count.py to see which chapters have ten questions."""
from app import init_db
from database import transaction

init_db()
with transaction() as c:
    for r in c.execute("""SELECT ch.subject,ch.name,(SELECT COUNT(*) FROM questions q WHERE q.chapter_id=ch.id) AS n
                          FROM chapters ch ORDER BY ch.id""").fetchall():
        print(("OK   " if r["n"]>=10 else "need ")+f'{r["n"]:3d}  {r["subject"]}: {r["name"]}')
