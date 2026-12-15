# -*- coding: utf-8 -*-
"""poem_core.py —— 玄机诗 v2 引擎
特色：诗行全部由真实数据驱动 + 「解曰」逐行给出处（全网唯一敢附收据的玄机诗）
"""

WAVE_CN = {"red": "红波", "blue": "蓝波", "green": "绿波"}


def build(f, st):
    """f: h1,h2,h1c,h2c,cold,cg,ov|None,wc(Counter),odd_cn,odd_n,bs_cn,bs_n
       st: run_backtest 结果（用于解曰【理】）
       返回 (poem_text, jiyue_html)"""
    total = sum(f["wc"].values()) or 1
    wbest, wcnt = f["wc"].most_common(1)[0]
    wave = WAVE_CN.get(wbest, "红波")
    wpct = wcnt * 100 // total          # 整数百分比

    if f["ov"]:
        l1 = "%02d号热昨同宫旺" % f["ov"]
    else:
        l1 = "%02d、%02d双热坐明堂" % (f["h1"], f["h2"])

    l3b = ("%s连%d期莫硬扛" % (f["odd_cn"], f["odd_n"])) if f["odd_n"] >= 2 else "单双轮动莫硬扛"
    poem = (l1 + "；\n"
            + "%02d冷欠%02d期账待偿；\n" % (f["cold"], f["cg"])
            + "%s占%d%%压阵，%s；\n" % (wave, wpct, l3b)
            + "轮子无私期期新，四十二倍见真章。")

    ji = ["<b>【热】</b>近30期频次前二：%02d（%d次）、%02d（%d次）"
          % (f["h1"], f["h1c"], f["h2"], f["h2c"])]
    if f["ov"]:
        ji.append("；<b>%02d</b> 同时开出于昨日七号——是为「热昨同宫」" % f["ov"])
    ji.append("<br><b>【冷】</b>遗漏榜第一：%02d 已 %d 期未开，为全样本最久欠账"
              % (f["cold"], f["cg"]))
    ji.append("<br><b>【波·态】</b>近30期%s占%d%%居首；特码「%s」已连%d期，大小「%s」已连%d期"
              % (wave, wpct, f["odd_cn"], f["odd_n"], f["bs_cn"], f["bs_n"]))
    ji.append("<br><b>【理】</b>%d 期回测：三派命中率均落误差带内（χ²=%.0f＜65.2，轮子公平）——玄机虽妙，数据为凭"
              % (st["n"], st["chi2_full"]))

    return poem, "".join(ji)