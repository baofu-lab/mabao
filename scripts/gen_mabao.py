# -*- coding: utf-8 -*-
"""马报生成器 v1.0 —— 读取 draws_2026.json，输出 马报_v1.html"""
import json, io, collections, os
from datetime import date, timedelta

BASE = r"E:\Temp\jieti\暴富项目"
draws = json.load(io.open(BASE + r"\draws_2026.json", encoding="utf-8"))
draws.sort(key=lambda d: d["date"])

# ---------- 预测实验室（港马全史 hkjc.csv，缺省回退2026数据） ----------
from backtest_core import run_backtest, lab_html
_lab = draws
_hk = os.path.join(BASE, "hkjc.csv")
if os.path.exists(_hk):
    import csv as _csv
    _rows = list(_csv.DictReader(io.open(_hk, encoding="utf-8")))
    _lab = sorted(({"issue": r["issue"], "date": r["date"],
                    "main": [int(r["n%d" % i]) for i in range(1, 7)],
                    "special": int(r["special"])} for r in _rows),
                  key=lambda d: d["date"])
_st = run_backtest(_lab)
LAB_SECTION = lab_html(_st, "港马 %d 期回测" % _st["n"])

# ---------- 常量表 ----------
WAVE = {}
for n in [1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46]: WAVE[n] = "red"
for n in [3,4,9,10,14,15,20,25,26,31,36,37,41,42,48,49]: WAVE[n] = "blue"
for n in [5,6,11,16,17,21,22,27,28,32,33,38,39,43,44,47]: WAVE[n] = "green"
WAVE_CN = {"red": "红波", "blue": "蓝波", "green": "绿波"}

# 2026 丙午马年：马=01,13,25,37,49，逆序类推
ZODIAC_ORDER = ["马","蛇","龙","兔","虎","牛","鼠","猪","狗","鸡","猴","羊"]
ZODIAC = {}
for i, z in enumerate(ZODIAC_ORDER):
    start = 1 + i
    ZODIAC[z] = list(range(start, 50, 12))

def odd_even(n): return "单" if n % 2 else "双"
def big_small(n): return "大" if n >= 25 else "小"

# ---------- 统计 ----------
last30 = draws[-30:]
allnums30 = [n for d in last30 for n in d["main"] + [d["special"]]]
freq30 = collections.Counter(allnums30)
hot = freq30.most_common(49)
hot_top10 = sorted([(n, c) for n, c in freq30.items()], key=lambda x: (-x[1], x[0]))[:10]

# 遗漏：距上次开出多少期（正码+特码都算）
omission = {}
for n in range(1, 50):
    gap = 0
    for d in reversed(draws):
        if n in d["main"] or n == d["special"]:
            break
        gap += 1
    omission[n] = gap
om_top10 = sorted(omission.items(), key=lambda x: (-x[1], x[0]))[:10]

wave_cnt = collections.Counter(WAVE[n] for n in allnums30)

latest = draws[-1]
recent10 = list(reversed(draws[-10:]))

# 下期预测：从最近12期的星期几推断开奖节奏
wd = sorted({date.fromisoformat(d["date"]).weekday() for d in draws[-12:]})
WD_CN = ["一","二","三","四","五","六","日"]
today = date(2026, 12, 16)
nxt = today + timedelta(days=1)
while nxt.weekday() not in wd:
    nxt += timedelta(days=1)
next_issue = "%02d/%03d" % (int(latest["issue"][:2]), int(latest["issue"][4:]) + 1)

# ---------- 玄机诗（按真实数据生成） ----------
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

# ---------- HTML ----------
def ball(n, special=False):
    cls = "ball %s%s" % (WAVE[n], " sp" if special else "")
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
  <h2 class="sec">🎯 三派参考号码 · 第{next_issue}期应用</h2>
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
    + f'<td>{WAVE_CN[WAVE[d["special"]]]}</td><td>{odd_even(d["special"])}</td><td>{big_small(d["special"])}</td></tr>'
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
    + f'<td>{WAVE_CN[WAVE[d["special"]]]}</td><td>{odd_even(d["special"])}</td><td>{big_small(d["special"])}</td></tr>'
    for d in recent10)

