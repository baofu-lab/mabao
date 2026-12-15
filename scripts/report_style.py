# -*- coding: utf-8 -*-
"""report_style.py —— 马报共享主题 v2「红金喜庆版」
两版马报（港马/澳门）共用，改这里全局生效。
设计：刊头红金横幅 + 页面三环描边 + 楷体玄机诗 + 立体号码球 + 绛红金字表头
"""

CSS = """
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:"Microsoft YaHei","PingFang SC",sans-serif; background:#7c1420; color:#4a2a18; }

  /* ===== 页面：暖玉底 + 金红三环描边 ===== */
  .page { width:794px; min-height:1123px; margin:0 auto; padding:42px 44px 30px;
    background:
      radial-gradient(1100px 420px at 50% -90px, rgba(240,199,94,.30), transparent 62%),
      linear-gradient(168deg,#fffdf4 0%,#fdf6e3 46%,#f8ead0 100%);
    box-shadow: inset 0 0 0 3px #c8952f, inset 0 0 0 7px #fffdf4,
                inset 0 0 0 9px #a51e22, inset 0 0 0 12px #e8c877,
                inset 0 0 60px rgba(200,149,47,.12); }

  /* ===== 刊头：红金横幅 ===== */
  .masthead { text-align:center; background:linear-gradient(135deg,#b02326 0%,#8f1d21 46%,#7c1420 100%);
    border-radius:14px; padding:20px 16px 16px; position:relative;
    box-shadow:0 3px 10px rgba(124,20,32,.35), inset 0 0 0 2px rgba(240,199,94,.55); }
  .masthead::before, .masthead::after { content:"❖"; position:absolute; top:50%; transform:translateY(-50%); color:#f0c75e; font-size:20px; }
  .masthead::before { left:18px; } .masthead::after { right:18px; }
  .masthead h1 { font-family:"KaiTi","STKaiti","楷体","Microsoft YaHei",serif; font-size:56px; font-weight:bold;
    letter-spacing:16px; color:#ffd75e; text-shadow:0 2px 0 #7c1420, 0 3px 8px rgba(0,0,0,.35); }
  .masthead h1 span { color:#fff3d1; }
  .masthead .edition { font-size:22px; color:#ffd75e; letter-spacing:6px; vertical-align:middle; font-family:"Microsoft YaHei",sans-serif; }
  .masthead .sub { margin-top:9px; font-size:13px; color:#ffe9b0; letter-spacing:2px; }

  /* ===== 上期开奖横幅 ===== */
  .banner { margin:16px 0; background:linear-gradient(120deg,#a51e22,#7c1420); color:#ffe9b0;
    border-radius:10px; padding:14px 18px; display:flex; justify-content:space-between; align-items:center;
    border:1px solid #e8c877; box-shadow:0 2px 8px rgba(124,20,32,.3); }
  .banner .issue { font-size:20px; font-weight:bold; color:#ffd75e; }
  .banner .next { font-size:15px; text-align:right; line-height:1.5; }

  /* ===== 节标题：金边红字+菱形符 ===== */
  h2.sec { margin:20px 0 8px; font-size:19px; color:#8f1d21; border-left:6px solid #c8952f; padding-left:10px; letter-spacing:1px; }
  h2.sec::before { content:"◆ "; color:#d4a017; font-size:15px; }

  /* ===== 号码区容器 ===== */
  .lastdraw, .picks { background:#fffdf6; border:1px solid #e8c877; border-radius:10px; }
  .lastdraw { display:flex; gap:9px; align-items:center; flex-wrap:wrap; padding:13px 15px; box-shadow:0 1px 6px rgba(200,149,47,.18); }
  .picks { padding:8px 14px; }
  .picks > div { display:flex; gap:7px; align-items:center; padding:6px 0; flex-wrap:wrap; border-bottom:1px dashed #ecd9a8; }
  .picks > div:last-child { border-bottom:none; }
  .picks b { width:86px; font-size:14px; flex-shrink:0; color:#8f1d21; }
  .picks small { color:#9a7c55; margin-left:4px; font-size:12px; }

  /* ===== 号码球：立体光泽，特码金环发光 ===== */
  .ball { display:inline-flex; width:40px; height:40px; border-radius:50%; align-items:center; justify-content:center;
    color:#fff; font-weight:bold; font-size:16px; text-shadow:0 1px 2px rgba(0,0,0,.4);
    box-shadow:inset -3px -4px 8px rgba(0,0,0,.28), inset 2px 3px 6px rgba(255,255,255,.35), 0 2px 4px rgba(74,42,24,.25); }
  .ball.red   { background:radial-gradient(circle at 32% 28%,#ff8a7a,#d3352f 55%,#8f1d21); }
  .ball.blue  { background:radial-gradient(circle at 32% 28%,#8ab4ff,#3461d3 55%,#1f3fa0); }
  .ball.green { background:radial-gradient(circle at 32% 28%,#8fe0a0,#2f9e4f 55%,#1f7a34); }
  .ball.sp { outline:3px solid #f0c75e; outline-offset:2px;
    box-shadow:inset -3px -4px 8px rgba(0,0,0,.28), inset 2px 3px 6px rgba(255,255,255,.35), 0 0 10px rgba(240,199,94,.8); }

  /* ===== 解曰 ===== */
  .jiyue { margin-top:8px; background:#fffdf6; border:1px solid #e8c877; border-radius:10px; padding:10px 14px; font-size:12px; color:#7a5c3e; line-height:1.9; }
  .jiyue b { color:#8f1d21; }

  /* ===== 表格：绛红表头金字 + 暖色斑马纹 ===== */
  table { width:100%; border-collapse:collapse; background:#fffdf6; border:1px solid #e8c877; }
  td,th { padding:5px 8px; font-size:14px; border-bottom:1px solid #f3e6c4; text-align:left; }
  th { background:linear-gradient(120deg,#a51e22,#8f1d21); color:#ffd75e; letter-spacing:1px; }
  table tr:nth-child(even) td { background:#fdf7e6; }
  .bar { height:14px; background:linear-gradient(90deg,#f0c75e,#d3352f); border-radius:7px; min-width:6px; box-shadow:inset 0 1px 2px rgba(255,255,255,.4); }
  .cols { display:flex; gap:16px; } .cols > div { flex:1; }

  /* ===== 波色卡 ===== */
  .waveradar { display:flex; gap:10px; margin-top:8px; }
  .wc { flex:1; border-radius:10px; padding:10px; color:#fff; text-align:center; border:1px solid #e8c877; box-shadow:0 2px 6px rgba(74,42,24,.2); }
  .wc.red { background:linear-gradient(135deg,#c22a2a,#8f1d21); } .wc.blue { background:linear-gradient(135deg,#3461d3,#1f3fa0); } .wc.green { background:linear-gradient(135deg,#2f9e4f,#1f7a34); }
  .wc b { font-size:26px; color:#ffd75e; }

  /* ===== 生肖格：金顶红字 ===== */
  .zgrid { display:grid; grid-template-columns:repeat(4,1fr); gap:8px; margin-top:8px; }
  .zcell { background:#fffdf6; border:1px solid #e8c877; border-top:3px solid #c8952f; border-radius:8px; padding:8px; text-align:center; }
  .zcell b { color:#8f1d21; font-size:16px; display:block; }
  .zcell span { font-size:12px; color:#7a5c3e; }

  /* ===== 玄机诗/裁决：楷体红字金框 ===== */
  .poem { margin-top:18px; background:linear-gradient(150deg,#fffbe9,#fdf3d7);
    border:2px solid #c8952f; outline:1px solid #a51e22; outline-offset:3px; border-radius:10px;
    padding:16px 18px; font-family:"KaiTi","STKaiti","楷体",serif; font-size:18px; font-weight:bold;
    line-height:2.0; color:#8f1d21; white-space:pre-line; text-align:center; letter-spacing:1px; }

  /* ===== 页脚红条 ===== */
  .footer { margin-top:18px; background:linear-gradient(120deg,#8f1d21,#7c1420); border-radius:8px;
    padding:9px 14px; font-size:11px; color:#ffe9b0; display:flex; justify-content:space-between; }

  /* ===== 会员门（解锁码） ===== */
  .gate { margin-top:18px; background:#fffdf6; border:2px dashed #c8952f; border-radius:10px; padding:14px 16px; text-align:center; font-size:14px; color:#7a5c3e; line-height:1.8; }
  .gate input { margin:8px 8px 0; padding:7px 12px; border:1px solid #c8952f; border-radius:8px; font-size:14px; width:230px; }
  .gate button { padding:7px 18px; border:none; border-radius:8px; background:linear-gradient(120deg,#b02326,#8f1d21); color:#ffd75e; font-size:14px; font-weight:bold; cursor:pointer; }
  .gate a { color:#8f1d21; }
  #gateMsg { color:#a51e22; font-weight:bold; }

  /* ===== 会员专属数据格 ===== */
  .member-sec h3 { margin:16px 0 6px; font-size:15px; color:#8f1d21; border-left:4px solid #c8952f; padding-left:8px; }
  .omgrid { display:grid; grid-template-columns:repeat(7,1fr); gap:6px; margin-top:8px; }
  .omcell { background:#fffdf6; border:1px solid #e8c877; border-radius:8px; padding:6px 2px; text-align:center; font-size:11px; color:#7a5c3e; }
  .omcell b { display:block; font-size:16px; color:#8f1d21; }
  .omcell.hot { border:2px solid #d3352f; background:#fff3ee; }
  .omcell.cold { border:2px solid #3461d3; background:#eef3ff; }

  /* ===== 手机版（断点640：手机生效，794打印/桌面截图不受影响） ===== */
  @media screen and (max-width:640px) {
    .page { width:100%; min-height:0; padding:22px 12px 18px; }
    .masthead { padding:14px 10px 12px; }
    .masthead h1 { font-size:30px; letter-spacing:6px; }
    .masthead .sub { font-size:11px; letter-spacing:1px; line-height:1.7; }
    .banner { flex-direction:column; gap:6px; text-align:center; }
    .banner .next { text-align:center; }
    h2.sec { font-size:17px; }
    .ball { width:28px; height:28px; font-size:12px; }
    .ball.sp { outline-width:2px; }
    .cols { flex-direction:column; }
    table { width:100%; }
    td,th { padding:4px 5px; font-size:12px; }
    .tscroll { overflow-x:auto; -webkit-overflow-scrolling:touch; }
    .tscroll table { min-width:620px; }
    .omgrid { grid-template-columns:repeat(5,1fr); gap:4px; }
    .omcell b { font-size:14px; }
    .picks > div { gap:4px; }
    .picks b { width:auto; font-size:13px; }
    .gate input { width:150px; }
    .poem { font-size:15px; letter-spacing:0; }
  }

  @media print { body { background:#fff; } .page { margin:0; } }
"""