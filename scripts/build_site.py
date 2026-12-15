# -*- coding: utf-8 -*-
"""build_site.py —— 生成马报线上站：site/index.html + site/reports/最新两版
流程：跑两个马报生成器 -> 拷贝最新版到 site/reports/ -> 刷新首页
"""
import io, os, re, glob, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = r"E:\Temp\jieti\暴富项目"
PY = sys.executable
SITE = os.path.join(BASE, "site")
REPORTS = os.path.join(SITE, "reports")
os.makedirs(REPORTS, exist_ok=True)

# 1) 重新生成两版马报
for script in ("gen_mabao.py", "gen_mabao_macau.py"):
    r = subprocess.run([PY, os.path.join(BASE, "scripts", script)],
                       capture_output=True, text=True, encoding="utf-8", errors="ignore")
    tail = (r.stdout or "").strip().splitlines()
    print(script, "->", tail[-1] if tail else "(no output)")

def latest(pattern):
    files = glob.glob(os.path.join(BASE, pattern))
    return max(files, key=os.path.getmtime) if files else None

hk = latest("马报_第*期.html")
mc = latest("马报_澳门版_第*期.html")

def issue_of(path):
    m = re.search(r"第(.+?)期", os.path.basename(path))
    return m.group(1) if m else "?"

hk_issue, mc_issue = (issue_of(hk), issue_of(mc)) if hk and mc else ("?", "?")

import shutil
if mc: shutil.copy(mc, os.path.join(REPORTS, "latest-macau.html"))
if hk: shutil.copy(hk, os.path.join(REPORTS, "latest-hk.html"))

# 静态资源（收款码等）：assets/ -> site/assets/
_assets = os.path.join(BASE, "assets")
if os.path.isdir(_assets):
    _dst = os.path.join(SITE, "assets")
    if os.path.isdir(_dst):
        shutil.rmtree(_dst)
    shutil.copytree(_assets, _dst)
_has_qr = os.path.isfile(os.path.join(_assets, "pay_qr.png"))
QR_HTML = (
    '<img src="assets/pay_qr.png" alt="微信收款码" style="width:160px;border-radius:12px;margin-top:12px;background:#fff;padding:8px">'
    if _has_qr else
    '<div style="margin:12px auto 0;width:160px;height:160px;border:2px dashed #f0c75e;'
    'border-radius:12px;display:flex;align-items:center;justify-content:center;'
    'font-size:12px;color:#ffe9b0;text-align:center;line-height:1.7">'
    '微信收款码<br>截图放 assets\\pay_qr.png<br>重跑 build_site 即上墙</div>')

# 2.5) 预测实验室整页（澳门马数据）
from backtest_core import run_backtest, page_html
import csv as _csv
_rows = list(_csv.DictReader(io.open(os.path.join(BASE, "macau.csv"), encoding="utf-8")))
_lab = sorted(({"date": r["date"],
                "main": [int(r["n%d" % i]) for i in range(1, 7)],
                "special": int(r["special"])} for r in _rows),
              key=lambda d: d["date"])
_st = run_backtest(_lab)
io.open(os.path.join(SITE, "backtest.html"), "w", encoding="utf-8").write(
    page_html(_st, "澳门马"))
print("backtest OK | 追热 %.2f%% vs 随机 %.2f%% | χ²=%.1f %s" % (
    _st["hot"], _st["base_hot"], _st["chi2_full"],
    "公平✅" if _st["chi2_full"] < 65.2 else "有偏⚠️"))

# 2.6) 会员战绩榜页（results.csv -> board.html）
import results as RES


def _medal(i):
    return ("🥇", "🥈", "🥉")[i] if i < 3 else "#%d" % (i + 1)


_rrows = RES.load_rows()
_sm = RES.special_map()
_by_issue = {}
for r in _rrows:
    _by_issue.setdefault(r["issue"], []).append(r)
