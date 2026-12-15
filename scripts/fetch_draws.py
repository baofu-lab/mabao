# -*- coding: utf-8 -*-
"""抓取2026年六合彩开奖记录 -> draws_2026.json"""
import urllib.request, re, json, io

url = "https://hkdrawnote.com/zh-hans/history/2026/"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")

draws = []
for issue, date, rest in re.findall(r"(\d{2}/\d{3})</td>\s*<td>([\d-]+)</td>(.*?)</tr>", html, re.S):
    # 前7个两位数即 6个正码 + 1个特码（跳过派彩金额列，金额带$或千分位）
    cells = re.findall(r"<td[^>]*>(.*?)</td>", rest, re.S)
    nums = []
    for c in cells:
        plain = re.sub(r"<[^>]+>", " ", c)
        toks = [t for t in re.split(r"[\s·|]+", plain.strip()) if re.fullmatch(r"\d{2}", t)]
        if toks and len(toks) <= 7:
            nums.extend(int(t) for t in toks)
        if len(nums) >= 7:
            break
    if len(nums) == 7:
        draws.append({"issue": issue, "date": date, "main": nums[:6], "special": nums[6]})

draws.sort(key=lambda d: d["date"])
out = r"E:\Temp\jieti\暴富项目\draws_2026.json"
with io.open(out, "w", encoding="utf-8") as f:
    json.dump(draws, f, ensure_ascii=False, indent=1)
print("saved", len(draws), "draws;", draws[0]["issue"], "->", draws[-1]["issue"])
print("latest:", draws[-1])