zod_cells = "".join(
    f'<div class="zcell"><b>{z}</b><span>{" ".join("%02d"%x for x in ZODIAC[z])}</span></div>'
    for z in ZODIAC_ORDER)

from report_style import CSS

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>马报 · 第{next_issue}期参考</title>
<style>{CSS}</style></head><body><div class="page">

  <div class="masthead">
    <h1>🏮 马<span>报</span> 🏮</h1>
    <div class="sub">地下六合彩 · 码民专用参考 ｜ 第 <b>{next_issue}</b> 期 ｜ 暴富项目出品</div>
  </div>

  <div class="banner">
    <div class="issue">上期开奖 {latest["issue"]} 期 · {latest["date"]}</div>
    <div class="next">下期预测：<b>{next_issue}</b> 期<br>周{WD_CN[nxt.weekday()]} {nxt.isoformat()} 晚 21:35 搅珠</div>
  </div>

  <h2 class="sec">上期号码（金圈＝特码）</h2>
  <div class="lastdraw">
    {"".join(ball(x) for x in latest["main"])}
    {ball(latest["special"], True)}
    <span style="margin-left:10px;font-size:13px;color:#7a5c3e">
      特码 {latest["special"]:02d} ｜ {WAVE_CN[WAVE[latest["special"]]]} ｜ {odd_even(latest["special"])}｜{big_small(latest["special"])}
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

  <h2 class="sec">🎨 近30期波色分布（共{sum(wave_cnt.values())}个号）</h2>
  <div class="waveradar">
    <div class="wc red">红波 <b>{wave_cnt["red"]}</b><br><small>{wave_cnt["red"]*100//sum(wave_cnt.values())}%</small></div>
    <div class="wc blue">蓝波 <b>{wave_cnt["blue"]}</b><br><small>{wave_cnt["blue"]*100//sum(wave_cnt.values())}%</small></div>
    <div class="wc green">绿波 <b>{wave_cnt["green"]}</b><br><small>{wave_cnt["green"]*100//sum(wave_cnt.values())}%</small></div>
  </div>

  <h2 class="sec">📈 特码近10期走势</h2>
  <div class="tscroll"><table><tr><th>期数</th><th>日期</th><th colspan="6">正码</th><th>特码</th><th>波色</th><th>单双</th><th>大小</th></tr>{trend_rows}</table></div>

  <h2 class="sec">🐂 2026 丙午马年 · 生肖号码速查</h2>
  <div class="zgrid">{zod_cells}</div>

  <div class="poem">【玄机诗 · 第{next_issue}期】\n{poem}</div>
  <div class="jiyue"><b>解曰</b>（每行都有出处）：{jiyue}</div>
{PICKS_BLOCK}
{LAB_SECTION}
{MEMBER_BLOCK}
  <div class="footer">
    <span>马报 v1.0 ｜ 生成于 2026-12-16 ｜ 每周二/四/六更新</span>
    <span>赔率参考 1:42 ｜ 期望值≈0.85元/元 ｜ 仅供娱乐，理性下注 🎲</span>
  </div>
</div>{MEMBER_JS}</body></html>"""

out = BASE + r"\马报_第%s期.html" % next_issue.replace("/", "-")
io.open(out, "w", encoding="utf-8").write(html)
print("OK ->", out)
print("开奖节奏(星期):", [WD_CN[w] for w in wd], "| 下期:", nxt, "周"+WD_CN[nxt.weekday()])
print("热号TOP5:", hot_top10[:5], "| 遗漏TOP5:", om_top10[:5], "| 波色:", dict(wave_cnt))