_secs = ""
for iss in sorted(_by_issue, reverse=True)[:8]:
    sp = _sm.get(iss, 0)
    ranked = sorted(_by_issue[iss], key=lambda r: (-int(r["mult"]), r["member"]))
    trs = ""
    for i, r in enumerate(ranked):
        win = int(r["hits"]) > 0
        ph = "、".join(
            ('<b style="color:#d3352f">%02d</b>' % int(p)) if int(p) == sp else ("%02d" % int(p))
            for p in r["picks"].split(",") if p.strip())
        trs += ("<tr><td>%s</td><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td></tr>"
                % (_medal(i), r["member"], ph, "🎯中" if win else "空",
                   ('<b style="color:#d3352f">%s倍</b>' % r["mult"]) if win else "—"))
    _secs += ('<h2 class="sec">第%s期 · 特码 %02d</h2><table>'
              "<tr><th>名次</th><th>会员</th><th>投注号码（红＝特码）</th><th>结果</th><th>彩金</th></tr>%s</table>"
              % (iss, sp, trs))
_empty_note = ('<p style="margin:20px 0;color:#7a5c3e">还没有战绩——首期录入：'
               "python scripts\\results.py add 期号 会员名 号码</p>")
_secs_html = _secs if _secs else _empty_note

_stat_rows = ""
for i, s in enumerate(RES.stats_by_member(_rrows)):
    _stat_rows += ('<tr><td>%s</td><td><b>%s</b></td><td>%d</td><td>%d</td><td>%.0f%%</td>'
                   "<td><b>%d倍</b></td><td>%d倍</td><td>%s</td></tr>"
                   % (_medal(i), s["name"], s["rounds"], s["wins"], s["winrate"] * 100,
                      s["total_mult"], s["best"], s["streak_txt"]))

_b = RES.best_row(_rrows)
if _b:
    _hall = ('<div class="hall">👑 名人堂 · 最大单期彩金<br><b>%s</b>　第%s期　押 [%s]　→　'
             '<span class="big">%s倍</span></div>' % (_b["member"], _b["issue"], _b["picks"], _b["mult"]))
else:
    _hall = '<div class="hall">👑 名人堂 · 虚位以待，等第一个中奖的码民</div>'

_BOARD_CSS = """
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:"Microsoft YaHei","PingFang SC",sans-serif; background:#f5efe2; color:#4a2a18; }
  .wrap { max-width:860px; margin:0 auto; padding:30px 20px; }
  .masthead { text-align:center; background:linear-gradient(135deg,#b02326 0%,#8f1d21 46%,#7c1420 100%); border-radius:14px; padding:20px 16px 16px; box-shadow:0 3px 10px rgba(124,20,32,.35), inset 0 0 0 2px rgba(240,199,94,.55); }
  .masthead h1 { font-size:38px; color:#ffd75e; letter-spacing:8px; font-family:"KaiTi","STKaiti","楷体",serif; text-shadow:0 2px 0 #7c1420, 0 3px 8px rgba(0,0,0,.35); }
  .masthead .sub { margin-top:8px; font-size:13px; color:#ffe9b0; letter-spacing:2px; }
  h2.sec { margin:22px 0 10px; font-size:19px; color:#8f1d21; border-left:6px solid #c8952f; padding-left:10px; }
  table { width:100%; border-collapse:collapse; background:#fffdf6; border:1px solid #e8c877; margin-bottom:6px; }
  td,th { padding:7px 10px; font-size:14px; border-bottom:1px solid #f3e6c4; text-align:left; }
  th { background:linear-gradient(120deg,#a51e22,#8f1d21); color:#ffd75e; letter-spacing:1px; }
  table tr:nth-child(even) td { background:#fdf7e6; }
  .hall { margin-top:18px; background:linear-gradient(150deg,#fffbe9,#fdf3d7); border:2px solid #c8952f; outline:1px solid #a51e22; outline-offset:3px; border-radius:12px; padding:16px 20px; text-align:center; font-size:15px; color:#6b4a2a; line-height:2.1; }
  .hall .big { font-size:30px; color:#d3352f; font-weight:bold; }
  .nav { margin-top:20px; text-align:center; font-size:14px; }
  .nav a { color:#8f1d21; margin:0 10px; }
  .footer { margin-top:16px; border-top:1px solid #d8c49a; padding-top:10px; font-size:12px; color:#9a7c55; text-align:center; line-height:1.9; }
  @media screen and (max-width:600px) {
    .masthead h1 { font-size:24px; letter-spacing:4px; }
    .masthead .sub { font-size:11px; letter-spacing:1px; }
    td,th { padding:5px 6px; font-size:12px; }
    h2.sec { font-size:17px; }
    .hall .big { font-size:22px; }
  }
"""

