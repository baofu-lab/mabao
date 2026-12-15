# -*- coding: utf-8 -*-
"""backtest.py —— 澳门马预测流派大回测（2464期真实数据）
策略A 追热：押近30期最热5个号
策略B 守冷：押遗漏最久5个号
策略C 跟昨日：押上一期开出的7个号
对照：理论基准 5/49 = 10.20%（特码命中）
"""
import csv, io, collections, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = r"E:\Temp\jieti\暴富项目"
rows = list(csv.DictReader(io.open(BASE + r"\macau.csv", encoding="utf-8")))
draws = []
for r in rows:
    main = [int(r["n%d" % i]) for i in range(1, 7)]
    draws.append({"issue": r["issue"], "date": r["date"],
                  "main": main, "special": int(r["special"]),
                  "all7": main + [int(r["special"])]})

N = len(draws)
WARM = 30
BASE_P = 5 / 49          # 特码理论命中率（押5个号）
ODDS = 42                # 特码赔率参考中值

hit_hot = hit_om = hit_yday = 0
n_games = 0
repeat_total = 0         # 昨日7号在今日复现个数累计
repeat_hit_games = 0     # 复现>=1个的期数

for t in range(WARM, N):
    prev = draws[t - WARM:t]
    cur7 = set(draws[t]["all7"])
    sp = draws[t]["special"]

    freq = collections.Counter(x for d in prev for x in d["all7"])
    hot5 = set(n for n, _ in sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))[:5])

    om = {}
    for num in range(1, 50):
        gap = 0
        for d in reversed(prev):
            if num in d["all7"]:
                break
            gap += 1
        om[num] = gap
    om5 = set(n for n, _ in sorted(om.items(), key=lambda kv: (-kv[1], kv[0]))[:5])

    yday7 = set(draws[t - 1]["all7"])

    if sp in hot5: hit_hot += 1
    if sp in om5: hit_om += 1
    if sp in yday7: hit_yday += 1
    rep = len(cur7 & yday7)
    repeat_total += rep
    if rep >= 1: repeat_hit_games += 1
    n_games += 1

def pct(x): return x * 100 / n_games

print("=" * 62)
print("澳门马预测流派回测 | %d期 (%s ~ %s)" % (n_games, draws[WARM]["date"], draws[-1]["date"]))
print("=" * 62)
print("策略A 追热(近30期热5)   特码命中 %5.2f%%  (基准 %.2f%%)" % (pct(hit_hot), BASE_P * 100))
print("策略B 守冷(遗漏最久5)   特码命中 %5.2f%%  (基准 %.2f%%)" % (pct(hit_om), BASE_P * 100))
print("策略C 跟昨日(上期7号)   特码命中 %5.2f%%  (基准 1/7=14.29%%)" % pct(hit_yday))
print("-" * 62)
print("昨日号码今日复现：平均 %.3f 个/期 (理论 7x7/49 = 1.000)" % (repeat_total / n_games))
print("至少复现1个的期数占比：%.2f%%" % (repeat_hit_games * 100 / n_games))
print("-" * 62)

# 每注5元(5个号各1元)押特码42倍的期望回收率
for name, h in (("追热", hit_hot), ("守冷", hit_om)):
    p = h / n_games
    print("%s策略 EV：投5元回收期望 %.2f 元 (回收率 %.1f%%)" % (name, p * ODDS, p * ODDS / 5 * 100))

# 卡方均匀性检验（特码，全期+近500期）
def chi2(subset):
    cnt = collections.Counter(d["special"] for d in subset)
    exp = len(subset) / 49
    return sum((cnt.get(n, 0) - exp) ** 2 / exp for n in range(1, 50))

for label, subset in (("全期2464期", draws), ("近500期", draws[-500:])):
    s = chi2(subset)
    print("卡方检验(%s): χ²=%.1f  自由度48  95%%临界值65.2  -> %s" %
          (label, s, "均匀✅" if s < 65.2 else "有偏⚠️"))

# 特码频率最高的号码（全期）
cnt = collections.Counter(d["special"] for d in draws)
top5 = cnt.most_common(5)
bot5 = sorted(cnt.items(), key=lambda kv: kv[1])[:5]
print("全期特码之王:", ["%02d(%d次)" % x for x in top5])
print("全期特码最冷:", ["%02d(%d次)" % x for x in bot5])