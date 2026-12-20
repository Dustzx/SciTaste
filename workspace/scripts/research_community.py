"""Local, instance-wide public posts. Never read private profiles or project data."""

import base64
import json
import re
import secrets
import sqlite3
import threading
import time
import unicodedata
from contextlib import closing, contextmanager
from hashlib import scrypt, sha256
from io import BytesIO

import island_characters as roles
import research_island as island
import taste_workflow as tw
from taste_profile import DIMENSIONS
from taste_workflow import TasteError

LIFETIME = 7 * 86400
_COST = threading.BoundedSemaphore(2)
_SCHEMA = """
CREATE TABLE IF NOT EXISTS member(
 id INTEGER PRIMARY KEY, nickname TEXT, canonical TEXT UNIQUE,
 salt BLOB, verifier BLOB, look TEXT);
CREATE TABLE IF NOT EXISTS session(
 digest TEXT PRIMARY KEY, member INTEGER REFERENCES member, expires INTEGER,
 x INTEGER, y INTEGER, seen INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS attempt(name TEXT, at INTEGER);
CREATE TABLE IF NOT EXISTS card(
 id INTEGER PRIMARY KEY AUTOINCREMENT, author INTEGER REFERENCES member,
 dimension TEXT, direction TEXT, rule TEXT, at INTEGER);
CREATE TABLE IF NOT EXISTS reply(
 id INTEGER PRIMARY KEY AUTOINCREMENT, author INTEGER REFERENCES member,
 card INTEGER REFERENCES card ON DELETE CASCADE, message TEXT, at INTEGER);
CREATE TABLE IF NOT EXISTS exhibit(
 card INTEGER PRIMARY KEY REFERENCES card ON DELETE CASCADE,
 title TEXT NOT NULL, output TEXT NOT NULL, image BLOB);
CREATE TABLE IF NOT EXISTS stall(
 owner INTEGER PRIMARY KEY REFERENCES member, slot INTEGER UNIQUE NOT NULL,
 label TEXT NOT NULL, color INTEGER NOT NULL, card INTEGER UNIQUE REFERENCES exhibit ON DELETE CASCADE);
CREATE INDEX IF NOT EXISTS thread ON reply(card,id);
"""


