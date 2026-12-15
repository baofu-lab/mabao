# -*- coding: utf-8 -*-
"""member_gate.py —— 会员门：解锁码注入 + 锁定/展开JS
静态站方案：付费在微信（扫码8.8），登录凭据=解锁码（会员证上有），
状态存浏览器 localStorage；?code=XXXX 链接可直达解锁视图。
"""
import csv, io, json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_codes():
    """members.csv -> {解锁码: {id,name}}（含按编号M001登录的映射）"""
    path = os.path.join(BASE, "members.csv")
    m = {}
    if os.path.exists(path):
        for r in csv.DictReader(io.open(path, encoding="utf-8")):
            c = (r.get("code") or "").strip().upper()
            if c:
                m[c] = {"id": r["id"], "name": r["name"]}
    return m


def codes_script():
    combined = {}
    for c, v in load_codes().items():
        combined[c] = v
        combined[v["id"].upper()] = v          # 也允许用 M001 登录
    return "<script>var CODES=%s;</script>" % json.dumps(combined, ensure_ascii=False)


def gate_html():
    return ('<div id="gate" class="gate">🔒 <b>会员专区</b> · 49号全遗漏表 ／ 热冷全榜 ／ 特码30期走势<br>'
            '付费会员输入解锁码展开全量数据（会员证上有，如 <b>K7F2</b> 或 <b>M0001</b>）<br>'
            '<input id="gateInput" placeholder="输入解锁码" maxlength="12">'
            '<button onclick="tryUnlock()">解 锁</button><span id="gateMsg"></span></div>')


def unlock_js():
    return """<script>
(function(){
  var KEY="mabao_member";
  function named(c){return (c&&CODES)?CODES[String(c).toUpperCase()]:null;}
  function apply(){
    var c=localStorage.getItem(KEY), v=named(c);
    document.querySelectorAll(".member-sec").forEach(function(s){s.style.display=v?"":"none";});
    var g=document.getElementById("gate");
    if(!g) return;
    if(v){ g.innerHTML='🔓 会员 <b>'+v.name+'</b>（'+c+'）已解锁 · <a href="javascript:void(0)" onclick="lockIt()">退出登录</a>'; }
    else if(g.dataset.orig){ g.innerHTML=g.dataset.orig; bind(); }
  }
  function bind(){
    var gi=document.getElementById("gateInput");
    if(gi&&!gi._b){ gi._b=1; gi.addEventListener("keydown",function(e){if(e.key==="Enter")tryUnlock();}); }
  }
  window.tryUnlock=function(){
    var inp=document.getElementById("gateInput");
    var v=inp?named(inp.value):null;
    if(v){ localStorage.setItem(KEY,String(inp.value).trim().toUpperCase()); apply(); }
    else { var m=document.getElementById("gateMsg"); if(m) m.textContent=" ✖ 码不对，看看会员证右下角"; }
  };
  window.lockIt=function(){ localStorage.removeItem(KEY); apply(); };
  var g0=document.getElementById("gate"); if(g0) g0.dataset.orig=g0.innerHTML;
  var p=new URLSearchParams(location.search).get("code");
  if(p&&named(p)) localStorage.setItem(KEY,String(p).toUpperCase());
  bind(); apply();
})();
</script>"""