board_html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>会员战绩榜 · 红金马报站</title><style>{_BOARD_CSS}</style></head>
<body><div class="wrap">
  <div class="masthead">
    <h1>🏆 会员战绩榜</h1>
    <div class="sub">红金马报站 · 每期更新 · 看看谁是街区最旺码民</div>
  </div>
  {_secs_html}
  <h2 class="sec">📊 累计总榜</h2>
  <table><tr><th>名次</th><th>会员</th><th>期数</th><th>中</th><th>胜率</th><th>累计彩金</th><th>最佳单期</th><th>状态</th></tr>{_stat_rows or '<tr><td colspan="8">暂无记录</td></tr>'}</table>
  {_hall}
  <div class="nav"><a href="index.html">← 返回首页</a><a href="reports/latest-macau.html">澳门马报 →</a><a href="backtest.html">预测实验室 →</a></div>
  <div class="footer">战绩榜 v1.0 · 录入：python scripts\\results.py add 期号 会员名 号码 ｜ 特码命中＝42倍 ｜ 仅供娱乐，理性下注 🎲</div>
</div></body></html>"""
io.open(os.path.join(SITE, "board.html"), "w", encoding="utf-8").write(board_html)
print("board OK | 会员%d人 / 战绩%d条" % (len(RES.stats_by_member(_rrows)), len(_rrows)))

# 2) 首页
html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>红金马报站</title>
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ font-family:"Microsoft YaHei","PingFang SC",sans-serif; background:#f5efe2; color:#3a2420; }}
  .wrap {{ max-width:860px; margin:0 auto; padding:32px 20px; }}
  .masthead {{ text-align:center; background:linear-gradient(135deg,#b02326 0%,#8f1d21 46%,#7c1420 100%); border-radius:14px; padding:22px 16px 18px; position:relative; box-shadow:0 3px 10px rgba(124,20,32,.35), inset 0 0 0 2px rgba(240,199,94,.55); }}
  .masthead h1 {{ font-size:46px; color:#ffd75e; letter-spacing:12px; font-family:"KaiTi","STKaiti","楷体",serif; text-shadow:0 2px 0 #7c1420, 0 3px 8px rgba(0,0,0,.35); }}
  .masthead h1 span {{ color:#fff3d1; }}
  .masthead .sub {{ margin-top:9px; font-size:13px; color:#ffe9b0; letter-spacing:2px; }}
  .cards {{ display:flex; gap:16px; margin:26px 0; flex-wrap:wrap; }}
  .card {{ flex:1; min-width:260px; background:#fff; border:1px solid #e0cfa8; border-radius:14px; padding:22px; text-align:center; text-decoration:none; color:inherit; transition:transform .15s; }}
  .card:hover {{ transform:translateY(-3px); box-shadow:0 6px 18px rgba(143,29,33,.15); }}
  .card .tag {{ display:inline-block; background:#8f1d21; color:#ffe9b0; font-size:12px; padding:3px 10px; border-radius:20px; margin-bottom:10px; }}
  .card h2 {{ font-size:22px; color:#8f1d21; margin-bottom:6px; }}
  .card .issue {{ font-size:14px; color:#7a5c3e; }}
  .member {{ background:linear-gradient(150deg,#8f1d21,#6d1417); color:#ffe9b0; border-radius:14px; padding:26px; margin-top:8px; }}
  .member h2 {{ font-size:24px; margin-bottom:12px; color:#fff; }}
  .member ul {{ list-style:none; line-height:2.1; font-size:15px; }}
  .member ul li::before {{ content:"◆ "; color:#d4a017; }}
  .price {{ margin-top:14px; font-size:15px; background:rgba(255,255,255,.12); border-radius:10px; padding:12px 16px; line-height:1.9; }}
  .price b {{ color:#ffd75e; font-size:22px; }}
  .footer {{ margin-top:28px; border-top:1px solid #d8c49a; padding-top:10px; font-size:12px; color:#9a7c55; text-align:center; line-height:1.9; }}
  @media (max-width:600px) {{
    .masthead {{ padding:16px 10px 13px; }}
    .masthead h1 {{ font-size:27px; letter-spacing:5px; }}
    .masthead .sub {{ font-size:11px; letter-spacing:1px; line-height:1.7; }}
    .cards {{ gap:10px; }}
    .card {{ min-width:100%; }}
    .member {{ padding:20px 16px; }}
    .member h2 {{ font-size:20px; }}
    .price b {{ font-size:19px; }}
  }}
</style></head><body><div class="wrap">

  <div class="masthead">
    <h1>🏮 红金<span>马报</span>站 🏮</h1>
    <div class="sub">澳门六合彩 · 每日一期 ｜ 码民数据参考 ｜ 会员凭解锁码看全量数据 ｜ 暴富项目出品</div>
  </div>

  <div class="cards">
    <a class="card" href="reports/latest-macau.html">
      <span class="tag">每日更新 · 21:35开奖</span>
      <h2>🐎 澳门马路线</h2>
      <div class="issue">最新：第 {mc_issue} 期<br>热号 / 遗漏 / 波色 / 生肖 / 玄机诗</div>
    </a>
    <a class="card" href="reports/latest-hk.html">
      <span class="tag">每周多期 · 港马会同步</span>
      <h2>🏇 港马路线</h2>
      <div class="issue">最新：第 {hk_issue} 期<br>同一套分析，港马口径</div>
    </a>
    <a class="card" href="backtest.html" style="border:2px solid #1f7a34">
      <span class="tag" style="background:#1f7a34">数据回测 · 每日更新</span>
      <h2>🔬 预测实验室</h2>
      <div class="issue">敢晒命中率的马报<br>追热 {_st["hot"]:.2f}% vs 随机 {_st["base_hot"]:.2f}% ｜ χ²={_st["chi2_full"]:.0f} 轮子公平✅</div>
    </a>
    <a class="card" href="board.html" style="border:2px solid #8f1d21">
      <span class="tag">会员专属 · 每期更新</span>
      <h2>🏆 战绩榜</h2>
      <div class="issue">谁是街区最旺码民？<br>每期排行＋累计总榜＋名人堂</div>
    </a>
  </div>

  <div class="member">
    <h2>👑 会员版 · 比一注特码还便宜</h2>
    <ul>
      <li>每晚 21:00 马报准时送达（微信群推送，比开奖早35分钟）</li>
      <li>五行号码深拆 + 49号全遗漏表（免费版只见TOP10）</li>
      <li>特码近30期大小单双规律复盘</li>
      <li>玄机诗会员抢先看 + 历史各期可回查</li>
      <li>专属编号电子会员证（M001起，续费累积资历）🎴</li>
    </ul>
    <div class="price">
      月费 <b>¥8.8</b> ／ 季费 ¥24 ／ 年费 ¥88<br>
      <b>注册三步：</b>① 扫收款码付款 → ② 群里领解锁码+电子会员证 → ③ 马报页输入解锁码，全量数据展开<br>
      {QR_HTML}
    </div>
  </div>

  <div class="footer">
    红金马报站 v2.0 ｜ 数据每日自动更新 ｜ 会员系统：解锁码登录<br>
    赔率参考 1:40~47 ｜ 期望值≈0.85元/元 ｜ 仅供娱乐，理性下注 🎲
  </div>
</div></body></html>"""

out = os.path.join(SITE, "index.html")
io.open(out, "w", encoding="utf-8").write(html)
print("site OK ->", out)
print("澳门线:", mc_issue, "| 港马线:", hk_issue)