@contextmanager
def database():
    path = tw.STORE / "community"
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        with closing(sqlite3.connect(path / "square.sqlite3", timeout=15)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            if not db.execute(
                "SELECT 1 FROM sqlite_master WHERE name='roster'"
            ).fetchone():
                db.executescript(
                    "BEGIN IMMEDIATE;" + _SCHEMA + roles.SCHEMA + "COMMIT;"
                )
            with db:
                yield db
    except sqlite3.Error as exc:
        raise TasteError(503, "社区暂时不可用，请稍后重试") from exc


def line(value, limit):
    if (
        not isinstance(value, str)
        or not 1 <= len(value.strip()) <= limit
        or any(
            unicodedata.category(c) in ("Cs", "Cf", "Cc") and c != "\n" for c in value
        )
    ):
        raise TasteError(400, f"请填写 1 至 {limit} 字的内容")
    return value.strip()


def outfit(data):
    # palette, hair, skin, glasses, headwear. No user-supplied images/markup.
    if (
        not isinstance(data, list)
        or len(data) != 5
        or not all(type(v) is int and 0 <= v < n for v, n in zip(data, (6, 4, 4, 3, 4)))
    ):
        raise TasteError(400, "请选择有效装扮")
    return json.dumps(data)


def number(data, key):
    v = data.get(key)
    if type(v) is not int or not 1 <= v < 2**53:
        raise TasteError(400, "编号无效")
    return v


def credit(card):
    with database() as db:
        row = db.execute(
            "SELECT card.id, nickname FROM card JOIN member ON author=member.id WHERE card.id=?",
            (number({"id": card}, "id"),),
        ).fetchone()
        if not row:
            raise TasteError(409, "分享已撤回，请重新核对")
        return dict(row)


def auth(db, data, now):
    name = unicodedata.normalize("NFKC", line(data.get("name"), 20))
    if not re.fullmatch(r"[\w-]{2,20}", name):
        raise TasteError(400, "昵称限 2 至 20 个汉字、字母、数字、下划线或短横线")
    key = name.casefold()
    pw = data.get("password")
    if not isinstance(pw, str) or not 10 <= len(pw) <= 128 or not pw.strip():
        raise TasteError(400, "请使用 10 至 128 位密码")
    with db:
        db.execute("DELETE FROM attempt WHERE at<=?", (now - 60,))
        if (
            db.execute("SELECT count(*) FROM attempt WHERE name=?", (key,)).fetchone()[
                0
            ]
            >= 6
            or db.execute("SELECT count(*) FROM attempt").fetchone()[0] >= 40
        ):
            raise TasteError(429, "尝试过多，请一分钟后再试")
        db.execute("INSERT INTO attempt VALUES(?,?)", (key, now))
    member = db.execute("SELECT * FROM member WHERE canonical=?", (key,)).fetchone()
    register = data["action"] == "register"
    salt = secrets.token_bytes(16) if register or not member else member["salt"]
    with _COST:
        verifier = scrypt(
            pw.encode(), salt=salt, n=2**15, r=8, p=3, maxmem=64 * 1024 * 1024
        )
    if register:
        try:
            uid = db.execute(
                "INSERT INTO member(nickname,canonical,salt,verifier,look) VALUES(?,?,?,?,?)",
                (name, key, salt, verifier, outfit(data.get("look"))),
            ).lastrowid
        except sqlite3.IntegrityError:
            raise TasteError(409, "昵称已被使用，请换一个或登录")
    elif member and secrets.compare_digest(member["verifier"], verifier):
        uid = member["id"]
    else:
        raise TasteError(401, "昵称或密码不正确")
    db.execute("DELETE FROM attempt WHERE name=?", (key,))
    return uid


# A session never needs durable coordinates or chat bubbles.
_VISITORS = {}
_VISITOR_LOCK = threading.Lock()


def presence(token, now, action=None, data=None):
    with _VISITOR_LOCK:
        for t, player in list(_VISITORS.items()):
            if player["at"] <= now - 35 or (
                t == token and action in ("leave", "logout", "register", "login")
            ):
                del _VISITORS[t]
        if action == "visit":
            x, y = data.get("x"), data.get("y")
            room = roles.location(data)
            prev = _VISITORS.get(token, {})
            saying = line(data.get("saying"), 36) if data.get("saying") else ""
            if prev.get("room") != room:
                prev = {}
            spoken = now if saying else prev.get("spoken", 0)
            _VISITORS[token] = {
                "at": now,
                "room": room,
                "x": x,
                "y": y,
                "spoken": spoken,
                "saying": saying or prev.get("saying", ""),
            }
        return dict(_VISITORS)


def picture(value):
    if not value:
        return None
    from PIL import Image, ImageOps

    try:
        if not isinstance(value, str) or len(value) > 1350000:
            raise ValueError
        raw = base64.b64decode(value, validate=True)
        with Image.open(BytesIO(raw), formats=["PNG", "JPEG", "WEBP"]) as im:
            if (
                im.width * im.height > 8000000
                or max(im.size) > 4096
                or getattr(im, "is_animated", False)
            ):
                raise ValueError
            im.thumbnail((1480, 1480))
            rgba = ImageOps.exif_transpose(im).convert("RGBA")
            fresh = Image.new("RGB", rgba.size, "white")
            fresh.paste(rgba, mask=rgba.getchannel("A"))
            blob = BytesIO()
            fresh.save(blob, "WEBP", quality=90)
            return blob.getvalue()
    except (ValueError, TypeError, OSError, Image.DecompressionBombError) as exc:
        raise TasteError(
            400, "请使用不超过 1 MB、800 万像素的静态 PNG、JPEG 或 WebP 图片"
        ) from exc


def artwork(card):
    with database() as db:
        row = db.execute(
            "SELECT image FROM exhibit WHERE card=?", (number({"id": card}, "id"),)
        ).fetchone()
        if not row or not row[0]:
            raise TasteError(404, "图片已撤下或不存在")
        return row[0]


def place(db, uid, card, stand):
    if not isinstance(stand, dict):
        raise TasteError(400, "请先选择摊位")
    slot, color = stand.get("slot"), stand.get("color")
    label = line(stand.get("label"), 12)
    if (
        type(color) is not int
        or color not in range(6)
        or type(slot) is not int
        or slot not in range(len(island.world()["spots"]))
    ):
        raise TasteError(400, "请选择有效的摊位与颜色")
    if not db.execute(
        "SELECT 1 FROM exhibit JOIN card ON exhibit.card=card.id WHERE card.id=? AND author=?",
        (card, uid),
    ).fetchone():
        raise TasteError(403, "只能展出自己公开的作品")
    try:
        db.execute(
            """INSERT INTO stall VALUES(?,?,?,?,?)
            ON CONFLICT(owner) DO UPDATE SET slot=excluded.slot,label=excluded.label,color=excluded.color,card=excluded.card""",
            (uid, slot, label, color, card),
        )
    except sqlite3.IntegrityError as exc:
        raise TasteError(409, "此摊位已有主人，请另选位置") from exc


def snapshot(db, uid, token, now, page):
    def person(row):
        return {
            "id": row["id"],
            "name": row["nickname"],
            "look": json.loads(row["look"]),
        }

    live = presence(token, now)
    me = None
    if uid:
        me = person(db.execute("SELECT * FROM member WHERE id=?", (uid,)).fetchone())
        me["here"] = token in live
        me.update(roles.roster(db, uid))
    players = {}
    if live:
        marks = ",".join("?" for _ in live)
        rows = db.execute(
            """SELECT id,nickname,look,digest FROM session JOIN member ON member=id
          WHERE expires>? AND id!=? AND digest IN ("""
            + marks
            + ")",
            (now, uid or 0, *live),
        )
        for row in rows:
            p = live[row["digest"]]
            players[row["id"]] = dict(
                **person(row),
                room=p["room"],
                x=p["x"],
                y=p["y"],
                saying=p["saying"] if p["spoken"] > now - 12 else "",
            )
    stands = [
        {
            "slot": r["slot"],
            "label": r["label"],
            "color": r["color"],
            "card": r["card"],
            "author": person(r),
            "dimension": r["dimension"],
        }
        for r in db.execute("""SELECT m.id,m.nickname,m.look,s.slot,s.label,s.color,s.card,c.dimension
             FROM stall s JOIN member m ON m.id=s.owner JOIN card c ON c.id=s.card ORDER BY s.slot""")
    ]
    result = []
    size = 40
    total = db.execute("SELECT count(*) FROM card").fetchone()[0]
    pages = max(1, (total + size - 1) // size)
    page = min(page, pages)
    for row in db.execute(
        """SELECT c.id card_id,c.dimension,c.direction,c.rule,c.at,m.id,m.nickname,m.look
                          FROM card c JOIN member m ON m.id=c.author ORDER BY c.id DESC LIMIT ? OFFSET ?""",
        (size, (page - 1) * size),
    ):
        comments = [
            {
                "id": r["rid"],
                "author": person(r),
                "message": r["message"],
                "at": r["at"],
            }
            for r in db.execute(
                """SELECT r.id rid,r.message,r.at,m.id,m.nickname,m.look FROM reply r
                    JOIN member m ON m.id=r.author WHERE card=? ORDER BY r.id""",
                (row["card_id"],),
            )
        ]
        item = db.execute(
            "SELECT title,output,image IS NOT NULL has_image FROM exhibit WHERE card=?",
            (row["card_id"],),
        ).fetchone()
        result.append(
            {
                "work": dict(item) if item else None,
                "id": row["card_id"],
                "author": person(row),
                "dimension": row["dimension"],
                "direction": row["direction"],
                "rule": row["rule"],
                "at": row["at"],
                "replies": comments,
            }
        )
    return {
        "me": me,
        "people": list(players.values()),
        "cards": result,
        "world": island.world(),
        "stalls": stands,
        "dimensions": DIMENSIONS,
        "page": page,
        "pages": pages,
    }


def request(cookie, data=None, page=1, focus=0):
    """Return a public projection plus an optional new, or cleared, session."""
    if type(page) is not int or not 1 <= page < 2**53:
        raise TasteError(400, "页码无效")
    now = int(time.time())
    token = sha256(cookie.encode()).hexdigest()
    change = None
    with database() as db:
        action = None if data is None else data.get("action")
        if action in ("register", "login"):
            uid = auth(db, data, now)
            if action == "register":
                db.execute("INSERT INTO roster VALUES(?,?,'original')", (uid, uid))
            presence(token, now, action)
            db.execute("DELETE FROM session WHERE expires<=? OR digest=?", (now, token))
            change = secrets.token_urlsafe(32)
            token = sha256(change.encode()).hexdigest()
            db.execute(
                "INSERT INTO session(digest,member,expires) VALUES(?,?,?)",
                (token, uid, now + LIFETIME),
            )
        else:
            db.execute(
                "BEGIN IMMEDIATE"
                if data is not None and action not in ("leave", "visit")
                else "BEGIN"
            )
            row = db.execute(
                "SELECT member FROM session WHERE digest=? AND expires>?", (token, now)
            ).fetchone()
            uid = row["member"] if row else None
            if data is not None:
                if not uid or data.get("actor") != uid:
                    raise TasteError(401, "社区身份已变化，请刷新后重新登录")
                if action == "logout":
                    db.execute("DELETE FROM session WHERE digest=?", (token,))
                    presence(token, now, "logout")
                    change = ""
                    uid = None
                elif action in ("role-create", "role-switch", "role-local"):
                    if action == "role-create":
                        target = roles.add(
                            db,
                            roles.owner(db, uid),
                            data.get("name"),
                            outfit(data.get("look")),
                        )
                    elif action == "role-local":
                        target = roles.adopt_local(
                            db, uid, data, outfit(data.get("look"))
                        )
                    else:
                        target = roles.pick(db, uid, data.get("role"))
                    db.execute(
                        "UPDATE session SET member=? WHERE digest=?", (target, token)
                    )
                    uid = target
                    presence(token, now, "leave")
                elif action == "stamp":
                    roles.stamp(db, uid, data)
                elif action == "outfit":
                    db.execute(
                        "UPDATE member SET look=? WHERE id=?",
                        (outfit(data.get("look")), uid),
                    )
                elif action in ("leave", "visit"):
                    presence(token, now, action, data)
                elif action == "place":
                    place(db, uid, number(data, "card"), data.get("stall"))
                elif action == "pack":
                    db.execute("DELETE FROM stall WHERE owner=?", (uid,))
                elif action == "post":
                    dim, direction = data.get("dimension"), data.get("direction")
                    if dim not in DIMENSIONS or direction not in ("keep", "avoid"):
                        raise TasteError(400, "请核对维度和方向")
                    cur = db.execute(
                        "INSERT INTO card(author,dimension,direction,rule,at) VALUES(?,?,?,?,?)",
                        (uid, dim, direction, line(data.get("rule"), 400), now),
                    )
                    if "work" in data:
                        art = data["work"]
                        if not isinstance(art, dict):
                            raise TasteError(400, "请填入展品")
                        db.execute(
                            "INSERT INTO exhibit VALUES(?,?,?,?)",
                            (
                                cur.lastrowid,
                                line(art.get("title"), 60),
                                line(art.get("output"), 1200),
                                picture(art.get("image")),
                            ),
                        )
                        place(db, uid, cur.lastrowid, data.get("stall"))
                elif action == "reply":
                    card = number(data, "card")
                    if not db.execute(
                        "SELECT 1 FROM card WHERE id=?", (card,)
                    ).fetchone():
                        raise TasteError(404, "分享已撤回")
                    if (
                        db.execute(
                            "SELECT count(*) FROM reply WHERE card=?", (card,)
                        ).fetchone()[0]
                        >= 60
                    ):
                        raise TasteError(409, "这条讨论已满，请另开分享")
                    db.execute(
                        "INSERT INTO reply(author,card,message,at) VALUES(?,?,?,?)",
                        (uid, card, line(data.get("message"), 240), now),
                    )
                elif action in ("remove", "unreply"):
                    sql = (
                        "DELETE FROM card WHERE id=? AND author=?"
                        if action == "remove"
                        else "DELETE FROM reply WHERE id=? AND author=?"
                    )
                    if not db.execute(sql, (number(data, "id"), uid)).rowcount:
                        raise TasteError(403, "只能撤回自己仍在公开的内容")
                else:
                    raise TasteError(400, "不支持的操作")
        if focus:
            number({"id": focus}, "id")
            page = (
                1
                + db.execute(
                    "SELECT count(*) FROM card WHERE id>?", (focus,)
                ).fetchone()[0]
                // 40
            )
        return snapshot(db, uid, token, now, 1 if action == "post" else page), change
