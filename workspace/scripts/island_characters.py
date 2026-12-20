"""An authenticated account owns a roster. Public content belongs to a single character."""

import json
import re
import unicodedata

from taste_workflow import TasteError

SCHEMA = """
CREATE TABLE IF NOT EXISTS roster(
 character INTEGER PRIMARY KEY REFERENCES member,
 account INTEGER NOT NULL REFERENCES member,
 origin TEXT, UNIQUE(account,origin));
CREATE TABLE IF NOT EXISTS passport(
 character INTEGER REFERENCES member, room INTEGER NOT NULL,
 PRIMARY KEY(character,room));
CREATE TABLE IF NOT EXISTS local_demo(
 account INTEGER PRIMARY KEY REFERENCES member, imported INTEGER NOT NULL DEFAULT 0);
INSERT OR IGNORE INTO roster(character,account,origin)
 SELECT id,id,'original' FROM member WHERE canonical IS NOT NULL;
"""


def owner(db, uid):
    row = db.execute("SELECT account FROM roster WHERE character=?", (uid,)).fetchone()
    if not row:
        raise TasteError(401, "请重新登录社区")
    return row[0]


def roster(db, uid):
    account = owner(db, uid)
    demo = db.execute(
        "SELECT imported FROM local_demo WHERE account=?", (account,)
    ).fetchone()
    roles = []
    for r in db.execute(
        """SELECT id,nickname,look,origin FROM member JOIN roster ON member.id=character
                  WHERE account=? ORDER BY member.id""",
        (account,),
    ):
        stamps = [
            v[0]
            for v in db.execute(
                "SELECT room FROM passport WHERE character=? ORDER BY room", (r["id"],)
            )
        ]
        roles.append(
            {
                "id": r["id"],
                "name": r["nickname"],
                "look": json.loads(r["look"]),
                "origin": r["origin"],
                "stamps": stamps,
            }
        )
    return {"roles": roles, "local_pending": bool(demo and not demo[0])}


def nickname(value):
    if isinstance(value, str):
        value = unicodedata.normalize("NFKC", value).strip()
        if re.fullmatch(r"[\w \-·]{1,24}", value):
            return value
    raise TasteError(400, "请用 1 至 24 个汉字、字母、数字、空格或短横线取名")


def add(db, account, name, look, origin=None):
    name = nickname(name)
    rows = list(
        db.execute(
            """SELECT nickname FROM member JOIN roster ON member.id=character
                            WHERE account=?""",
            (account,),
        )
    )
    if len(rows) >= 32:
        raise TasteError(409, "当前账号已有 32 个角色")
    if any(r[0].casefold() == name.casefold() for r in rows):
        raise TasteError(409, "你的角色中已有这个名字，请换一个")
    # Characters without their own login have no authentication material.
    cid = db.execute(
        "INSERT INTO member(nickname,look) VALUES(?,?)", (name, look)
    ).lastrowid
    db.execute("INSERT INTO roster VALUES(?,?,?)", (cid, account, origin))
    return cid


def pick(db, who, target):
    if (
        type(target) is not int
        or not 0 < target < 2**53
        or not db.execute(
            "SELECT 1 FROM roster WHERE account=? AND character=?",
            (owner(db, who), target),
        ).fetchone()
    ):
        raise TasteError(403, "只能使用当前账号的角色")
    return target


def initialize_demo(db, account, outfit):
    """Seed original public examples and a private placeholder for this browser."""
    from taste_starters import catalog

    db.execute("INSERT INTO local_demo(account) VALUES(?)", (account,))
    db.execute("UPDATE member SET nickname='SciTaste 研究员' WHERE id=?", (account,))
    for item in catalog()["profiles"]:
        add(db, account, item["name"], outfit(item["look"]), item["id"])


def adopt_local(db, uid, data, look):
    account = owner(db, uid)
    if not db.execute(
        "UPDATE local_demo SET imported=1 WHERE account=? AND imported=0", (account,)
    ).rowcount:
        raise TasteError(409, "此账号已经完成首次导入，已有角色保持不变")
    name = nickname(data["name"])
    if db.execute(
        """SELECT 1 FROM member JOIN roster ON id=character
               WHERE account=? AND character!=? AND nickname=?""",
        (account, account, name),
    ).fetchone():
        name = name[:20] + " · 本地"
    db.execute("UPDATE member SET nickname=?,look=? WHERE id=?", (name, look, account))
    return account


def stamp(db, uid, payload):
    room, order = payload.get("room"), payload.get("sequence")
    if (
        type(room) is not int
        or not 0 <= room < 7
        or not isinstance(order, list)
        or len(order) != 3
        or any(type(n) is not int for n in order)
        or tuple(order)
        != (
            (1, 0, 2),
            (2, 0, 1),
            (0, 2, 1),
            (2, 1, 0),
            (1, 2, 0),
            (0, 1, 2),
            (2, 0, 1),
        )[room]
    ):
        raise TasteError(400, "请按场景要求完成三个步骤")
    db.execute("INSERT OR IGNORE INTO passport VALUES(?,?)", (uid, room))


def location(data):
    room = data.get("room", -1)
    x, y = data.get("x"), data.get("y")
    if type(room) is not int or not -1 <= room < 7:
        raise TasteError(400, "请选择有效地标")
    if room == -1:
        from research_island import position

        position(x, y)
    elif type(x) is not int or type(y) is not int or not (1 <= x <= 15 and 1 <= y <= 8):
        raise TasteError(400, "请在室内移动")
    return room
