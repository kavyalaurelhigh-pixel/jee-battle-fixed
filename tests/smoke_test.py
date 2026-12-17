"""End-to-end smoke test. Defaults to a disposable SQLite database.
Optional TEST_DATABASE_URL must point to an EMPTY disposable PostgreSQL database.
Never use a live database for tests.
"""
import os
import re
import sys
import tempfile
from pathlib import Path
from datetime import timedelta

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
with tempfile.TemporaryDirectory() as tmp:
    os.environ["SQLITE_PATH"] = str(Path(tmp)/"test.db")
    os.environ["SECRET_KEY"] = "test-only-not-for-production"
    os.environ.pop("POSTGRES_URL", None)
    os.environ.pop("DATABASE_URL", None)
    os.environ.pop("RENDER", None)
    os.environ.pop("VERCEL", None)
    if os.environ.get("TEST_DATABASE_URL"):
        os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]
    from app import app, clock, FMT
    from database import transaction
    app.config["TESTING"] = True
    a,b,v = (app.test_client() for _ in range(3))
    def get(client,path,expected=200):
        r=client.get(path)
        assert r.status_code==expected,(path,r.status_code,r.get_data(as_text=True)[:200])
        return r
    def post(client,path,data=None,expected=302):
        data=dict(data or {})
        with client.session_transaction() as sess:
            data["_csrf"]=sess["_csrf"]
        r=client.post(path,data=data)
        assert r.status_code==expected,(path,r.status_code,r.get_data(as_text=True)[:200])
        return r
    def account(client,name):
        get(client,"/register")
        post(client,"/register",{"username":name,"password":"Password123"})
        get(client,"/login")
        post(client,"/login",{"username":name,"password":"incorrect"},200)
        post(client,"/login",{"username":name,"password":"Password123"})
        get(client,"/")
    assert get(a,"/health").json=={"status":"ok","questions":1461}
    assert "box-sizing" in get(a,"/assets/style.css").get_data(as_text=True)
    get(a,"/",302)
    account(a,"player_one"); account(b,"player_two"); account(v,"player_three")
    assert a.post("/new/Physics",data={"chapter_id":"1"}).status_code==400
    get(a,"/new")
    for subject in ("Physics","Chemistry","Maths"):
        assert "Challenge" in get(a,"/new/"+subject).get_data(as_text=True)
    get(a,"/new/Bad",404)
    post(a,"/new/Physics",{"chapter_id":"invalid"})
    with transaction() as c:
        cid=c.execute("SELECT id FROM chapters WHERE name=?",("Kinematics",)).fetchone()["id"]
        assert len(c.execute("SELECT id FROM chapters").fetchall())==60
    battle_url=post(a,"/new/Physics",{"chapter_id":cid}).location
    get(a,battle_url)
    get(b,battle_url)
    post(b,battle_url+"/accept")
    get(v,battle_url)
    post(v,battle_url+"/accept")
    path_a=post(a,battle_url+"/play").location
    assert post(a,battle_url+"/play").location==path_a
    path_b=post(b,battle_url+"/play").location
    get(v,path_a,404)
    page_a=get(a,path_a).get_data(as_text=True)
    page_b=get(b,path_b).get_data(as_text=True)
    assert re.findall(r'name="q(\d+)"',page_a)==re.findall(r'name="q(\d+)"',page_b)
    assert len(set(re.findall(r'name="q(\d+)"',page_a)))==10
    with transaction() as c:
        row=c.execute("SELECT * FROM battles WHERE code=?",(battle_url.split("/")[-1],)).fetchone()
        answers={"q"+i:c.execute("SELECT correct FROM questions WHERE id=?",(int(i),)).fetchone()["correct"] for i in row["question_ids"].split(",")}
    post(a,path_a,answers)
    assert "Answers and solutions" not in get(a,battle_url).get_data(as_text=True)
    post(b,path_b,{})
    assert "You won!" in get(a,battle_url).get_data(as_text=True)
    assert "You lost" in get(b,battle_url).get_data(as_text=True)
    assert "Answers and solutions" in get(a,battle_url).get_data(as_text=True)
    get(v,battle_url,403)
    post(a,path_a,answers)
    assert "1216" in get(a,"/leaderboard").get_data(as_text=True)
    with transaction() as c:
        scores=c.execute("SELECT score FROM attempts ORDER BY id").fetchall()
        assert [r["score"] for r in scores]==[10,0]
        assert c.execute("SELECT rating FROM users WHERE username='player_one'").fetchone()["rating"]==1216
    # Exercise expiry and server-side timeout.
    old=post(a,"/new/Physics",{"chapter_id":cid}).location
    get(b,old)
    with transaction(write=True) as c:
        c.execute("UPDATE battles SET expires_at=? WHERE code=?",((clock()-timedelta(seconds=2)).strftime(FMT),old.split("/")[-1]))
    post(b,old+"/accept")
    assert "Expired" in get(a,old).get_data(as_text=True)
    timed=post(a,"/new/Physics",{"chapter_id":cid}).location
    get(a,timed)
    at=post(a,timed+"/play").location
    with transaction(write=True) as c:
        c.execute("UPDATE attempts SET started_at=? WHERE id=?",((clock()-timedelta(minutes=31)).strftime(FMT),int(at.split("/")[-1])))
    post(a,at,answers)
    with transaction() as c:
        row=c.execute("SELECT score,timed_out FROM attempts WHERE id=?",(int(at.split("/")[-1]),)).fetchone()
        assert row["timed_out"]==1 and row["score"]==0
    post(a,"/logout")
    get(a,"/",302)
    print("PASS: 1461 questions / 60 chapters; signup, login, CSS, subjects, battle, accept, identical questions, scoring, Elo, leaderboard, access control, repeat submissions, expiry, timeout, logout.")
