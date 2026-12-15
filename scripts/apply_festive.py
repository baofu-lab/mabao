# -*- coding: utf-8 -*-
"""apply_festive.py —— 一次性补丁：两版马报接入 report_style.CSS + 刊头换灯笼"""
import io, re

FILES = [r"E:\Temp\jieti\暴富项目\scripts\gen_mabao.py",
         r"E:\Temp\jieti\暴富项目\scripts\gen_mabao_macau.py"]

for path in FILES:
    src = io.open(path, encoding="utf-8").read()
    orig = src
    # 1) 内联样式块 -> {CSS} 插值
    src, n1 = re.subn(r"<style>.*?</style>", "<style>{CSS}</style>", src, count=1, flags=re.S)
    # 2) 引入共享主题
    src, n2 = src.replace('html = f"""<!DOCTYPE html>',
                          'from report_style import CSS\n\nhtml = f"""<!DOCTYPE html>', 1), None
    n2 = 1 if "from report_style import CSS" in src else 0
    # 3) 刊头：马 -> 灯笼
    src, n3 = re.subn(r"马<span>报</span> 🐴", "🏮 马<span>报</span> 🏮", src)
    # 4) 澳门版 small 标签 -> class（样式在主题里）
    src, n4 = re.subn(r'<small style="font-size:22px;color:#8f1d21">', '<small class="edition">', src)
    io.open(path, "w", encoding="utf-8").write(src)
    print("%s : style=%s import=%s lantern=%s edition=%s" % (path.split("\\")[-1], n1, n2, n3, n4))