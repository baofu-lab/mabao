# -*- coding: utf-8 -*-
"""下载港马CSV并查看结构（与macau.csv同schema则复用加载器）"""
import urllib.request, io

url = "https://raw.githubusercontent.com/marksixdata/marksix-draws-dataset/main/data/hkjc.csv"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
data = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
io.open(r"E:\Temp\jieti\暴富项目\hkjc.csv", "w", encoding="utf-8").write(data)
lines = data.strip().split("\n")
print("total lines:", len(lines))
print("HEADER:", lines[0])
for l in lines[1:3]:
    print(l)
print("...")
for l in lines[-2:]:
    print(l)