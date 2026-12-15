# -*- coding: utf-8 -*-
"""马报生成器 · 澳门版 v1.0 —— 读取 macau.csv，输出 马报_澳门版_第XXX期.html"""
import csv, io, collections
from datetime import date, timedelta

BASE = r"E:\Temp\jieti\暴富项目"
rows = list(csv.DictReader(io.open(BASE + r"\macau.csv", encoding="utf-8")))
draws = []
for r in rows:
    main = [int(r["n%d" % i]) for i in range(1, 7)]
    draws.append({
        "issue": r["issue"], "date": r["date"],
        "main": main, "special": int(r["special"]),
        "wave": [r["w%d" % i] for i in range(1, 7)] + [r["w_special"]],
    })
draws.sort(key=lambda d: d["date"])
print("draws:", len(draws), draws[0]["issue"], "->", draws[-1]["issue"], draws[-1]["date"])

# ---------- 预测实验室 ----------
from backtest_core import run_backtest, lab_html
_st = run_backtest(draws)
LAB_SECTION = lab_html(_st, "澳门马 %d 期回测" % _st["n"])

# ---------- 波色：直接用CSV自带口径（澳门盘口标准） ----------
WAVE_CN = {"red": "红波", "blue": "蓝波", "green": "绿波"}
WAVE_OF = {}   # number -> wave（取数据里最常见值）
zmap = collections.defaultdict(collections.Counter)
for d in draws:
    for n, w in zip(d["main"] + [d["special"]], d["wave"]):
        zmap[n]["?"] += 0  # touch
# 波色按号码统计（同一号码理论上固定波色）
wnum = collections.defaultdict(collections.Counter)
for r in rows:
    for i in range(1, 7):
        wnum[int(r["n%d" % i])][r["w%d" % i]] += 1
    wnum[int(r["special"])][r["w_special"]] += 1
for n, c in wnum.items():
    WAVE_OF[n] = c.most_common(1)[0][0]
inconsist = [n for n, c in wnum.items() if len(c) > 1]
print("波色不一致号码:", inconsist[:10], "共", len(inconsist))

# ---------- 生肖：只用本命农历年后的数据反推（2026丙午马年，春节2026-02-17起） ----------
CUTOFF = "2026-02-17"
zof = collections.defaultdict(collections.Counter)
for r in rows:
    if r["date"] < CUTOFF:
        continue
    for i in range(1, 7):
        zof[int(r["n%d" % i])][r["z%d" % i]] += 1
    zof[int(r["special"])][r["z_special"]] += 1
ZODIAC = {}
for n, c in zof.items():
    ZODIAC[n] = c.most_common(1)[0][0]
z_inconsist = {n: dict(c) for n, c in zof.items() if len(c) > 1}
print("马年生肖不一致:", z_inconsist if z_inconsist else "无（%d个号码全部一致）" % len(ZODIAC))
ZBY_ANIMAL = collections.defaultdict(list)
for n, z in sorted(ZODIAC.items()):
    ZBY_ANIMAL[z].append(n)

def odd_even(n): return "单" if n % 2 else "双"
def big_small(n): return "大" if n >= 25 else "小"

# ---------- 统计 ----------
last30 = draws[-30:]
allnums30 = [n for d in last30 for n in d["main"] + [d["special"]]]
freq30 = collections.Counter(allnums30)
hot_top10 = sorted(freq30.items(), key=lambda x: (-x[1], x[0]))[:10]

omission = {}
for n in range(1, 50):
    gap = 0
    for d in reversed(draws):
        if n in d["main"] or n == d["special"]:
            break
        gap += 1
    omission[n] = gap
om_top10 = sorted(omission.items(), key=lambda x: (-x[1], x[0]))[:10]

wave_cnt = collections.Counter()
for d in last30:
    for n, w in zip(d["main"] + [d["special"]], d["wave"]):
        wave_cnt[w] += 1

latest = draws[-1]
recent10 = list(reversed(draws[-10:]))

# 下一期：澳门马每日开奖，期号=年份+年内天数
today = date(2026, 12, 16)
nxt_issue = "%d%03d" % (today.year, today.timetuple().tm_yday)
# 用最新一期校验期号规律
chk = "%s%03d" % (latest["date"][:4], date.fromisoformat(latest["date"]).timetuple().tm_yday)
print("期号规律校验: csv=%s 推算=%s -> %s" % (latest["issue"], chk, "OK" if latest["issue"] == chk else "MISMATCH"))

# ---------- 玄机诗 v2（poem_core：每行都有出处） ----------
from poem_core import build as _poem_build

def _streak(vals, fn):
    v = fn(vals[0]); n = 1
    for x in vals[1:]:
        if fn(x) == v: n += 1
        else: break
    return v, n

