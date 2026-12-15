# -*- coding: utf-8 -*-
"""members.py —— 会员台账 + 电子会员证
用法：
  python scripts\\members.py add <昵称>     新会员入会（¥8.8/月，30天有效，发会员证）
  python scripts\\members.py renew <昵称>   续费（到期日+30天）
  python scripts\\members.py list           台账一览（含到期状态）
  python scripts\\members.py card <昵称>    重出电子会员证PNG
"""
import csv, io, os, random, re, subprocess, sys
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(BASE, "members.csv")
CARDIR = os.path.join(BASE, "members_cards")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PRICE = 8.8
HEADER = ["id", "name", "joined", "expire", "renews", "code"]
ALPHA = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"   # 去掉易混的 0/O/1/I


def gen_code(rows):
    while True:
        c = "".join(random.choice(ALPHA) for _ in range(4))
        if all((r.get("code") or "").upper() != c for r in rows):
            return c


def migrate(rows):
    """老台账：补发解锁码 + 编号升位（M001 -> M0001，四位数）"""
    changed = False
    for r in rows:
        if not (r.get("code") or "").strip():
            r["code"] = gen_code(rows)
            changed = True
        m = re.match(r"^M(\d{3})$", r.get("id", ""))
        if m:
            r["id"] = "M0" + m.group(1)
            changed = True
    if changed:
        save(rows)
        print("（台账已迁移：解锁码/四位编号）")


def load():
    if not os.path.exists(DB):
        return []
    return list(csv.DictReader(io.open(DB, encoding="utf-8")))


def save(rows):
    w = csv.DictWriter(io.open(DB, "w", encoding="utf-8", newline=""), fieldnames=HEADER)
    w.writeheader()
    w.writerows(rows)


def find(rows, name):
    for r in rows:
        if r["name"] == name:
            return r
    return None


def status(r):
    left = (date.fromisoformat(r["expire"]) - date.today()).days
    if left > 7:
        return "✅有效"
    if left >= 0:
        return "⚠️剩%d天" % left
    return "💀过期%d天" % -left


def card_html(r):
    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ width:640px; height:360px; font-family:"Microsoft YaHei",sans-serif; }}
  .card {{ width:640px; height:360px; position:relative; border-radius:20px; overflow:hidden;
    background:linear-gradient(135deg,#b02326 0%,#8f1d21 46%,#7c1420 100%);
    box-shadow:inset 0 0 0 3px #e8c877, inset 0 0 0 6px #8f1d21, inset 0 0 0 8px #f0c75e;
    color:#ffe9b0; padding:34px 40px; }}
  .card::before {{ content:"❖"; position:absolute; right:30px; top:26px; color:#f0c75e; font-size:26px; }}
  .brand {{ font-size:15px; letter-spacing:4px; color:#f0c75e; }}
  .title {{ margin-top:10px; font-size:40px; font-weight:bold; letter-spacing:8px; color:#ffd75e;
    text-shadow:0 2px 6px rgba(0,0,0,.35); }}
  .mid {{ margin-top:26px; display:flex; justify-content:space-between; align-items:flex-end; }}
  .who b {{ font-size:30px; color:#fff; letter-spacing:2px; }}
  .who small {{ display:block; margin-top:6px; font-size:13px; color:#ffe9b0; }}
  .no {{ text-align:right; }}
  .no b {{ font-size:34px; color:#ffd75e; letter-spacing:2px; }}
  .no small {{ display:block; margin-top:6px; font-size:13px; }}
  .foot {{ position:absolute; left:40px; right:40px; bottom:26px; display:flex; justify-content:space-between;
    font-size:12px; color:#f0c75e; border-top:1px dashed rgba(240,199,94,.5); padding-top:10px; }}
</style></head><body><div class="card">
  <div class="brand">🏮 马报 · 澳门六合彩数据参考</div>
  <div class="title">会 员 证</div>
  <div class="mid">
    <div class="who"><b>{r["name"]}</b>
      <small>入会 {r["joined"]} ｜ 有效期至 {r["expire"]} ｜ 已续 {r["renews"]} 期</small></div>
    <div class="no"><b>{r["id"]}</b><small>解锁码 {r.get("code", "----")} · ¥8.8/月</small></div>
  </div>
  <div class="foot"><span>不谈预测 · 只谈确定性</span><span>baofu-lab.github.io/mabao</span></div>
</div></body></html>"""


def make_card(r):
    os.makedirs(CARDIR, exist_ok=True)
    tmp = os.path.join(BASE, "_card_tmp.html")
    io.open(tmp, "w", encoding="utf-8").write(card_html(r))
    out = os.path.join(CARDIR, "%s_%s.png" % (r["id"], r["name"]))
    if os.path.exists(EDGE):
        subprocess.run([EDGE, "--headless", "--disable-gpu", "--hide-scrollbars",
                        "--no-first-run", "--user-data-dir=" + os.path.join(BASE, ".edgeprofile"),
                        "--force-device-scale-factor=2", "--window-size=640,360",
                        "--screenshot=" + out, "--virtual-time-budget=5000",
                        "file:///" + tmp.replace("\\", "/")],
                       capture_output=True)
    os.remove(tmp)
    return out if os.path.exists(out) else None


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    rows = load()
    migrate(rows)
    if cmd == "add":
        name = sys.argv[2]
        if find(rows, name):
            print("已存在：", name)
            return
        nid = "M%04d" % (len(rows) + 1)
        t = date.today()
        r = {"id": nid, "name": name, "joined": t.isoformat(),
             "expire": (t + timedelta(days=30)).isoformat(), "renews": "1",
             "code": gen_code(rows)}
        rows.append(r)
        save(rows)
        p = make_card(r)
        print("新会员 %s「%s」｜ 解锁码 %s ｜ ¥%.1f/月 ｜ 至%s"
              % (nid, name, r["code"], PRICE, r["expire"]))
        print("会员证:", p or "(edge未出图)")
    elif cmd == "renew":
        r = find(rows, sys.argv[2])
        if not r:
            print("查无此人：", sys.argv[2]); return
        base = max(date.today(), date.fromisoformat(r["expire"]))
        r["expire"] = (base + timedelta(days=30)).isoformat()
        r["renews"] = str(int(r["renews"]) + 1)
        save(rows)
        make_card(r)
        print("续费成功：%s → 有效期至 %s（第%s期）" % (r["name"], r["expire"], r["renews"]))
    elif cmd == "card":
        r = find(rows, sys.argv[2])
        if r:
            print("会员证:", make_card(r))
    else:  # list
        if not rows:
            print("台账空空——第一位会员在哪？")
        for r in rows:
            print("%s/%s %-10s 加入%s ｜ 到期%s %s ｜ 续费%s次"
                  % (r["id"], r.get("code", "-"), r["name"], r["joined"],
                     r["expire"], status(r), r["renews"]))
        print("—— 共%d人 ｜ 月收入潜力 ¥%.1f/人 ｜ 定价：月8.8 / 季24 / 年88" % (len(rows), PRICE))


if __name__ == "__main__":
    main()