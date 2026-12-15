# -*- coding: utf-8 -*-
"""results.py —— 会员战绩榜引擎
用法：
  python scripts\\results.py add <期号> <会员名> <投注号码,逗号分隔如47,31> [--stake N]
  python scripts\\results.py del <期号> <会员名>
  python scripts\\results.py board            # 终端预览排行
特码来源：macau.csv（默认澳门线）；--hk 改用 hkjc.csv
规则：特码命中所注号码即中，赔率按 1:42，每期每注1元计。
"""
import csv, io, os, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(BASE, "results.csv")
HEADER = ["issue", "member", "picks", "hits", "mult", "stake"]
ODDS = 42


def special_map(hk=False):
    f = "hkjc.csv" if hk else "macau.csv"
    m = {}
    p = os.path.join(BASE, f)
    if os.path.exists(p):
        for r in csv.DictReader(io.open(p, encoding="utf-8")):
            m[r["issue"]] = int(r["special"])
    return m


def load_rows():
    if not os.path.exists(DB):
        return []
    return list(csv.DictReader(io.open(DB, encoding="utf-8")))


def save_rows(rows):
    w = csv.DictWriter(io.open(DB, "w", encoding="utf-8", newline=""), fieldnames=HEADER)
    w.writeheader()
    w.writerows(rows)


def record(issue, member, picks_str, stake=1, hk=False):
    sm = special_map(hk)
    if issue not in sm:
        latest = max(sm) if sm else "?"
        print("✖ 查无第%s期（%s最新为%s）" % (issue, "港马" if hk else "澳门", latest))
        return False
    sp = sm[issue]
    picks = [int(p) for p in picks_str.replace("，", ",").split(",") if p.strip()]
    hits = sum(1 for p in picks if p == sp)
    mult = ODDS * hits * stake
    rows = [r for r in load_rows() if not (r["issue"] == issue and r["member"] == member)]
    rows.append({"issue": issue, "member": member, "picks": picks_str,
                 "hits": str(hits), "mult": str(mult), "stake": str(stake)})
    rows.sort(key=lambda r: (r["issue"], r["member"]))
    save_rows(rows)
    tag = "🎯中 %d倍！" % mult if hits else "空"
    print("✓ %s 第%s期 押[%s] 特码%02d → %s" % (member, issue, picks_str, sp, tag))
    return True


def remove(issue, member):
    rows = load_rows()
    keep = [r for r in rows if not (r["issue"] == issue and r["member"] == member)]
    if len(keep) == len(rows):
        print("查无此记录")
        return
    save_rows(keep)
    print("✓ 已删 %s 第%s期" % (member, issue))


def stats_by_member(rows=None):
    """累计总榜：按总倍数降序，附当前连红/连黑"""
    rows = rows if rows is not None else load_rows()
    per = {}
    for r in rows:
        d = per.setdefault(r["member"], {"name": r["member"], "rounds": 0, "wins": 0,
                                         "total_mult": 0, "best": 0, "seq": []})
        m = int(r["mult"])
        d["rounds"] += 1
        d["wins"] += 1 if int(r["hits"]) > 0 else 0
        d["total_mult"] += m
        d["best"] = max(d["best"], m)
        d["seq"].append((r["issue"], m > 0))
    out = []
    for d in per.values():
        d["winrate"] = d["wins"] / d["rounds"] if d["rounds"] else 0
        d["seq"].sort()
        if d["seq"]:
            last_win = d["seq"][-1][1]
            n = 0
            for _, w in reversed(d["seq"]):
                if w == last_win:
                    n += 1
                else:
                    break
            d["streak_txt"] = ("🔥%d连红" % n) if last_win else ("❄️%d连黑" % n)
        else:
            d["streak_txt"] = "—"
        out.append(d)
    out.sort(key=lambda d: (-d["total_mult"], -d["wins"], d["name"]))
    return out


def best_row(rows=None):
    rows = rows if rows is not None else load_rows()
    hit = [r for r in rows if int(r["mult"]) > 0]
    return max(hit, key=lambda r: int(r["mult"])) if hit else None


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "board"
    if cmd == "add":
        stake = 1
        args = sys.argv[2:]
        if "--stake" in args:
            i = args.index("--stake")
            stake = int(args[i + 1])
            del args[i:i + 2]
        hk = "--hk" in args
        if hk:
            args.remove("--hk")
        record(args[0], args[1], args[2], stake, hk)
    elif cmd == "del":
        remove(sys.argv[2], sys.argv[3])
    else:  # board 预览
        sm = special_map()
        by_issue = {}
        for r in load_rows():
            by_issue.setdefault(r["issue"], []).append(r)
        for iss in sorted(by_issue, reverse=True):
            sp = sm.get(iss, "?")
            print("—— 第%s期 · 特码%02d ——" % (iss, sp))
            for i, r in enumerate(sorted(by_issue[iss], key=lambda x: (-int(x["mult"]), x["member"]))):
                print("  #%d %s 押[%s] → %s倍" % (i + 1, r["member"], r["picks"], r["mult"]))
        print()
        for i, s in enumerate(stats_by_member()):
            print("总榜#%d %s ｜ %d期%d中 %.0f%% ｜ 累计%s倍 ｜ 最佳%d倍 ｜ %s"
                  % (i + 1, s["name"], s["rounds"], s["wins"], s["winrate"] * 100,
                     s["total_mult"], s["best"], s["streak_txt"]))


if __name__ == "__main__":
    main()