_sp = [d["special"] for d in recent10]
_odd_cn, _odd_n = _streak(_sp, odd_even)
_bs_cn, _bs_n = _streak(_sp, big_small)
_ovset = {n for n, _ in hot_top10[:5]} & (set(latest["main"]) | {latest["special"]})
_ov = max(_ovset, key=lambda n: freq30[n]) if _ovset else None   # 同宫取频次最高者
poem, jiyue = _poem_build({
    "h1": hot_top10[0][0], "h1c": hot_top10[0][1],
    "h2": hot_top10[1][0], "h2c": hot_top10[1][1],
    "cold": om_top10[0][0], "cg": om_top10[0][1],
    "ov": _ov,
    "wc": wave_cnt, "odd_cn": _odd_cn, "odd_n": _odd_n,
    "bs_cn": _bs_cn, "bs_n": _bs_n,
}, _st)

def ball(n, special=False):
    cls = "ball %s%s" % (WAVE_OF.get(n, "red"), " sp" if special else "")
    return f'<span class="{cls}">{n:02d}</span>'

# ---------- 三派参考号码（本期应用） ----------
hot5 = [n for n, _ in hot_top10[:5]]
om5 = [n for n, _ in om_top10[:5]]
yday7 = latest["main"] + [latest["special"]]
_hb = "".join(ball(n) for n in hot5)
_ob = "".join(ball(n) for n in om5)
_yb = "".join(ball(x, special=(x == latest["special"])) for x in yday7)
_ht = "、".join("%02d" % n for n in hot5)
_ot = "、".join("%02d" % n for n in om5)
PICKS_BLOCK = f"""
  <h2 class="sec">🎯 三派参考号码 · 第{nxt_issue}期应用</h2>
  <div class="picks">
    <div><b>🔥追热派</b>{_hb}<small>近30期最热5号（{_ht}）</small></div>
    <div><b>❄️守冷派</b>{_ob}<small>遗漏最久TOP5（{_ot}）</small></div>
    <div><b>👣跟昨日派</b>{_yb}<small>第{latest["issue"]}期七个号，金圈＝特码</small></div>
  </div>"""

# ---------- 会员专属区（member_gate：解锁码登录展开） ----------
from member_gate import codes_script, gate_html, unlock_js

recent30 = list(reversed(draws[-30:]))
om_hotset = {n for n, _ in om_top10}
om_cells = "".join(
    '<div class="omcell%s"><b>%02d</b>%d期</div>'
    % (" hot" if n in om_hotset else "", n, omission[n]) for n in range(1, 50))
_freq_sorted = sorted(range(1, 50), key=lambda n: (-freq30.get(n, 0), n))
chips = "".join(
    '<div class="omcell%s"><b>%02d</b>%d回</div>'
    % (" hot" if i < 10 else (" cold" if i >= 39 else ""), n, freq30.get(n, 0))
    for i, n in enumerate(_freq_sorted))
trend30_rows = "".join(
    f'<tr><td>{d["issue"]}</td><td>{d["date"][5:]}</td>'
    + "".join("<td>%s</td>" % ball(x) for x in d["main"])
    + "<td>%s</td>" % ball(d["special"], True)
    + f'<td>{WAVE_CN[d["wave"][6]]}</td><td>{odd_even(d["special"])}</td><td>{big_small(d["special"])}</td></tr>'
    for d in recent30)
_GATE = gate_html()
MEMBER_BLOCK = f"""
  {_GATE}
  <h2 class="sec member-sec">👑 会员专属 · 全量数据</h2>
  <div class="member-sec">
    <h3>49号全遗漏表（红框＝当前遗漏TOP5）</h3>
    <div class="omgrid">{om_cells}</div>
    <h3>热冷全榜 · 近30期（红框＝热号前10，蓝框＝冷号后10）</h3>
    <div class="omgrid">{chips}</div>
    <h3>特码近30期走势</h3>
    <div class="tscroll"><table><tr><th>期数</th><th>日期</th><th colspan="6">正码</th><th>特码</th><th>波色</th><th>单双</th><th>大小</th></tr>{trend30_rows}</table></div>
  </div>"""
MEMBER_JS = codes_script() + unlock_js()

hot_rows = "".join(
    f'<tr><td>{i+1}</td><td>{ball(n)}</td><td><div class="bar" style="width:{c*100//hot_top10[0][1]}%"></div></td><td><b>{c}</b>次</td></tr>'
    for i, (n, c) in enumerate(hot_top10))
om_rows = "".join(
    f'<tr><td>{i+1}</td><td>{ball(n)}</td><td><b>{g}</b> 期未开</td></tr>'
    for i, (n, g) in enumerate(om_top10))
