# -*- coding: utf-8 -*-
"""deploy.py —— 日更部署：同步 site/ -> docs/ 并推送 GitHub
用法：python scripts/deploy.py ["提交信息"]
配合 build_site.py 使用：先重建，再部署。
"""
import os, shutil, subprocess, sys
from datetime import date

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(BASE, "docs")
msg = sys.argv[1] if len(sys.argv) > 1 else "马报日更 %s" % date.today().isoformat()

# site/ -> docs/（GitHub Pages 项目站认 docs 目录）
if os.path.isdir(DOCS):
    shutil.rmtree(DOCS)
shutil.copytree(os.path.join(BASE, "site"), DOCS)
print("docs/ 已同步自 site/")


def run(*args):
    r = subprocess.run(args, cwd=BASE, capture_output=True,
                       text=True, encoding="utf-8", errors="ignore")
    print("$", " ".join(str(a) for a in args), "-> exit", r.returncode)
    for line in ((r.stdout or "") + (r.stderr or "")).strip().splitlines()[-4:]:
        print("   ", line)
    return r.returncode


run("git", "add", "-A")
if run("git", "commit", "-m", msg) != 0:
    print("（无新改动，直接推送）")
rc = run("git", "push", "origin", "main")
print("部署完成 ✅" if rc == 0 else "推送失败 ⚠️ 检查网络/授权")