# -*- coding: utf-8 -*-
"""verify_live.py —— 验证线上站点内容 + 子页面连通性"""
import urllib.request, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = "https://baofu-lab.github.io/mabao/"

def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")

home = get(BASE)
print("首页长度:", len(home))
for k in ("红金马报站", "马报", "预测实验室", "战绩榜", "board.html", "backtest.html", "reports/latest-macau.html", "reports/latest-hk.html", "会员", "¥8.8"):
    print("  %-28s %s" % (k, "✅" if k in home else "❌"))

for sub in ("backtest.html", "board.html", "reports/latest-macau.html", "reports/latest-hk.html"):
    try:
        h = get(BASE + sub)
        gate_ok = ("gateInput" in h and "CODES" in h) if sub.startswith("reports/") else True
        tag = "OK" if ("<title>" in h and len(h) > 2000 and gate_ok) else "SHORT/缺会员门"
        print("%-30s %s (%d bytes)" % (sub, tag, len(h)))
    except Exception as e:
        print("%-30s FAIL %s" % (sub, e))