trend_rows = "".join(
    f'<tr><td>{d["issue"]}</td><td>{d["date"][5:]}</td>'
    + "".join("<td>%s</td>" % ball(x) for x in d["main"])
    + "<td>%s</td>" % ball(d["special"], True)
    + f'<td>{WAVE_CN[d["wave"][6]]}</td><td>{odd_even(d["special"])}</td><td>{big_small(d["special"])}</td></tr>'
    for d in recent10)

ANIMAL_ORDER = ["马","蛇","龙","兔","虎","牛","鼠","猪","狗","鸡","猴","羊"]
zorder = [a for a in ANIMAL_ORDER if a in ZBY_ANIMAL] + [a for a in ZBY_ANIMAL if a not in ANIMAL_ORDER]
zod_cells = "".join(
    f'<div class="zcell"><b>{z}</b><span>{" ".join("%02d"%x for x in sorted(ZBY_ANIMAL[z]))}</span></div>'
    for z in zorder)

from report_style import CSS

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>马报·澳门版 · 第{nxt_issue}期</title>
<style>{CSS}</style></head><body><div class="page">

  <div class="masthead">
    <h1>🏮 马<span>报</span> 🏮 <small class="edition">澳门版</small></h1>
    <div class="sub">澳门六合彩 · 每日一期 · 码民专用参考 ｜ 第 <b>{nxt_issue}</b> 期 ｜ 暴富项目出品</div>
  </div>

  <div class="banner">
    <div class="issue">上期开奖 {latest["issue"]} 期 · {latest["date"]}</div>
    <div class="next">今晚就开：<b>{nxt_issue}</b> 期<br>2026-12-16（周三）晚 21:35 搅珠</div>
  </div>

  <h2 class="sec">上期号码（金圈＝特码）</h2>
  <div class="lastdraw">
    {"".join(ball(x) for x in latest["main"])}
    {ball(latest["special"], True)}
    <span style="margin-left:10px;font-size:13px;color:#7a5c3e">
      特码 {latest["special"]:02d}（{ZODIAC.get(latest["special"],"?")}）｜ {WAVE_CN[latest["wave"][6]]} ｜ {odd_even(latest["special"])}｜{big_small(latest["special"])}
    </span>
  </div>

  <div class="cols">
    <div>
      <h2 class="sec">🔥 热号 TOP10（近30期）</h2>
      <table><tr><th>#</th><th>号码</th><th>热度</th><th>次数</th></tr>{hot_rows}</table>
    </div>
    <div>
      <h2 class="sec">❄️ 遗漏榜 TOP10（最久没开）</h2>
      <table><tr><th>#</th><th>号码</th><th>遗漏</th></tr>{om_rows}</table>
    </div>
  </div>

  <h2 class="sec">🎨 近30期波色分布（共{sum(wave_cnt.values())}个号 · 澳门盘口口径）</h2>
  <div class="waveradar">
    <div class="wc red">红波 <b>{wave_cnt["red"]}</b><br><small>{wave_cnt["red"]*100//sum(wave_cnt.values())}%</small></div>
    <div class="wc blue">蓝波 <b>{wave_cnt["blue"]}</b><br><small>{wave_cnt["blue"]*100//sum(wave_cnt.values())}%</small></div>
    <div class="wc green">绿波 <b>{wave_cnt["green"]}</b><br><small>{wave_cnt["green"]*100//sum(wave_cnt.values())}%</small></div>
  </div>

  <h2 class="sec">📈 特码近10期走势</h2>
  <div class="tscroll"><table><tr><th>期数</th><th>日期</th><th colspan="6">正码</th><th>特码</th><th>波色</th><th>单双</th><th>大小</th></tr>{trend_rows}</table></div>

  <h2 class="sec">🐂 生肖号码速查（按澳门盘口数据反推）</h2>
  <div class="zgrid">{zod_cells}</div>

  <div class="poem">【玄机诗 · 第{nxt_issue}期】\n{poem}</div>
  <div class="jiyue"><b>解曰</b>（每行都有出处）：{jiyue}</div>
{PICKS_BLOCK}
{LAB_SECTION}
{MEMBER_BLOCK}
  <div class="footer">
    <span>马报·澳门版 v1.0 ｜ 生成于 2026-12-16 ｜ 每日更新（周二至周日同步港马路线可选）</span>
    <span>赔率参考 1:40~47 ｜ 期望值≈0.85元/元 ｜ 仅供娱乐，理性下注 🎲</span>
  </div>
</div>{MEMBER_JS}</body></html>"""

out = BASE + "\\马报_澳门版_第%s期.html" % nxt_issue
io.open(out, "w", encoding="utf-8").write(html)
print("OK ->", out)
print("热号TOP5:", hot_top10[:5], "| 遗漏TOP5:", om_top10[:5])
print("波色分布(近30期):", dict(wave_cnt))
print("特码48生肖:", ZODIAC.get(48), "| 49:", ZODIAC.get(49), "| 马:", ZBY_ANIMAL.get("马"))