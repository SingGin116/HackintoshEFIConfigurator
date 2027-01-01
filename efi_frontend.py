# efi_frontend.py — 前端 HTML 嵌入模块

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hackintosh EFI Configurator v2</title>
<link rel="icon" type="image/png" href="/Image/logo-64.png">
<style>*{box-sizing:border-box;margin:0;padding:0}
/* 统一线图标：一套 lucide 风格符号，16px / 1.5 描边 / currentColor */
.i{width:16px;height:16px;flex-shrink:0;stroke:currentColor;fill:none;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;vertical-align:-3px;margin-right:8px}
.card h2 .i,.btn .i,.ni .ic{margin-right:0}
/* ── 设计令牌 ───────────────────────────────────────────────
   unslop: 单一 tinted 中性 ramp / 三档文字 / 单一 accent / 4px 网格
   动画沿用 emil-design-eng / apple-design（缓动、时长、具名 transition 原样保留）
   CJK: 中文族优先、line-break:strict、无斜体、小字零字距 */
:root{
  /* 缓动曲线 */
  --ease-out:cubic-bezier(0.23,1,0.32,1);
  --ease-in-out:cubic-bezier(0.77,0,0.175,1);
  --ease-drawer:cubic-bezier(0.32,0.72,0,1);
  --ease-toast:ease;
  /* 时长令牌 */
  --dur-press:140ms;
  --dur-ui:180ms;
  --dur-toast:400ms;
  --dur-theme:220ms;
  /* 半透明阴影（层级） */
  --shadow-sm:0 1px 2px rgba(0,0,0,.24);
  --shadow-md:0 4px 14px rgba(0,0,0,.28);
  --shadow-lg:0 12px 32px rgba(0,0,0,.36);
  --ring:0 0 0 3px rgba(0,212,170,.18);
  /* 字体：中文优先 + 等宽伙伴（CJK 规则） */
  --font-ui:"Noto Sans SC","PingFang SC","Microsoft YaHei",'Segoe UI',system-ui,sans-serif;
  --mono:"JetBrains Mono","Cascadia Code",Consolas,"Noto Sans SC",monospace;
  /* ── 中性 ramp（ink 深色默认）：chrome 全中性，丰富度留给内容 ── */
  --bg:#0b0d14;--bg2:#11141c;--bg3:#07080d;--bg4:#1a1e28;--bg5:#07080d;
  --border:rgba(238,240,245,.08);--border2:rgba(238,240,245,.06);
  --text:#eef0f5;--text2:#a3a9b8;--text3:#7a8296;--text4:var(--text3);--text5:var(--text2);
  --accent:#00d4aa;--accent2:#00b899;--acc:var(--accent);--on-accent:#07120e;
  --danger:#e5484d;--warn:#d6a94a;--ok:#4cc38a;--info:#8ab4d8;
  --warn-bg:#171711;--warn-text:var(--warn);
  --info-bg:#101820;--info-text:var(--info);
  --head-bg:var(--bg2);
  --sb-bg:var(--bg3);
  --input-bg:var(--bg);
  --card-shadow:var(--shadow-sm);
  --scroll-track:var(--bg);--scroll-thumb:var(--bg4);
  /* 日志/代码块 */
  --lb-bg:#07080d;--lb-text:var(--text2);--lb-warn:var(--warn);--lb-err:var(--danger);
  /* plist 树 */
  --plist-bg:#07080d;--plist-border:var(--border);
  --blue-hl:var(--accent);
  --mvc-bg:var(--bg2);--mvc-border-sel:var(--accent);--mvc-border-idle:var(--border);
  --ok-bg:#101a15;--ok-text:var(--ok);
  --hc-err-bg:#1c1214;--hc-warn-bg:#171711;--hc-info-bg:#101820;
}
[data-theme="light"]{
  --shadow-sm:0 1px 2px rgba(16,24,40,.06);
  --shadow-md:0 4px 14px rgba(16,24,40,.10);
  --shadow-lg:0 12px 32px rgba(16,24,40,.16);
  --ring:0 0 0 3px rgba(0,168,130,.16);
  --bg:#f5f7fa;--bg2:#ffffff;--bg3:#eff2f7;--bg4:#eceff4;--bg5:#eff2f7;
  --border:rgba(17,24,39,.09);--border2:rgba(17,24,39,.06);
  --text:#111827;--text2:#4b5565;--text3:#6b7487;--text4:var(--text3);--text5:var(--text2);
  --accent:#007f66;--accent2:#006b56;--acc:var(--accent);--on-accent:#ffffff;
  --danger:#c0392b;--warn:#8a6316;--ok:#167a4a;--info:#1a6abf;
  --warn-bg:#fbf6e8;--warn-text:var(--warn);
  --info-bg:#eef4fb;--info-text:var(--info);
  --head-bg:var(--bg2);
  --sb-bg:var(--bg3);
  --input-bg:#ffffff;
  --card-shadow:var(--shadow-sm);
  --scroll-track:var(--bg3);--scroll-thumb:#cbd2dd;
  --lb-bg:#f4f6f8;--lb-text:var(--text2);--lb-warn:var(--warn);--lb-err:var(--danger);
  --plist-bg:#f4f6f8;--plist-border:var(--border);
  --blue-hl:var(--accent);
  --mvc-bg:var(--bg3);--mvc-border-sel:var(--accent);--mvc-border-idle:var(--border);
  --ok-bg:#e9f5ee;--ok-text:var(--ok);
  --hc-err-bg:#fbeeec;--hc-warn-bg:#fbf6e8;--hc-info-bg:#eef4fb;
}
body{font-family:var(--font-ui);font-optical-sizing:auto;background:var(--bg);color:var(--text);min-height:100vh;
  line-height:1.6;letter-spacing:0;line-break:strict;font-variant-numeric:tabular-nums;
  transition:background-color var(--dur-theme) var(--ease-out),color var(--dur-theme) var(--ease-out)}
header{background:var(--head-bg);height:56px;padding:0 24px;border-bottom:1px solid var(--border);display:flex;align-items:center;gap:12px}
header h1{font-size:1.125rem;font-weight:600;color:var(--text);letter-spacing:0;line-height:1.3;text-wrap:balance}
.bv{color:var(--text3);font-family:var(--mono);font-size:.75rem;font-weight:400;border:1px solid var(--border);border-radius:4px;padding:4px 8px}
.bg{color:var(--accent);font-family:var(--mono);font-size:.75rem;font-weight:400;border:1px solid var(--border);border-radius:4px;padding:4px 8px}
.layout{display:flex;height:calc(100vh - 56px)}
.sidebar{width:256px;min-height:0;background:var(--bg3);border-right:1px solid var(--border);padding:8px 0 48px 0;flex-shrink:0;overflow-y:auto}
.ng{padding:4px 16px;font-family:var(--mono);font-size:.75rem;color:var(--text3);letter-spacing:0;margin-top:24px}
.ng+.ni{margin-top:8px}
.ni{display:flex;align-items:center;gap:8px;min-height:36px;padding:4px 16px;cursor:pointer;user-select:none;-webkit-user-select:none;color:var(--text2);font-size:.875rem;border-left:3px solid transparent;
  transition:background-color var(--dur-ui) var(--ease-out),color var(--dur-ui) var(--ease-out),border-left-color var(--dur-ui) var(--ease-out)}
.ni:hover{background:var(--bg4);color:var(--text);border-left-color:var(--border)}
.ni.active{background:var(--bg4);color:var(--text);border-left-color:var(--accent)}
.ni .ic{width:16px;height:16px;flex-shrink:0;stroke:currentColor;fill:none;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;color:var(--text3)}
.ni.active .ic{color:var(--accent)}
.main{flex:1;min-height:0;overflow-y:auto;padding:24px}
.card{background:var(--bg2);border:1px solid var(--border);border-radius:12px;padding:20px;margin-bottom:16px;box-shadow:var(--card-shadow)}
.card h2{font-size:.875rem;font-weight:600;color:var(--text);margin-bottom:12px;display:flex;align-items:center;gap:8px;letter-spacing:0}
.card h2 .i,.card h3 .i{width:16px;height:16px;flex-shrink:0;stroke:currentColor;fill:none;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;color:var(--text3)}
.tc{display:none}.tc.active{display:block}
/* 按钮：明确属性 + 按压反馈 */
.btn{display:inline-flex;align-items:center;gap:8px;padding:8px 16px;border:1px solid var(--border);border-radius:8px;cursor:pointer;font-size:.875rem;font-weight:500;font-family:inherit;line-height:1.25;white-space:nowrap;text-align:center;
  transition:transform var(--dur-press) var(--ease-out),background-color var(--dur-ui) var(--ease-out),color var(--dur-ui) var(--ease-out)}
.btn:not(:disabled):active{transform:scale(.97)}
.btn .i{width:16px;height:16px;flex-shrink:0;stroke:currentColor;fill:none;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}
.bp{background:var(--accent);color:var(--on-accent);border-color:transparent;box-shadow:var(--shadow-sm)}.bp:hover{background:var(--accent2)}
.bd{background:transparent;color:var(--danger);border-color:var(--border)}.bd:hover{background:var(--hc-err-bg)}
.bs{background:var(--bg4);color:var(--text2);border-color:var(--border)}.bs:hover{background:var(--bg3);color:var(--text)}
.bw{background:transparent;color:var(--warn);border-color:var(--border)}.bw:hover{background:var(--warn-bg)}
.bi{background:transparent;color:var(--info);border-color:var(--border)}.bi:hover{background:var(--info-bg)}
.sm{padding:4px 8px;font-size:.75rem}
.btn.sm .i{width:14px;height:14px}
.btn.sm.ico{padding:4px;width:28px;height:28px;justify-content:center}
.btn:focus-visible{outline:none;box-shadow:var(--ring)}
.btn:disabled{opacity:.4;cursor:not-allowed}
input,select,textarea{background:var(--input-bg);border:1px solid var(--border);color:var(--text);border-radius:8px;padding:8px 12px;font-size:.875rem;font-family:inherit;width:100%;
  transition:border-color var(--dur-ui) var(--ease-out),box-shadow var(--dur-ui) var(--ease-out),background-color var(--dur-theme) var(--ease-out)}
input:focus,select:focus,textarea:focus{outline:none;border-color:var(--accent);box-shadow:var(--ring)}
label{font-size:.75rem;color:var(--text3);display:block;margin-bottom:4px;font-family:var(--mono)}
.fr{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px}
.fr3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;margin-bottom:12px}
.fg{margin-bottom:12px}
.g2{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px}
.g3{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:8px}
.ic-card{background:var(--bg3);border:1px solid var(--border);border-radius:8px;padding:16px;display:flex;flex-direction:column;gap:8px}
.ic-card h3{font-size:.875rem;font-weight:500;color:var(--text);display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.ic-card p{font-size:.75rem;color:var(--text3);flex:1;line-height:1.6}
.ic-card .sub{font-size:.75rem;color:var(--text3);font-family:var(--mono)}
/* 签名细节：等宽 keycap 承载 plist 键名与元信息，安静无发光 */
.BI,.BM,.BR{font-family:var(--mono);font-size:.75rem;font-weight:400;background:var(--bg4);border:1px solid var(--border);border-radius:4px;padding:0 4px}
.BI{color:var(--accent)}.BM{color:var(--danger)}.BR{color:var(--warn)}
.pw{background:var(--bg4);border-radius:4px;height:6px;overflow:hidden;margin:4px 0}
.pb{height:100%;background:var(--accent);border-radius:4px;transition:width var(--dur-ui) var(--ease-out)}
.tree{font-family:var(--mono);font-size:.75rem;color:var(--text2);line-height:1.7}
.ti{padding:4px 0 4px 16px;border-left:1px solid var(--border)}
.td{color:var(--text2)}.tf{color:var(--text3)}
.lb{background:var(--lb-bg);border:1px solid var(--plist-border);border-radius:8px;padding:12px;font-family:var(--mono);font-size:.75rem;line-height:1.6;height:280px;overflow-y:auto;color:var(--lb-text)}
.lb .lW{color:var(--lb-warn)}.lb .lE{color:var(--lb-err)}.lb .lI{color:var(--lb-text)}
/* plist 值类型色：内容内的「moment」，每种颜色都有含义，chrome 保持中性 */
.pk{font-family:var(--mono);color:var(--text);background:var(--bg4);border:1px solid var(--border);border-radius:4px;padding:0 4px}
.pv{color:var(--text2)}.pt{color:var(--ok)}.pf{color:var(--danger)}.pd{color:var(--text3)}
.ps{margin-left:16px}
#tc{position:fixed;top:16px;right:16px;z-index:9999;display:flex;flex-direction:column;gap:8px}
/* toast：用可中断的 transition 而非 keyframes；从右侧进，与右侧定位一致 */
.t{background:var(--bg2);border:1px solid var(--border);border-radius:8px;padding:8px 16px;font-size:.875rem;max-width:320px;
  box-shadow:var(--shadow-md);opacity:1;transform:translateX(0);
  transition:transform var(--dur-toast) var(--ease-toast),opacity var(--dur-toast) var(--ease-toast)}
@starting-style{.t{opacity:0;transform:translateX(30px)}}
.t.success{border-color:var(--ok);color:var(--ok)}
.t.error{border-color:var(--danger);color:var(--danger)}
.t.warn{border-color:var(--warn);color:var(--warn)}
.tag{background:var(--bg4);border:1px solid var(--border);border-radius:4px;padding:4px 8px;font-size:.75rem;font-family:var(--mono);color:var(--text2);cursor:pointer;display:inline-block;
  transition:background-color var(--dur-ui) var(--ease-out)}
.tag:hover{background:var(--bg3)}
.dv{border:none;border-top:1px solid var(--border);margin:16px 0}
.sb{position:fixed;bottom:0;left:0;right:0;background:var(--sb-bg);border-top:1px solid var(--border2);padding:4px 16px;font-size:.75rem;font-family:var(--mono);color:var(--text3);display:flex;gap:16px}
.sb span{color:var(--text)}
.aw{background:var(--warn-bg);border:1px solid var(--border);border-left:3px solid var(--warn);border-radius:8px;padding:12px 16px;color:var(--warn);font-size:.875rem;margin-bottom:12px}
.ai{background:var(--info-bg);border:1px solid var(--border);border-left:3px solid var(--info);border-radius:8px;padding:12px 16px;color:var(--info);font-size:.875rem;margin-bottom:12px}
table.dt{width:100%;border-collapse:collapse;font-size:.75rem;font-family:var(--mono);font-variant-numeric:tabular-nums}
table.dt th{color:var(--text3);font-weight:400;text-align:left;padding:8px;border-bottom:1px solid var(--border)}
table.dt td{padding:8px;border-bottom:1px solid var(--border2);color:var(--text2);vertical-align:top}
table.dt td:first-child{color:var(--text);white-space:nowrap}
.ci{display:flex;align-items:center;gap:8px;cursor:pointer;color:var(--text2);font-size:.875rem;background:var(--bg3);border:1px solid var(--border);padding:8px 12px;border-radius:8px}
.ci input[type=checkbox]{width:auto;accent-color:var(--accent)}
/* 主题切换按钮 */
#theme-btn{margin-left:auto;background:var(--bg4);border:1px solid var(--border);color:var(--text2);border-radius:8px;padding:4px 12px;cursor:pointer;font-size:.75rem;font-family:var(--mono);display:flex;align-items:center;gap:8px;
  transition:transform var(--dur-press) var(--ease-out),border-color var(--dur-ui) var(--ease-out),color var(--dur-ui) var(--ease-out)}
#theme-btn:active{transform:scale(.97)}
#theme-btn:hover{border-color:var(--accent);color:var(--text)}
::-webkit-scrollbar{width:8px;height:8px}
::-webkit-scrollbar-track{background:var(--scroll-track)}
::-webkit-scrollbar-thumb{background:var(--scroll-thumb);border-radius:4px}
@media(max-width:680px){.layout{flex-direction:column;height:auto}.sidebar{width:100%;border-right:none;display:flex;overflow-x:auto;padding:0;border-bottom:1px solid var(--border)}.ng{display:none}.ni{flex-direction:column;gap:4px;padding:8px 12px;font-size:.75rem;border-left:none;border-bottom:3px solid transparent;white-space:nowrap}.ni.active{border-bottom-color:var(--accent);border-left:none}.main{padding:16px}}
/* ── 鸣谢卡片 ── */
.credit-card{background:var(--bg3);border:1px solid var(--border);border-radius:12px;padding:20px 16px;display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center;
  transition:border-color var(--dur-ui) var(--ease-out),box-shadow var(--dur-ui) var(--ease-out)}
.credit-card:hover{border-color:var(--text3);box-shadow:var(--shadow-md)}
.credit-avatar{width:72px;height:72px;border-radius:12px;object-fit:cover;border:1px solid var(--border)}
.credit-name{font-size:.875rem;font-weight:600;color:var(--text);letter-spacing:0}
.credit-desc{font-size:.75rem;color:var(--text3);line-height:1.6}
.credit-link{font-size:.75rem;font-family:var(--mono);color:var(--accent);text-decoration:none;word-break:break-all}
.credit-link:hover{text-decoration:underline}
/* 触屏设备不触发 hover 动效（apple-design: 触屏 tap 会误触发 sticky hover） */
@media (hover:hover) and (pointer:fine){
  .ci{transition:background-color var(--dur-ui) var(--ease-out)}
  .ci:hover{background:var(--bg4)}
}
/* 减少动态效果：保留透明度/颜色过渡，去掉位移与缩放 */
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{scroll-behavior:auto!important}
  .btn:not(:disabled):active,#theme-btn:active{transform:none}
  .t{transition:opacity 200ms ease}
  @starting-style{.t{opacity:0;transform:none}}
  .ni,.btn,input,select,textarea,#theme-btn,.credit-card,.tag,.pb{transition-duration:.01ms}
}
/* ── 选择框：自定义下拉（原生 select 保留为逻辑载体，隐藏但可读写） ── */
.hs{position:relative;display:block;width:100%;font-family:inherit}
.hs-native{position:absolute!important;inset:0;width:100%!important;height:100%!important;opacity:0;pointer-events:none;z-index:-1}
.hs-trigger{display:flex;align-items:center;gap:8px;width:100%;padding:8px 12px;background:var(--input-bg);color:var(--text);border:1px solid var(--border);border-radius:8px;cursor:pointer;font-family:inherit;font-size:.875rem;font-weight:400;line-height:1.25;text-align:left;
  transition:border-color var(--dur-ui) var(--ease-out),box-shadow var(--dur-ui) var(--ease-out),background-color var(--dur-theme) var(--ease-out)}
.hs-trigger:focus-visible{outline:none;border-color:var(--accent);box-shadow:var(--ring)}
.hs-open .hs-trigger{border-color:var(--accent);box-shadow:var(--ring)}
.hs-label{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hs-label.ph,.hs-empty{color:var(--text3)}
.hs-caret{width:16px;height:16px;flex-shrink:0;stroke:var(--text3);fill:none;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;
  transition:transform var(--dur-ui) var(--ease-out)}
.hs-open .hs-caret{transform:rotate(180deg)}
.hs.is-disabled{opacity:.4}
.hs.is-disabled .hs-trigger{cursor:not-allowed}
.hs-panel{display:none;position:absolute;top:calc(100% + 4px);left:0;min-width:100%;max-width:min(420px,90vw);max-height:280px;overflow-y:auto;padding:4px;background:var(--bg2);border:1px solid var(--border);border-radius:8px;box-shadow:var(--shadow-md);z-index:60}
.hs-open .hs-panel{display:block;opacity:1;transform:translateY(0);
  transition:opacity var(--dur-ui) var(--ease-out),transform var(--dur-ui) var(--ease-out)}
@starting-style{.hs-open .hs-panel{opacity:0;transform:translateY(-4px)}}
.hs-opt{display:flex;align-items:center;gap:8px;min-height:32px;padding:4px 8px;border-radius:4px;cursor:pointer;font-size:.875rem;color:var(--text2);line-height:1.25}
.hs-opt.cur{background:var(--bg4);color:var(--text)}
.hs-check{width:14px;height:14px;flex-shrink:0;stroke:currentColor;fill:none;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;opacity:0}
.hs-opt.sel .hs-check{opacity:1}
.hs-txt{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hs-opt.sel{color:var(--accent)}
@media (hover:hover) and (pointer:fine){
  .hs-opt:hover,.hs-opt.cur{background:var(--bg4);color:var(--text)}
  .hs-trigger:hover{border-color:var(--accent)}
}
@media (prefers-reduced-motion:reduce){
  .hs-trigger,.hs-caret,.hs-open .hs-panel{transition-duration:.01ms}
  .hs-open .hs-caret{transform:none}
  @starting-style{.hs-open .hs-panel{opacity:0;transform:none}}
}
/* ── A: 内容限宽 + 卡片标题层级 + 系统状态指标化 ── */
.tc.active{max-width:1080px;margin:0 auto}
.card h2{padding-bottom:12px;border-bottom:1px solid var(--border)}
#si-dir,#si-free,#si-py,#si-kexts,#si-efis,#si-acpi{
  border:0;background:transparent;box-shadow:none;border-radius:0;padding:0;
  font-family:var(--mono);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#si-free,#si-py{font-size:1rem;color:var(--text);line-height:1.5}
#si-dir{font-size:.8rem;color:var(--text3);line-height:1.5}
#si-kexts,#si-efis,#si-acpi{font-size:1.5rem;font-weight:600;color:var(--text);line-height:1.3}
#si-dir:focus,#si-free:focus,#si-py:focus,#si-kexts:focus,#si-efis:focus,#si-acpi:focus{box-shadow:var(--ring)}
#theme-btn{width:32px;height:32px;padding:0;justify-content:center}
#theme-btn .i{width:18px;height:18px;flex-shrink:0;stroke:currentColor;fill:none;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;margin:0;vertical-align:middle}
/* ── B: 侧栏筛选 + 分组折叠 ── */
#nav-filter{position:sticky;top:0;z-index:2;display:block;width:calc(100% - 24px);margin:4px 12px 12px;padding:6px 10px;font-size:.8rem}
.ng{display:flex;align-items:center;justify-content:space-between;cursor:pointer;user-select:none}
.ng:hover{color:var(--text2)}
.ng::after{content:"";width:6px;height:6px;flex-shrink:0;border-right:1.5px solid var(--text3);border-bottom:1.5px solid var(--text3);transform:rotate(45deg);
  transition:transform var(--dur-ui) var(--ease-out)}
.ng.collapsed::after{transform:rotate(-45deg)}
.ni.nav-hidden,.ng.nav-hidden{display:none}
@media(max-width:680px){
  .ng,.ng::after,#nav-filter{display:none}
}
@media (prefers-reduced-motion:reduce){
  .ng::after{transition-duration:.01ms}
}
/* ── 品牌图标 ── */
.brand{width:28px;height:28px;border-radius:7px;flex-shrink:0;display:block}
/* ── Liquid Glass：半透明材质 + 环境折射 + 边缘高光 + 圆滑控件 ──
   纯追加覆盖，原有动画声明与 JS 逻辑零改动 */
:root{
  --glass-blur:blur(18px) saturate(160%);
  --glass-btn-blur:blur(8px) saturate(140%);
  --glass-surface:rgba(22,26,36,.62);
  --glass-chrome:rgba(15,18,26,.62);
  --glass-side:rgba(12,15,22,.56);
  --glass-float:rgba(28,33,44,.80);
  --glass-input:rgba(255,255,255,.045);
  --glass-btn:rgba(255,255,255,.07);
  --glass-btn-faint:rgba(255,255,255,.03);
  --glass-border:rgba(255,255,255,.12);
  --glass-hi:rgba(255,255,255,.13);
  --glass-hi-grad:rgba(255,255,255,.09);
  --glass-hi-bp:rgba(255,255,255,.16);
  --glass-nav-hover:rgba(255,255,255,.055);
  --glass-nav-active:rgba(0,212,170,.13);
  --glass-nav-border:rgba(0,212,170,.30);
  --glass-shadow:0 10px 30px rgba(0,0,0,.26);
  --glass-glow-a:rgba(0,212,170,.10);
  --glass-glow-b:rgba(94,124,226,.09);
}
[data-theme="light"]{
  --glass-surface:rgba(255,255,255,.66);
  --glass-chrome:rgba(255,255,255,.72);
  --glass-side:rgba(247,249,253,.62);
  --glass-float:rgba(255,255,255,.86);
  --glass-input:rgba(255,255,255,.55);
  --glass-btn:rgba(255,255,255,.62);
  --glass-btn-faint:rgba(255,255,255,.30);
  --glass-border:rgba(255,255,255,.85);
  --glass-hi:rgba(255,255,255,.50);
  --glass-hi-grad:rgba(255,255,255,.14);
  --glass-hi-bp:rgba(255,255,255,.28);
  --glass-nav-hover:rgba(255,255,255,.55);
  --glass-nav-active:rgba(0,127,102,.10);
  --glass-nav-border:rgba(0,127,102,.22);
  --glass-shadow:0 10px 30px rgba(16,24,40,.09);
  --glass-glow-a:rgba(0,127,102,.08);
  --glass-glow-b:rgba(90,130,220,.07);
}
/* 环境光晕：给玻璃层背后一层可折射的柔和底色，固定不随内容滚动 */
body{background-image:radial-gradient(1100px 620px at 8% -12%,var(--glass-glow-a),transparent 62%),
                      radial-gradient(900px 700px at 102% 8%,var(--glass-glow-b),transparent 60%);
  background-attachment:fixed}
/* 大面积玻璃：chrome + 卡片 + 浮层 */
header,.sb{background:var(--glass-chrome);border-color:var(--glass-border);
  -webkit-backdrop-filter:var(--glass-blur);backdrop-filter:var(--glass-blur)}
header{box-shadow:inset 0 -1px 0 var(--glass-hi)}
.sidebar{background:var(--glass-side);border-right-color:var(--glass-border);
  -webkit-backdrop-filter:var(--glass-blur);backdrop-filter:var(--glass-blur)}
.card{background:var(--glass-surface);border-color:var(--glass-border);border-radius:20px;
  box-shadow:inset 0 1px 0 var(--glass-hi),var(--glass-shadow);
  -webkit-backdrop-filter:var(--glass-blur);backdrop-filter:var(--glass-blur)}
.card h2{border-bottom-color:var(--glass-border)}
.hs-panel,.t{background:var(--glass-float);border-color:var(--glass-border);border-radius:14px;
  box-shadow:inset 0 1px 0 var(--glass-hi),var(--glass-shadow);
  -webkit-backdrop-filter:var(--glass-blur);backdrop-filter:var(--glass-blur)}
/* 按钮：胶囊 + 镜面渐变 + 内高光 */
.btn{border-radius:999px;
  background-image:linear-gradient(180deg,var(--glass-hi-grad),transparent 60%);
  box-shadow:inset 0 1px 0 var(--glass-hi),var(--shadow-sm);
  -webkit-backdrop-filter:var(--glass-btn-blur);backdrop-filter:var(--glass-btn-blur)}
.btn.bs{background-color:var(--glass-btn)}
.btn.bd,.btn.bw,.btn.bi{background-color:var(--glass-btn-faint)}
.btn.bs:hover{background-color:var(--glass-btn);color:var(--text)}
.btn.bd:hover,.btn.bw:hover,.btn.bi:hover{background-color:var(--glass-btn)}
.bp:hover,.bs:hover,.bd:hover,.bw:hover,.bi:hover{background-image:linear-gradient(180deg,var(--glass-hi-grad),transparent 60%)}
/* 主按钮：实色 accent，只留 1px 细高光，避免大面积镜面渐变形成「果冻条」 */
.btn.bp{background-image:none;box-shadow:inset 0 1px 0 var(--glass-hi-bp),var(--shadow-sm);
  -webkit-backdrop-filter:none;backdrop-filter:none}
.btn.bp:hover{background-image:none}
.btn.sm.ico{border-radius:50%}
#theme-btn{border-radius:50%}
/* 其余控件圆滑 */
input,select,textarea,.hs-trigger{border-radius:12px;background-color:var(--glass-input)}
#nav-filter{border-radius:999px}
.hs-opt{border-radius:8px}
.tag,.bv,.bg{border-radius:999px}
.ic-card,.ci,.lb,.credit-card,.aw,.ai{border-radius:14px}
.credit-avatar{border-radius:16px}
/* 侧栏功能键：圆滑胶囊 + 玻璃选中态（折叠/筛选逻辑不变） */
.ni{margin:2px 10px;padding:4px 12px;border-radius:10px;border-left-color:transparent}
.ng+.ni{margin-top:8px}
.ni:hover{border-left-color:transparent;background:var(--glass-nav-hover)}
.ni.active{border-left-color:transparent;background:var(--glass-nav-active);
  box-shadow:inset 0 0 0 1px var(--glass-nav-border),inset 0 1px 0 var(--glass-hi)}
.ng{margin:20px 10px 4px;padding:4px 12px;border-radius:8px}
.ng:hover{background:var(--glass-nav-hover)}
#nav-filter{margin:4px 10px 12px}
@media(max-width:680px){
  .ni{margin:0 4px;border-radius:10px}
  .ng+.ni{margin-top:0}
  .ni.active{box-shadow:inset 0 0 0 1px var(--glass-nav-border)}
}
/* 下拉浮层：backdrop-filter 让每张卡片成为独立层叠上下文，面板 z-index 只在本卡片内有效，
   后续卡片会按 DOM 顺序盖住它。打开时提升所属卡片，并让 chrome 始终在最上。 */
.card:has(.hs-open){position:relative;z-index:70}
header{position:relative;z-index:80}
.sb{z-index:80}
/* 浮层菜单要压住背后文字，半透明玻璃底会与下方卡片内容叠字影响可读性 */
.hs-panel{background:rgba(26,30,40,.97)}
[data-theme="light"] .hs-panel{background:rgba(255,255,255,.97)}
/* ── unslop polish（第二轮：沿用既有方向，只收敛审计发现的离群处） ── */
/* Color：选中态边框从 .30 降到 .18，让青绿只留在图标与主键 */
:root{--glass-nav-border:rgba(0,212,170,.18)}
[data-theme="light"]{--glass-nav-border:rgba(0,127,102,.14)}
/* Layout：窄屏状态栏单行对齐，长路径省略而非竖排 */
@media(max-width:680px){
  .sb{gap:8px;padding:4px 12px}
  .sb > div{white-space:nowrap;min-width:0;overflow:hidden;text-overflow:ellipsis}
  .sb > div:last-child{flex:1}
}
/* 卡片透光：浅色主题降低白色填充，让环境光晕经玻璃层折射出层次 */
[data-theme="light"]{
  --glass-surface:rgba(255,255,255,.34);
  --glass-chrome:rgba(255,255,255,.60);
  --glass-side:rgba(247,249,253,.46);
  --glass-border:rgba(255,255,255,.70);
  --glass-hi:rgba(255,255,255,.85);
  --glass-shadow:0 12px 32px rgba(16,24,40,.07);
  --glass-glow-a:rgba(0,140,116,.14);
  --glass-glow-b:rgba(90,130,220,.12);
}
[data-theme="light"] .card{
  -webkit-backdrop-filter:blur(26px) saturate(180%);
  backdrop-filter:blur(26px) saturate(180%);
  box-shadow:inset 0 1px 0 var(--glass-hi),inset 0 -1px 0 rgba(16,24,40,.035),inset 0 0 0 1px rgba(16,24,40,.05),var(--glass-shadow)
}
</style>
</head>
<body>
<svg xmlns="http://www.w3.org/2000/svg" style="position:absolute;width:0;height:0;overflow:hidden" aria-hidden="true"><defs>
<symbol id="i-chart" viewBox="0 0 24 24"><path d="M4 20V4M4 20h16"/><path d="M8 16l4-4 3 3 5-6"/></symbol>
<symbol id="i-zap" viewBox="0 0 24 24"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></symbol>
<symbol id="i-folder" viewBox="0 0 24 24"><path d="M3 6h6l2 2h10v11H3z"/></symbol>
<symbol id="i-folder-open" viewBox="0 0 24 24"><path d="M3 8V6h6l2 2h9v3M3 8l2 11h16l-2-8H6"/></symbol>
<symbol id="i-folder-tree" viewBox="0 0 24 24"><path d="M3 6h6l2 2h10v3M3 6v13h18M7 19v-6h6"/></symbol>
<symbol id="i-clipboard" viewBox="0 0 24 24"><rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V2h6v2M9 10h6M9 14h6"/></symbol>
<symbol id="i-package" viewBox="0 0 24 24"><path d="M12 2 3 7v10l9 5 9-5V7z"/><path d="M3 7l9 5 9-5M12 12v10"/></symbol>
<symbol id="i-wrench" viewBox="0 0 24 24"><path d="M20 6a6 6 0 0 1-8.5 7.5L6 19l-2-2 5.5-5.5A6 6 0 0 1 17 3l-3 3 2 2 3-3z"/></symbol>
<symbol id="i-plug" viewBox="0 0 24 24"><path d="M9 2v6M15 2v6M6 8h12v3a6 6 0 0 1-12 0zM12 17v5"/></symbol>
<symbol id="i-monitor" viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4"/></symbol>
<symbol id="i-laptop" viewBox="0 0 24 24"><rect x="4" y="5" width="16" height="11" rx="1"/><path d="M2 20h20"/></symbol>
<symbol id="i-gamepad" viewBox="0 0 24 24"><path d="M7 8h10a4 4 0 0 1 4 4l1 6a2 2 0 0 1-3 1l-3-3H8l-3 3a2 2 0 0 1-3-1l1-6a4 4 0 0 1 4-4z"/><path d="M8 12v3M6.5 13.5h3M16 12h.01M18 14h.01"/></symbol>
<symbol id="i-terminal" viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="m7 9 3 3-3 3M13 15h4"/></symbol>
<symbol id="i-disc" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2"/></symbol>
<symbol id="i-pencil" viewBox="0 0 24 24"><path d="M4 20h4l11-11-4-4L4 16z"/><path d="m14 6 4 4"/></symbol>
<symbol id="i-settings" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2"/></symbol>
<symbol id="i-star" viewBox="0 0 24 24"><path d="m12 2 3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1z"/></symbol>
<symbol id="i-save" viewBox="0 0 24 24"><path d="M4 3h13l3 3v15H4z"/><path d="M8 3v6h8V3M8 21v-7h8v7"/></symbol>
<symbol id="i-search" viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></symbol>
<symbol id="i-hard-drive" viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 14h18M7 17h.01M10 17h.01"/></symbol>
<symbol id="i-bug" viewBox="0 0 24 24"><rect x="7" y="8" width="10" height="12" rx="5"/><path d="M9 8V5h6v3M3 12h4M17 12h4M4 6l3 3M20 6l-3 3M4 19l3-3M20 19l-3-3"/></symbol>
<symbol id="i-refresh" viewBox="0 0 24 24"><path d="M20 7a8 8 0 0 0-14-3L3 7M4 17a8 8 0 0 0 14 3l3-3"/><path d="M3 3v4h4M21 21v-4h-4"/></symbol>
<symbol id="i-activity" viewBox="0 0 24 24"><path d="M2 12h5l3-7 4 14 3-7h5"/></symbol>
<symbol id="i-download" viewBox="0 0 24 24"><path d="M12 3v12M7 11l5 5 5-5M4 20h16"/></symbol>
<symbol id="i-trash" viewBox="0 0 24 24"><path d="M4 6h16M9 6V3h6v3M6 6l1 15h10l1-15M10 10v7M14 10v7"/></symbol>
<symbol id="i-plus" viewBox="0 0 24 24"><path d="M12 4v16M4 12h16"/></symbol>
<symbol id="i-check" viewBox="0 0 24 24"><path d="m4 12 5 5L20 6"/></symbol>
<symbol id="i-upload" viewBox="0 0 24 24"><path d="M12 17V5M7 9l5-5 5 5M4 20h16"/></symbol>
<symbol id="i-file" viewBox="0 0 24 24"><path d="M6 2h8l5 5v15H6z"/><path d="M14 2v5h5"/></symbol>
<symbol id="i-file-code" viewBox="0 0 24 24"><path d="M6 2h8l5 5v15H6z"/><path d="M14 2v5h5M10 12l-2 2 2 2M14 12l2 2-2 2"/></symbol>
<symbol id="i-book" viewBox="0 0 24 24"><path d="M4 4h7a3 3 0 0 1 3 3v14a3 3 0 0 0-3-3H4zM20 4h-3a3 3 0 0 0-3 3v14a3 3 0 0 1 3-3h3z"/></symbol>
<symbol id="i-eye" viewBox="0 0 24 24"><path d="M2 12s4-6 10-6 10 6 10 6-4 6-10 6S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></symbol>
<symbol id="i-layers" viewBox="0 0 24 24"><path d="m12 2 9 5-9 5-9-5z"/><path d="m3 12 9 5 9-5M3 17l9 5 9-5"/></symbol>
<symbol id="i-alert" viewBox="0 0 24 24"><path d="M12 3 2 21h20z"/><path d="M12 9v5M12 18h.01"/></symbol>
<symbol id="i-globe" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a15 15 0 0 1 0 18 15 15 0 0 1 0-18z"/></symbol>
<symbol id="i-shuffle" viewBox="0 0 24 24"><path d="M3 6h4l10 12h4M17 3l4 3-4 3M3 18h4l3-4M14 9l3-3h4M17 21l4-3-4-3"/></symbol>
<symbol id="i-link" viewBox="0 0 24 24"><path d="M10 13a5 5 0 0 0 7 0l2-2a5 5 0 0 0-7-7l-1 1M14 11a5 5 0 0 0-7 0l-2 2a5 5 0 0 0 7 7l1-1"/></symbol>
<symbol id="i-lightbulb" viewBox="0 0 24 24"><path d="M9 18h6M10 21h4M8 14a6 6 0 1 1 8 0l-1 4H9z"/></symbol>
<symbol id="i-list" viewBox="0 0 24 24"><path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/></symbol>
<symbol id="i-x" viewBox="0 0 24 24"><path d="M5 5l14 14M19 5 5 19"/></symbol>
<symbol id="i-cpu" viewBox="0 0 24 24"><rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/></symbol>
<symbol id="i-wand" viewBox="0 0 24 24"><path d="m3 21 12-12M15 4V2M15 10V8M13 6h-2M19 6h2M19 9l2-2M9 19l-2 2"/></symbol>
<symbol id="i-chevron-down" viewBox="0 0 24 24"><path d="m6 9 6 6 6-6"/></symbol>
<symbol id="i-chevron-up" viewBox="0 0 24 24"><path d="m6 15 6-6 6 6"/></symbol>
<symbol id="i-arrow-up" viewBox="0 0 24 24"><path d="M12 20V4M6 10l6-6 6 6"/></symbol>
<symbol id="i-arrow-down" viewBox="0 0 24 24"><path d="M12 4v16M6 14l6 6 6-6"/></symbol>
<symbol id="i-home" viewBox="0 0 24 24"><path d="m3 10 9-7 9 7v10H3z"/><path d="M9 20v-7h6v7"/></symbol>
<symbol id="i-moon" viewBox="0 0 24 24"><path d="M20 14A8 8 0 0 1 10 4a8 8 0 1 0 10 10z"/></symbol>
<symbol id="i-sun" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></symbol>
<symbol id="i-volume" viewBox="0 0 24 24"><path d="M4 9v6h4l5 4V5L8 9z"/><path d="M17 9a4 4 0 0 1 0 6"/></symbol>
<symbol id="i-film" viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 4v16M17 4v16M3 9h4M3 15h4M17 9h4M17 15h4"/></symbol>
<symbol id="i-info" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7h.01"/></symbol>
<symbol id="i-party" viewBox="0 0 24 24"><path d="m3 21 7-14 7 7z"/><path d="M14 3h.01M20 7h.01M19 13h.01M8 3h.01"/></symbol>
<symbol id="i-database" viewBox="0 0 24 24"><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/></symbol>
</defs></svg>

<header>
  <img class="brand" src="/Image/logo-64.png" alt="" width="28" height="28">
  <h1>Hackintosh EFI Configurator</h1>
  <span class="bg">OpenCore</span>
  <span class="bv">v2.0</span>
  <button id="theme-btn" onclick="toggleTheme()" aria-label="切换主题"><svg class="i"><use href="#i-moon"></use></svg></button>
</header>

<div class="layout">
<nav class="sidebar">
  <input id="nav-filter" placeholder="筛选功能…" oninput="filterNav()" autocomplete="off" aria-label="筛选功能">
  <div class="ng">概览</div>
  <div class="ni active" data-tab="dashboard" onclick="nav('dashboard',this)"><svg class="ic"><use href="#i-chart"></use></svg>概览</div>
  <div class="ni" data-tab="wizard" onclick="nav('wizard',this)"><svg class="ic"><use href="#i-wand"></use></svg>平台向导</div>
  <div class="ni" data-tab="quickstart" onclick="nav('quickstart',this)"><svg class="ic"><use href="#i-zap"></use></svg>快速启动</div>
  <div class="ng">EFI 构建</div>
  <div class="ni" data-tab="efi"  onclick="nav('efi',this)"> <svg class="ic"><use href="#i-folder"></use></svg>EFI 结构</div>
  <div class="ni" data-tab="oc"   onclick="nav('oc',this)">  <svg class="ic"><use href="#i-wrench"></use></svg>OpenCore .efi</div>
  <div class="ni" data-tab="kext" onclick="nav('kext',this)"><svg class="ic"><use href="#i-package"></use></svg>Kext</div>
  <div class="ni" data-tab="acpi" onclick="nav('acpi',this)"><svg class="ic"><use href="#i-clipboard"></use></svg>ACPI / SSDT</div>
  <div class="ni" data-tab="drv"  onclick="nav('drv',this)"> <svg class="ic"><use href="#i-plug"></use></svg>Drivers</div>
  <div class="ni" data-tab="gpu"  onclick="nav('gpu',this)"> <svg class="ic"><use href="#i-gamepad"></use></svg>GPU 配置</div>
  <div class="ni" data-tab="smbios" onclick="nav('smbios',this)"><svg class="ic"><use href="#i-monitor"></use></svg>SMBIOS</div>
  <div class="ni" data-tab="ba"     onclick="nav('ba',this)">    <svg class="ic"><use href="#i-terminal"></use></svg>Boot Args</div>
  <div class="ng">其他</div>
  <div class="ni" data-tab="macos"    onclick="nav('macos',this)">   <svg class="ic"><use href="#i-disc"></use></svg>macOS 镜像</div>
  <div class="ni" onclick="openEditor()">   <svg class="ic"><use href="#i-pencil"></use></svg>EFI 编辑器 </div>
  <div class="ni" data-tab="log"      onclick="nav('log',this)">     <svg class="ic"><use href="#i-clipboard"></use></svg>日志</div>
  <div class="ni" data-tab="settings" onclick="nav('settings',this)"><svg class="ic"><use href="#i-settings"></use></svg>设置</div>
  <div class="ni" data-tab="credits"  onclick="nav('credits',this)"> <svg class="ic"><use href="#i-star"></use></svg>鸣谢</div>
  <div class="ng">项目管理</div>
  <div class="ni" data-tab="projects" onclick="nav('projects',this)"><svg class="ic"><use href="#i-folder"></use></svg>项目列表</div>
  <div class="ni" data-tab="backup"   onclick="nav('backup',this)">  <svg class="ic"><use href="#i-save"></use></svg>备份/恢复</div>
  <div class="ni" data-tab="hardware" onclick="nav('hardware',this)"><svg class="ic"><use href="#i-search"></use></svg>硬件检测</div>
  <div class="ni" data-tab="efimount" onclick="nav('efimount',this)"><svg class="ic"><use href="#i-hard-drive"></use></svg>EFI 挂载</div>
  <div class="ni" data-tab="loganalyze" onclick="nav('loganalyze',this)"><svg class="ic"><use href="#i-bug"></use></svg>日志分析</div>
</nav>

<main class="main">

<!-- 概览 -->
<div id="tab-dashboard" class="tc active">
  <div class="card"><h2><svg class="i"><use href="#i-chart"></use></svg>系统状态</h2>
    <div class="fr3">
      <div><label>工作目录</label><input id="si-dir" readonly></div>
      <div><label>磁盘可用</label><input id="si-free" readonly></div>
      <div><label>Python</label><input id="si-py" readonly></div>
    </div>
    <div class="fr3">
      <div><label>已安装 Kext</label><input id="si-kexts" readonly></div>
      <div><label>EFI 项目</label><input id="si-efis" readonly></div>
      <div><label>SSDT 文件</label><input id="si-acpi" readonly></div>
    </div>
    <button class="btn bs sm" onclick="loadSI()"><svg class="i"><use href="#i-refresh"></use></svg>刷新</button>
  </div>
  <div class="card" id="health-card"><h2><svg class="i"><use href="#i-activity"></use></svg>配置健康检查 <button class="btn bs sm" onclick="loadHealth()" style="margin-left:auto"><svg class="i"><use href="#i-refresh"></use></svg>重新检查</button></h2>
    <div id="health-body" style="min-height:40px">
      <p style="color:var(--text4);font-size:.82rem">正在检查...</p>
    </div>
  </div>
  <div class="card"><h2><svg class="i"><use href="#i-list"></use></svg>下载任务 <button class="btn bs sm" onclick="clearTasks()" style="margin-left:auto"><svg class="i"><use href="#i-trash"></use></svg>全部清除</button></h2>
    <div id="tw"><p style="color:var(--text3);font-size:.82rem">暂无任务</p></div>
  </div>
  <div class="card"><h2><svg class="i"><use href="#i-zap"></use></svg>快速入口</h2>
    <div style="display:flex;flex-wrap:wrap;gap:7px">
      <button class="btn bp" onclick="nav('wizard',q('[data-tab=wizard]'))"><svg class="i"><use href="#i-wand"></use></svg>平台向导（新手推荐）</button>
      <button class="btn bs" onclick="nav('oc',q('[data-tab=oc]'))"><svg class="i"><use href="#i-wrench"></use></svg>下载 OpenCore</button>
      <button class="btn bs" onclick="nav('kext',q('[data-tab=kext]'))"><svg class="i"><use href="#i-package"></use></svg>Kext</button>
      <button class="btn bs" onclick="nav('acpi',q('[data-tab=acpi]'))"><svg class="i"><use href="#i-clipboard"></use></svg>SSDT</button>
      <button class="btn bw" onclick="nav('macos',q('[data-tab=macos]'))"><svg class="i"><use href="#i-disc"></use></svg>macOS</button>
      <button class="btn bi" onclick="openEditor()"><svg class="i"><use href="#i-pencil"></use></svg>EFI 编辑器 (OCAT 风格)</button>
    </div>
  </div>
</div>

<!-- 平台向导 -->
<div id="tab-wizard" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-wand"></use></svg>平台配置向导</h2>
    <p style="font-size:.82rem;color:var(--text3);margin-bottom:12px">选择平台后自动推荐 Kext / SSDT / Drivers，并一键写入 config.plist Quirks</p>
    <div class="fr">
      <div><label>平台类型</label>
        <select id="wz-p" onchange="wzPreview()">
          <option value="">— 选择平台 —</option>
          <optgroup label="台式机">
            <option value="desktop_intel_4_5">台式机 Intel 4/5代 (Haswell/Broadwell)</option>
            <option value="desktop_intel_6_7">台式机 Intel 6/7代 (Skylake/Kaby Lake)</option>
            <option value="desktop_intel_8_9">台式机 Intel 8/9代 (Coffee Lake/Comet Lake)</option>
            <option value="desktop_intel_10">台式机 Intel 10/11代 (Comet/Rocket Lake)</option>
            <option value="desktop_intel_12_13">台式机 Intel 12/13/14代 (Alder/Raptor Lake)</option>
            <option value="desktop_intel_hedt">台式机 Intel HEDT (X79/X99/X299)</option>
            <option value="desktop_amd_ryzen">台式机 AMD Ryzen (Zen1~Zen4)</option>
          </optgroup>
          <optgroup label="笔记本">
            <option value="laptop_intel_4_5">笔记本 Intel 4/5代 (Haswell/Broadwell)</option>
            <option value="laptop_intel_6_7">笔记本 Intel 6/7代 (Skylake/Kaby Lake)</option>
            <option value="laptop_intel_8_9">笔记本 Intel 8/9代 (Coffee Lake/Whiskey Lake)</option>
            <option value="laptop_intel_10_11">笔记本 Intel 10/11代 (Ice/Tiger Lake)</option>
            <option value="laptop_intel_12_13">笔记本 Intel 12/13/14代 (Alder/Raptor Lake)</option>
            <option value="laptop_amd_ryzen">笔记本 AMD Ryzen (Zen1~Zen4)</option>
          </optgroup>
        </select>
      </div>
      <div><label>config.plist 路径</label><input id="wz-c" placeholder="先创建 EFI 结构或手动填写"></div>
    </div>
    <div id="wz-prev" style="display:none">
      <hr class="dv">
      <div class="fr3">
        <div><h3 style="color:var(--text2);font-size:.83rem;margin-bottom:8px">推荐 SMBIOS</h3>
          <div id="wz-sm" class="ai" style="margin:0;font-family:monospace"></div></div>
        <div><h3 style="color:var(--text2);font-size:.83rem;margin-bottom:8px">推荐 Kext</h3>
          <div id="wz-kx" style="display:flex;flex-wrap:wrap;gap:4px"></div></div>
        <div><h3 style="color:var(--text2);font-size:.83rem;margin-bottom:8px">推荐 SSDT</h3>
          <div id="wz-ss" style="display:flex;flex-wrap:wrap;gap:4px"></div></div>
      </div>
      <div class="fr">
        <div><h3 style="color:var(--text2);font-size:.83rem;margin-bottom:8px">推荐 Drivers</h3>
          <div id="wz-dr" style="display:flex;flex-wrap:wrap;gap:4px"></div></div>
        <div><h3 style="color:var(--text2);font-size:.83rem;margin-bottom:8px">Boot Args</h3>
          <div id="wz-ba" class="ai" style="margin:0;font-family:monospace;font-size:.8rem"></div></div>
      </div>
      <div style="display:flex;gap:7px;flex-wrap:wrap">
        <button class="btn bp" onclick="wzApply()"><svg class="i"><use href="#i-check"></use></svg>应用 Quirks + SMBIOS + Boot Args</button>
        <button class="btn bi" onclick="wzDlAll()"><svg class="i"><use href="#i-chevron-down"></use></svg>一键下载所有推荐 Kext + SSDT</button>
      </div>
    </div>
  </div>
</div>

<!-- EFI 结构 -->
<div id="tab-efi" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-folder"></use></svg>创建 EFI 结构</h2>
    <div class="fr"><div><label>项目名称</label><input id="efi-n" value="MyHackintosh"></div></div>
    <button class="btn bp" onclick="createEFI()"><svg class="i"><use href="#i-layers"></use></svg>创建 OpenCore EFI 目录结构</button>
  </div>
  <div class="card"><h2><svg class="i"><use href="#i-folder-tree"></use></svg>EFI 目录树 <span style="flex:1"></span>
    <button class="btn bs sm ico" onclick="loadEFITree()"><svg class="i"><use href="#i-refresh"></use></svg></button></h2>
    <div id="efi-root" style="font-size:.76rem;color:var(--text3);margin-bottom:8px"></div>
    <div id="efi-tree" class="tree">加载中…</div>
  </div>
</div>

<!-- OpenCore .efi -->
<div id="tab-oc" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-wrench"></use></svg>下载 OpenCore</h2>
    <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:12px">
      <div id="oc-latest" class="ai" style="flex:1 1 240px;min-width:0;margin-bottom:0">正在获取最新版本…</div>
      <button class="btn bw sm" style="flex:0 0 auto" onclick="loadOCRel(true)" title="忽略缓存，重新从 GitHub 获取最新版本信息"><svg class="i"><use href="#i-refresh"></use></svg>重新获取</button>
    </div>
    <div class="fr">
      <div><label>架构</label>
        <select id="oc-arch"><option value="X64">X64（现代 UEFI，推荐）</option><option value="IA32">IA32（旧平台）</option></select>
      </div>
    </div>
    <button class="btn bp" onclick="dlOC()"><svg class="i"><use href="#i-chevron-down"></use></svg>下载 OpenCore Release ZIP</button>
  </div>
  <div class="card"><h2><svg class="i"><use href="#i-download"></use></svg>安装 .efi 文件到 EFI 目录</h2>
    <div class="aw">需先下载 OpenCore 并创建 EFI 结构</div>
    <div class="fg"><label>目标 EFI 项目根目录</label>
      <input id="oc-tgt" placeholder="例: C:\Users\xxx\HackintoshEFI\EFI\MyHackintosh"></div>
    <div class="fr">
      <div><label>要安装的 Drivers（勾选）</label>
        <div id="oc-drv-chk" class="g3" style="margin-top:4px"></div></div>
      <div><label>要安装的 Tools（勾选）</label>
        <div id="oc-tool-chk" class="g3" style="margin-top:4px"></div></div>
    </div>
    <label class="ci" style="width:fit-content;margin-bottom:12px">
      <input type="checkbox" id="oc-res"> 同时复制 Resources（图形化菜单资源）
    </label>
    <button class="btn bp" onclick="installOC()"><svg class="i"><use href="#i-clipboard"></use></svg>安装到 EFI 目录</button>
  </div>
</div>

<!-- Kext -->
<div id="tab-kext" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-package"></use></svg>Kext 目录 <span style="flex:1"></span>
    <input id="kq" placeholder="搜索…" oninput="filterKexts()" style="width:160px;margin-right:4px">
    <button class="btn bw sm" onclick="checkKextUpdates()"><svg class="i"><use href="#i-search"></use></svg>检查更新</button>
    <button class="btn bs sm ico" onclick="loadKexts()"><svg class="i"><use href="#i-refresh"></use></svg></button></h2>
    <div id="kext-update-result" style="display:none;margin-bottom:12px"></div>
    <div id="kext-grid" class="g2">加载中…</div>
  </div>
  <!-- 本地导入 -->
  <div class="card"><h2><svg class="i"><use href="#i-folder"></use></svg>导入本地 Kext</h2>
    <p style="font-size:.79rem;color:var(--text3);margin-bottom:12px">将电脑上已有的 <code>.kext</code> 文件夹复制到工作目录，并可一键部署到 EFI/OC/Kexts/</p>
    <div class="fr" style="align-items:flex-end">
      <div><label>本地 .kext 路径</label>
        <input id="kext-local-path" placeholder="例如 C:\Users\xxx\Downloads\Lilu.kext"></div>
      <div style="display:flex;gap:6px">
        <button class="btn bp" onclick="importLocalKext()"><svg class="i"><use href="#i-download"></use></svg>导入</button>
      </div>
    </div>
    <div id="kext-import-status" style="margin-top:8px;font-size:.79rem"></div>
  </div>
  <div class="card"><h2><svg class="i"><use href="#i-folder-open"></use></svg>已安装 <span style="flex:1"></span>
    <button class="btn bs sm ico" onclick="loadKexts()"><svg class="i"><use href="#i-refresh"></use></svg></button></h2>
    <div id="kext-inst" style="font-size:.8rem;color:var(--text3)">-</div>
    <div id="kext-deploy-area" style="display:none;margin-top:12px">
      <div class="fr" style="align-items:flex-end">
        <div><label>部署到 EFI 项目（留空=自动选第一个）</label>
          <input id="kext-deploy-target" placeholder="EFI 项目名，如 MyEFI"></div>
        <button class="btn bi" onclick="deployKexts()"><svg class="i"><use href="#i-terminal"></use></svg>批量部署所有已安装 Kext 到 EFI</button>
      </div>
    </div>
  </div>
</div>

<!-- ACPI / SSDT -->
<div id="tab-acpi" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-clipboard"></use></svg>SSDT 目录 <span style="flex:1"></span>
    <button class="btn bs sm ico" onclick="loadACPI()"><svg class="i"><use href="#i-refresh"></use></svg></button></h2>
    <p style="font-size:.79rem;color:var(--text3);margin-bottom:12px">预编译 SSDT 来自 dortania Getting-Started-With-ACPI，下载后可一键注册到 config.plist</p>
    <div id="acpi-grid" class="g2">加载中…</div>
  </div>
  <div class="card"><h2><svg class="i"><use href="#i-folder-open"></use></svg>已下载的 SSDT <span style="flex:1"></span>
    <button class="btn bs sm ico" onclick="loadACPIInst()"><svg class="i"><use href="#i-refresh"></use></svg></button></h2>
    <div id="acpi-inst" style="font-size:.8rem;color:var(--text3)">-</div>
    <div id="acpi-reg" style="margin-top:12px;display:none">
      <div class="fg"><label>注册到 config.plist</label>
        <input id="acpi-cfg" placeholder="自动检测或手动填写路径"></div>
      <button class="btn bs sm" onclick="detectCfgForACPI()"><svg class="i"><use href="#i-search"></use></svg>自动检测</button>
      <button class="btn bi sm" onclick="regAllACPI()" style="margin-left:6px"><svg class="i"><use href="#i-check"></use></svg>注册所有 SSDT 到 ACPI.Add + 复制到 EFI/OC/ACPI/</button>
    </div>
  </div>
</div>

<!-- Drivers -->
<div id="tab-drv" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-plug"></use></svg>UEFI.Drivers 配置</h2>
    <p style="font-size:.79rem;color:var(--text3);margin-bottom:12px">勾选要注册的 Driver，可拖拽排序（OpenRuntime.efi 应排在前面）</p>
    <button class="btn bs sm" onclick="loadDrvCfg()" style="margin-bottom:12px"><svg class="i"><use href="#i-refresh"></use></svg>加载当前配置</button>
    <div id="drv-info" class="ai" style="display:none"></div>
    <div id="drv-list" style="display:none">
      <div class="fg"><label>已选 Drivers（拖拽调整顺序）</label>
        <div id="drv-sortable" style="margin-top:4px;display:grid;gap:4px"></div></div>
      <div class="fg" style="margin-top:8px"><label>EFI/OC/Drivers/ 中的所有文件</label>
        <div id="drv-chk" class="g3" style="margin-top:4px"></div></div>
      <button class="btn bp" onclick="applyDrv()"><svg class="i"><use href="#i-save"></use></svg>写入 UEFI.Drivers</button>
    </div>
  </div>
  <div class="card"><h2><svg class="i"><use href="#i-book"></use></svg>Drivers 说明</h2>
    <table class="dt"><tr><th>文件名</th><th>说明</th><th>必要性</th></tr>
    <tbody id="drv-tbl"></tbody></table>
  </div>
</div>

<!-- Config.plist -->
<div id="tab-config" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-settings"></use></svg>config.plist 编辑</h2>
    <div class="fr">
      <div><label>路径</label><input id="cfg-p" placeholder="自动检测或手动填写"></div>
      <div style="display:flex;align-items:flex-end;gap:7px">
        <button class="btn bs" onclick="detectCfg()"><svg class="i"><use href="#i-search"></use></svg>检测</button>
        <button class="btn bp" onclick="loadCfg()"><svg class="i"><use href="#i-folder-open"></use></svg>加载</button>
      </div>
    </div>
    <div id="cfg-sections"><p style="color:var(--text3);font-size:.82rem">请先加载 config.plist</p></div>
    <div id="cfg-save" style="margin-top:12px;display:none">
      <button class="btn bp" onclick="saveCfg()"><svg class="i"><use href="#i-save"></use></svg>保存 config.plist</button>
      <button class="btn bw" onclick="validateCfg()" style="margin-left:6px"><svg class="i"><use href="#i-search"></use></svg>校验配置</button>
      <button class="btn bi" onclick="sanitizeCfg()" style="margin-left:6px"><svg class="i"><use href="#i-clipboard"></use></svg>生成脱敏副本</button>
    </div>
  </div>
</div>

<!-- SMBIOS -->
<div id="tab-smbios" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-monitor"></use></svg>SMBIOS 配置</h2>
    <div class="fg"><label>config.plist 路径</label><input id="sb-p"></div>
    <div class="fr">
      <div><label>型号</label><select id="sb-m"></select></div>
      <div><label>UUID</label><input id="sb-u" value="00000000-0000-0000-0000-000000000000"></div>
    </div>
    <div class="fr3">
      <div><label>序列号</label><input id="sb-s" value="XXXXXXXXXXXX"></div>
      <div><label>MLB</label><input id="sb-b" value="00000000000000000"></div>
      <div><label>ROM (Hex)</label><input id="sb-r" value="112233445566"></div>
    </div>
    <button class="btn bw sm" onclick="genRand()" style="margin-bottom:12px"><svg class="i"><use href="#i-shuffle"></use></svg>生成占位值</button>
    <button class="btn bp" onclick="applySmb()"><svg class="i"><use href="#i-check"></use></svg>应用 SMBIOS</button>
  </div>
</div>

<!-- Boot Args -->
<div id="tab-ba" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-terminal"></use></svg>Boot Arguments</h2>
    <div class="fg"><label>config.plist 路径</label><input id="ba-p"></div>
    <div class="fg"><label>boot-args</label>
      <textarea id="ba-a" rows="3" style="resize:vertical">-v keepsyms=1</textarea></div>
    <div id="ba-pre" style="display:flex;flex-wrap:wrap;gap:4px;margin-bottom:12px"></div>
    <button class="btn bp" onclick="applyBA()"><svg class="i"><use href="#i-check"></use></svg>应用</button>
  </div>
  <div class="card"><h2><svg class="i"><use href="#i-book"></use></svg>常用参数说明</h2>
    <table class="dt"><tr><th>参数</th><th>说明</th></tr><tbody id="ba-tbl"></tbody></table>
  </div>
</div>

<!-- macOS 镜像 -->
<div id="tab-macos" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-disc"></use></svg>macOS Recovery 镜像下载</h2>
    <p style="font-size:.8rem;color:var(--text2);margin:0 0 12px">
      通过 Apple 官方 macrecovery 接口下载 Recovery 镜像（BaseSystem.dmg + chunklist），
      无需额外工具，全程在线完成，文件保存至 <code>~/HackintoshEFI/macOS/</code>
    </p>
    <div id="macos-ver-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:10px;margin-bottom:12px"></div>
    <div class="fr" style="align-items:center;gap:10px">
      <button class="btn bw" onclick="startMacos()" id="macos-dl-btn" disabled><svg class="i"><use href="#i-disc"></use></svg>开始下载</button>
      <span id="macos-sel-name" style="font-size:.8rem;color:var(--blue-hl)"></span>
    </div>
    <div id="macos-prog" style="margin-top:12px;display:none">
      <div class="pw"><div class="pb" id="macos-bar" style="width:0;transition:width .4s"></div></div>
      <p id="macos-st" style="font-size:.76rem;color:var(--text3);margin-top:4px;white-space:pre-wrap"></p>
    </div>
    <div id="macos-result" style="display:none;margin-top:12px;padding:12px;background:var(--ok-bg);border-radius:6px;font-size:.8rem;color:var(--ok-text)"></div>

    <!-- 使用说明 -->
    <div style="margin-top:16px;border-top:1px solid var(--border);padding-top:16px">
      <details>
        <summary style="cursor:pointer;font-size:.88rem;font-weight:600;color:var(--blue-hl);user-select:none">
          <svg class="i"><use href="#i-book"></use></svg>下载完成后怎么用？
        </summary>
        <div style="margin-top:12px;padding:12px;background:var(--bg3);border-radius:8px;font-size:.8rem;line-height:1.7">
          <p style="color:var(--text);margin-bottom:8px">
            下载完成后，文件保存在 <code>macOS/版本名/com.apple.recovery.boot/</code> 下，
            包含 <code>BaseSystem.dmg</code> 和 <code>BaseSystem.chunklist</code> 两个文件。
          </p>
          <p style="color:var(--text);margin-bottom:8px">
            <strong>使用方法：</strong>将 <code>com.apple.recovery.boot</code> 文件夹整个复制到
            FAT32 格式的 U 盘根目录（与 <code>EFI</code> 文件夹同级），然后通过 OpenCore 引导启动，
            选择 "macOS Recovery" 进入恢复环境安装系统。
          </p>
          <p style="color:var(--text);margin-bottom:8px">
            U 盘结构：
          </p>
          <pre style="background:var(--lb-bg);padding:12px;border-radius:6px;font-size:.74rem;color:var(--text3);overflow-x:auto;margin-bottom:8px">U盘根目录/
├── EFI/              ← OpenCore 引导（本工具配置）
│   ├── BOOT/
│   └── OC/
└── com.apple.recovery.boot/   ← 恢复镜像
    ├── BaseSystem.dmg
    └── BaseSystem.chunklist</pre>
          <a href="javascript:void(0)" onclick="window.open('/recovery-guide','_blank');return false" style="color:var(--blue-hl);font-size:.82rem;text-decoration:none;cursor:pointer">
            <svg class="i"><use href="#i-book"></use></svg>查看完整使用说明 →
          </a>
        </div>
      </details>
    </div>
  </div>
</div>

<!-- Plist 编辑器 -->
<div id="tab-plist" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-file-code"></use></svg>通用 Plist 编辑器</h2>
    <div class="fr">
      <div><label>文件路径</label><input id="pl-p"></div>
      <div style="display:flex;align-items:flex-end;gap:7px">
        <button class="btn bs" onclick="loadPlist()"><svg class="i"><use href="#i-folder-open"></use></svg>加载</button>
        <button class="btn bp" onclick="savePlist()"><svg class="i"><use href="#i-save"></use></svg>保存</button>
      </div>
    </div>
    <div id="plist-tree" style="background:var(--plist-bg);border:1px solid var(--plist-border);border-radius:6px;padding:12px;min-height:180px;max-height:480px;overflow:auto;font-size:.78rem;line-height:1.65">
      <p style="color:var(--text3);font-size:.82rem">请加载 plist 文件</p>
    </div>
  </div>
</div>

<!-- 日志 -->
<div id="tab-log" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-clipboard"></use></svg>实时日志 <span style="flex:1"></span>
    <button class="btn bs sm ico" onclick="$('log-box').innerHTML=''"><svg class="i"><use href="#i-trash"></use></svg></button>
    <button class="btn bs sm ico" onclick="loadLog()"><svg class="i"><use href="#i-file"></use></svg></button></h2>
    <div id="log-box" class="lb"></div>
  </div>
</div>

<!-- 设置 -->
<div id="tab-settings" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-settings"></use></svg>设置</h2>

    <!-- GitHub 加速 -->
    <div style="margin-bottom:16px">
      <h3 style="font-size:.92rem;margin:0 0 8px;color:var(--blue-hl)"><svg class="i"><use href="#i-terminal"></use></svg>GitHub 下载加速</h3>
      <p style="font-size:.78rem;color:var(--text2);margin:0 0 10px">
        使用内置加速节点反代 GitHub Release / Raw / API 请求，解决国内访问慢的问题。
        下载时<strong>只使用选定的节点</strong>，不会再自动尝试其他镜像或回退直连。
      </p>
      <div class="fr" style="align-items:center;gap:12px;flex-wrap:wrap">
        <div>
          <label style="font-size:.8rem;color:var(--text2)">节点选择（全部可用节点）</label>
          <select id="gh-proxy-node" style="margin-top:4px;width:280px"></select>
        </div>
        <button class="btn bw" onclick="applyGhProxy()" style="margin-top:20px"><svg class="i"><use href="#i-check"></use></svg>应用</button>
      </div>
      <div id="gh-proxy-status" style="margin-top:8px;font-size:.78rem;color:var(--text3)"></div>
      <div style="margin-top:12px;padding:12px;background:var(--bg2);border-radius:6px;font-size:.76rem;color:var(--text3)">
        <b style="color:var(--text2)">当前加速前缀：</b><code id="gh-proxy-cur">加载中…</code><br>
        <b style="color:var(--text2)">重启后恢复：</b><span id="gh-proxy-saved">加载中…</span><br>
        <b style="color:var(--text2)">覆盖范围：</b>Kext 下载、OpenCore 下载、SSDT .aml 下载（均只走选定节点）；版本信息查询在节点不可用时会自动尝试直连
      </div>
    </div>

    <hr style="border-color:var(--border);margin:16px 0">

    <!-- 加速节点可用性检测 -->
    <div style="margin-bottom:16px">
      <h3 style="font-size:.92rem;margin:0 0 8px;color:var(--blue-hl)"><svg class="i"><use href="#i-globe"></use></svg>节点可用性</h3>
      <p style="font-size:.78rem;color:var(--text2);margin:0 0 10px">
        逐个测试内置节点能否取回 GitHub 文件，列出可用节点与响应延迟。进入设置页会自动测一遍，或直接选用列表中可用的节点。
      </p>
      <div class="fr" style="align-items:center;gap:12px;flex-wrap:wrap">
        <button class="btn bw" onclick="probeNodes()"><svg class="i"><use href="#i-refresh"></use></svg>重新检测</button>
        <span id="gh-probe-sum" style="font-size:.78rem;color:var(--text3)">等待检测</span>
      </div>
      <div id="gh-probe-list" style="margin-top:12px"></div>
    </div>

    <hr style="border-color:var(--border);margin:16px 0">

    <!-- 工作目录信息 -->
    <div>
      <h3 style="font-size:.92rem;margin:0 0 8px;color:var(--blue-hl)"><svg class="i"><use href="#i-folder-open"></use></svg>工作目录</h3>
      <div id="settings-dirs" style="font-size:.78rem;color:var(--text2);line-height:1.8"></div>
    </div>
  </div>
</div>

<!-- 鸣谢 -->
<div id="tab-credits" class="tc">
  <div class="card">
    <h2><svg class="i"><use href="#i-star"></use></svg>鸣谢列表</h2>
    <p style="font-size:.79rem;color:var(--text3);margin-bottom:16px">感谢以下朋友对 HEC 项目的测试与贡献</p>
    <div id="credits-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px">
      <p style="color:var(--text4);font-size:.82rem">加载中…</p>
    </div>
  </div>
</div>

<!-- ═══════════════════════════════════════════════════ -->
<!--  功能 #1: 多 EFI 项目管理  -->
<!-- ═══════════════════════════════════════════════════ -->
<div id="tab-projects" class="tc">
  <div class="card">
    <h2><svg class="i"><use href="#i-folder"></use></svg>项目列表</h2>
    <p style="font-size:.79rem;color:var(--text3);margin-bottom:12px">管理多个 EFI 配置项目，每个项目独立存储。</p>
    <div style="display:flex;gap:8px;margin-bottom:12px;flex-wrap:wrap">
      <input id="proj-new-name" placeholder="新项目名" style="flex:1;min-width:120px">
      <button class="btn bp" onclick="createProject()"><svg class="i"><use href="#i-plus"></use></svg>新建</button>
      <button class="btn bs" onclick="exportProject()"><svg class="i"><use href="#i-package"></use></svg>导出</button>
      <button class="btn bs" onclick="triggerImport()"><svg class="i"><use href="#i-download"></use></svg>导入</button>
      <input type="file" id="import-file" accept=".zip" style="display:none" onchange="importProject(this)">
    </div>
    <div id="proj-list" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:10px">
      <p style="color:var(--text4);font-size:.82rem">加载中…</p>
    </div>
  </div>
</div>

<!-- ═══════════════════════════════════════════════════ -->
<!--  功能 #2: 备份/恢复  -->
<!-- ═══════════════════════════════════════════════════ -->
<div id="tab-backup" class="tc">
  <div class="card">
    <h2><svg class="i"><use href="#i-save"></use></svg>备份 / 恢复</h2>
    <p style="font-size:.79rem;color:var(--text3);margin-bottom:12px">备份当前 EFI 项目，或在需要时恢复到历史版本。</p>
    <div style="display:flex;gap:8px;margin-bottom:12px;flex-wrap:wrap">
      <select id="bak-proj-sel" style="flex:1;min-width:160px;width:auto"><option>选择项目…</option></select>
      <button class="btn bp" onclick="createBackup()"><svg class="i"><use href="#i-package"></use></svg>创建备份</button>
      <button class="btn bs" onclick="showDiffDialog()"><svg class="i"><use href="#i-chart"></use></svg>对比备份</button>
    </div>
    <div id="bak-list" style="display:grid;gap:8px">
      <p style="color:var(--text4);font-size:.82rem">加载中…</p>
    </div>
    <div id="diff-dialog" style="display:none;margin-top:12px"></div>
    <div id="diff-result" style="display:none;margin-top:12px"></div>
  </div>
</div>

<!-- ═══════════════════════════════════════════════════ -->
<!--  功能 #6: 硬件自动检测  -->
<!-- ═══════════════════════════════════════════════════ -->
<div id="tab-hardware" class="tc">
  <div class="card">
    <h2><svg class="i"><use href="#i-search"></use></svg>硬件检测</h2>
    <p style="font-size:.79rem;color:var(--text3);margin-bottom:12px">自动检测当前硬件并推荐匹配的 EFI 配置。</p>
    <button class="btn bp" onclick="detectHardware()" style="margin-bottom:12px"><svg class="i"><use href="#i-search"></use></svg>开始检测</button>
    <div id="hw-result"></div>
  </div>
</div>

<!-- ═══════════════════════════════════════════════════ -->
<!--  GPU DeviceProperties 生成器  -->
<!-- ═══════════════════════════════════════════════════ -->
<div id="tab-gpu" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-gamepad"></use></svg>GPU DeviceProperties 生成器</h2>
    <p style="font-size:.79rem;color:var(--text3);margin-bottom:12px">选择 CPU 代际/显卡型号，自动生成 Intel 核显或 AMD 独显的 DeviceProperties 配置，一键写入 config.plist。</p>
    <div class="fr">
      <div><label>显卡类型</label>
        <select id="gpu-type" onchange="gpuTypeChange()">
          <option value="intel_igpu">Intel 核显</option>
          <option value="discrete">AMD 独显</option>
        </select>
      </div>
      <div><label>型号 / 平台</label>
        <select id="gpu-model"></select>
      </div>
    </div>
    <label class="ci" style="margin:8px 0" id="gpu-headless-wrap">
      <input type="checkbox" id="gpu-headless"> 有独显（使用 headless 模式驱动核显）
    </label>
    <div class="fg"><label>config.plist 路径（留空=仅预览不写入）</label>
      <input id="gpu-cfg-path" placeholder="自动检测或手动填写"></div>
    <button class="btn bp" onclick="gpuGenerate(false)"><svg class="i"><use href="#i-eye"></use></svg>预览 Properties</button>
    <button class="btn bi" onclick="gpuGenerate(true)" style="margin-left:6px"><svg class="i"><use href="#i-check"></use></svg>写入 config.plist</button>
    <div id="gpu-preview" style="margin-top:12px;display:none"></div>
  </div>
</div>

<!-- ═══════════════════════════════════════════════════ -->
<!--  快速启动向导  -->
<!-- ═══════════════════════════════════════════════════ -->
<div id="tab-quickstart" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-zap"></use></svg>快速启动向导</h2>
    <p style="font-size:.79rem;color:var(--text3);margin-bottom:12px">从零开始，5 步完成 EFI 配置：检测硬件 → 选平台 → 下载 OC + Kext + SSDT → 生成配置 → 完成</p>
    <div id="qs-steps" style="display:grid;gap:12px">
      <!-- Step 1: 硬件检测 -->
      <div class="card" id="qs-step-1" style="border-left:3px solid var(--blue-hl)">
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">
          <span style="font-size:1.2rem">①</span>
          <h3 style="margin:0">检测硬件</h3>
          <span id="qs-hw-status" style="flex:1;text-align:right;font-size:.76rem;color:var(--text4)">待执行</span>
        </div>
        <button class="btn bp sm" onclick="qsDetectHardware()"><svg class="i"><use href="#i-search"></use></svg>自动检测硬件</button>
        <div id="qs-hw-result" style="margin-top:8px"></div>
      </div>
      <!-- Step 2: 选平台 -->
      <div class="card" id="qs-step-2" style="border-left:3px solid var(--border)">
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">
          <span style="font-size:1.2rem">②</span>
          <h3 style="margin:0">选择平台</h3>
          <span id="qs-plat-status" style="flex:1;text-align:right;font-size:.76rem;color:var(--text4)">待执行</span>
        </div>
        <select id="qs-platform" onchange="qsPlatformSelected()"></select>
        <div id="qs-plat-preview" style="margin-top:8px"></div>
      </div>
      <!-- Step 3: 创建 EFI + 下载 OC -->
      <div class="card" id="qs-step-3" style="border-left:3px solid var(--border)">
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">
          <span style="font-size:1.2rem">③</span>
          <h3 style="margin:0">创建 EFI + 下载 OpenCore</h3>
          <span id="qs-oc-status" style="flex:1;text-align:right;font-size:.76rem;color:var(--text4)">待执行</span>
        </div>
        <div class="fg"><label>EFI 项目名</label><input id="qs-efi-name" value="MyHackintosh"></div>
        <button class="btn bp sm" onclick="qsCreateAndDownloadOC()"><svg class="i"><use href="#i-layers"></use></svg>创建 EFI + 下载 OC</button>
        <div id="qs-oc-result" style="margin-top:8px"></div>
      </div>
      <!-- Step 4: 下载 Kext + SSDT -->
      <div class="card" id="qs-step-4" style="border-left:3px solid var(--border)">
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">
          <span style="font-size:1.2rem">④</span>
          <h3 style="margin:0">下载推荐 Kext + SSDT</h3>
          <span id="qs-dl-status" style="flex:1;text-align:right;font-size:.76rem;color:var(--text4)">待执行</span>
        </div>
        <button class="btn bp sm" onclick="qsDownloadAll()"><svg class="i"><use href="#i-chevron-down"></use></svg>一键下载所有推荐</button>
        <div id="qs-dl-result" style="margin-top:8px"></div>
      </div>
      <!-- Step 5: 应用配置 -->
      <div class="card" id="qs-step-5" style="border-left:3px solid var(--border)">
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">
          <span style="font-size:1.2rem">⑤</span>
          <h3 style="margin:0">应用配置到 config.plist</h3>
          <span id="qs-apply-status" style="flex:1;text-align:right;font-size:.76rem;color:var(--text4)">待执行</span>
        </div>
        <button class="btn bp sm" onclick="qsApplyConfig()"><svg class="i"><use href="#i-check"></use></svg>应用 Quirks + SMBIOS + Drivers</button>
        <div id="qs-apply-result" style="margin-top:8px"></div>
      </div>
    </div>
  </div>
</div>

<!-- ═══════════════════════════════════════════════════ -->
<!--  EFI 分区挂载助手  -->
<!-- ═══════════════════════════════════════════════════ -->
<div id="tab-efimount" class="tc">
  <div class="card"><h2><svg class="i"><use href="#i-hard-drive"></use></svg>EFI 分区挂载助手</h2>
    <p style="font-size:.79rem;color:var(--text3);margin-bottom:12px">检测磁盘并挂载/卸载 EFI 分区，方便将生成的 EFI 文件复制到系统分区。需要管理员/sudo 权限。</p>
    <button class="btn bs" onclick="loadEfiDisks()" style="margin-bottom:12px"><svg class="i"><use href="#i-refresh"></use></svg>扫描磁盘</button>
    <div id="efi-disks-result" style="margin-top:8px"></div>
    <div id="efi-mount-status" style="margin-top:12px"></div>
  </div>
  <div class="card" id="efi-fs-card" style="display:none">
    <h2><svg class="i"><use href="#i-folder"></use></svg>EFI 文件浏览器</h2>
    <p style="font-size:.79rem;color:var(--text3);margin-bottom:8px">浏览挂载后的 EFI 分区内容，支持拖拽上传、在线编辑 plist、下载备份。</p>
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px">
      <button class="btn bs sm" onclick="efiFsUp()"><svg class="i"><use href="#i-chevron-up"></use></svg>上一级</button>
      <button class="btn bs sm" onclick="efiFsRefresh()"><svg class="i"><use href="#i-refresh"></use></svg>刷新</button>
      <button class="btn bs sm" onclick="efiFsMkdir()"><svg class="i"><use href="#i-folder"></use></svg>新建文件夹</button>
      <span id="efi-fs-crumb" style="align-self:center;font-size:.78rem;color:var(--text2)"></span>
    </div>
    <div id="efi-fs-drop" style="border:2px dashed var(--border);border-radius:8px;padding:16px;text-align:center;color:var(--text3);font-size:.78rem;margin-bottom:8px;cursor:pointer;transition:background .2s" onmousemove="efiFsDropHint(this,event)" ondragover="event.preventDefault();this.style.background='var(--warn-bg)'" ondragleave="this.style.background=''" ondrop="efiFsDrop(event)">
      <svg class="i"><use href="#i-upload"></use></svg>拖拽文件到此处上传到当前目录（也可点击选择）
    </div>
    <input type="file" id="efi-fs-file" multiple style="display:none">
    <div id="efi-fs-list"></div>
    <div id="efi-fs-editor" style="display:none;margin-top:8px">
      <div style="font-size:.8rem;margin-bottom:8px"><b id="efi-fs-editor-title"></b></div>
      <textarea id="efi-fs-editor-text" rows="18" style="width:100%;font-family:ui-monospace,Consolas,monospace;font-size:.78rem;background:var(--bg);color:var(--text);border:1px solid var(--border);border-radius:6px;padding:8px" spellcheck="false"></textarea>
      <div style="margin-top:8px;display:flex;gap:8px">
        <button class="btn bs sm" onclick="efiFsSave()"><svg class="i"><use href="#i-save"></use></svg>保存</button>
        <button class="btn sm" onclick="efiFsCancel()">取消</button>
      </div>
    </div>
    <div id="efi-fs-status" style="margin-top:8px"></div>
  </div>
</div>

<!-- ═══════════════════════════════════════════════════ -->
<!--  引导日志分析器  -->
<!-- ═══════════════════════════════════════════════════ -->
<div id="tab-loganalyze" class="tc">
  <div class="card">
    <h2><svg class="i"><use href="#i-bug"></use></svg>引导日志分析器</h2>
    <p style="font-size:.79rem;color:var(--text3);margin-bottom:12px">
      上传 <code>OpenCore.boot.log</code>（或任意文本日志），自动识别错误、警告和改进建议。
      支持拖拽上传或直接粘贴日志内容。
    </p>

    <!-- 上传区 -->
    <div style="display:flex;gap:12px;flex-wrap:wrap;margin-bottom:12px">
      <button class="btn bs" onclick="logAnalyzePick()" style="flex:1"><svg class="i"><use href="#i-folder-open"></use></svg>选择日志文件</button>
      <button class="btn bs" onclick="logAnalyzePaste()" style="flex:1"><svg class="i"><use href="#i-clipboard"></use></svg>粘贴日志内容</button>
      <button class="btn bs" onclick="logAnalyzeClear()" style="flex:0 0 auto"><svg class="i"><use href="#i-trash"></use></svg>清空</button>
      <input type="file" id="log-analyze-file" accept=".log,.txt" style="display:none">
    </div>

    <!-- 文本预览 -->
    <textarea id="log-analyze-textarea" rows="8" style="width:100%;font-family:ui-monospace,Consolas,monospace;font-size:.76rem;background:var(--bg);color:var(--text);border:1px solid var(--border);border-radius:6px;padding:8px;resize:vertical" placeholder="日志内容将显示在这里…"></textarea>
    <div id="log-analyze-charcount" style="font-size:.75rem;color:var(--text3);margin-top:4px;text-align:right">0 字符</div>

    <!-- 分析按钮 -->
    <div style="margin-top:12px;display:flex;gap:8px;align-items:center">
      <button class="btn bp" onclick="runLogAnalyze()" id="log-analyze-btn"><svg class="i"><use href="#i-search"></use></svg>分析日志</button>
      <span id="log-analyze-loading" style="font-size:.78rem;color:var(--text3);display:none">分析中…</span>
    </div>

    <!-- 结果区 -->
    <div id="log-analyze-results" style="margin-top:16px"></div>
  </div>
</div>

</main>
</div>

<div class="sb">
  <div>状态: <span id="st">连接中…</span></div>
  <div>目录: <span id="sd">-</span></div>
</div>
<div id="tc"></div>

<script>
// ── 主题切换 ─────────────────────────────────
function applyTheme(theme){
  document.documentElement.setAttribute("data-theme",theme);
  const btn=$("theme-btn");
  const dark=theme!=="light";
  btn.innerHTML=`<svg class="i"><use href="#i-${dark?"moon":"sun"}"></use></svg>`;
  btn.title=dark?"切换到浅色主题":"切换到深色主题";
  btn.setAttribute("aria-label",btn.title);
  localStorage.setItem("efi-theme",theme);
}
function toggleTheme(){
  const cur=document.documentElement.getAttribute("data-theme")||"dark";
  applyTheme(cur==="dark"?"light":"dark");
}
// ── 全局 ────────────────────────────────────
let cfgData=null,cfgPath="";
let plistData=null,plistPath="";
let kextAll=[],acpiAll=[];
let drvCfg=null,ocDrv={},ocTool={};
let wGuide={};
const $=id=>document.getElementById(id);
const q=s=>document.querySelector(s);

function toast(msg,t="success"){
  const el=document.createElement("div");
  el.className=`t ${t}`;el.textContent=msg;
  $("tc").appendChild(el);setTimeout(()=>el.remove(),3200);
}

// ── EFI 编辑器（独立页面）跳转 ───────────────
function openEditor(){
  window.open('/editor', '_blank');
}

// ── Nav ─────────────────────────────────────
function nav(name,el){
  document.querySelectorAll(".tc").forEach(t=>t.classList.remove("active"));
  document.querySelectorAll(".ni").forEach(n=>n.classList.remove("active"));
  $(`tab-${name}`).classList.add("active");
  if(el)el.classList.add("active");
  ({
    kext:()=>loadKexts(),
    efi:()=>loadEFITree(),
    log:()=>loadLog(),
    dashboard:()=>{loadSI();loadTasks();loadHealth();},
    smbios:()=>loadSMBIOS(),
    macos:()=>loadMacosVers(),
    acpi:()=>{loadACPI();loadACPIInst();},
    oc:()=>{loadOCRel();initOCChk();},
    drv:()=>{loadDrvTbl();},
    ba:()=>initBA(),
    wizard:()=>loadWzGuide(),
    settings:()=>loadSettings(),
    credits:()=>loadCredits(),
    projects:()=>loadProjects(),
    backup:()=>loadBackups(),
    hardware:()=>{},
    gpu:()=>loadGpuCatalog(),
    quickstart:()=>qsInit(),
    efimount:()=>loadEfiDisks(),
  }[name]||(() => {}))();
}

// ── 工具函数 ──────────────────────────────────
/** HTML 转义：防止文件名中的 <script> 等标签触发 XSS */
function escapeHtml(s){
  return String(s)
    .replace(/&/g,"&amp;")
    .replace(/</g,"&lt;")
    .replace(/>/g,"&gt;")
    .replace(/"/g,"&quot;")
    .replace(/'/g,"&#039;");
}

// ── API ─────────────────────────────────────
// Token 存于 sessionStorage，不挂到 window（减少扩展读取风险）
let _efiTok="";
async function _ensureTok(force){
  if(_efiTok && !force) return;
  if(force){ _efiTok=""; sessionStorage.removeItem("_efi_tok"); }
  _efiTok=sessionStorage.getItem("_efi_tok")||"";
  if(!_efiTok){
    try{
      const r=await fetch("/api/token");
      const d=await r.json();
      _efiTok=d.token||"";
      if(_efiTok) sessionStorage.setItem("_efi_tok",_efiTok);
    }catch(e){console.error("Token 获取失败",e);}
  }
}
/** 服务重启后会话 Token 会更换，旧页面持有失效 Token 时自动重新取一次并重试 */
async function api(m,p,b,_retried){
  await _ensureTok();
  const o={method:m,headers:{"Content-Type":"application/json","X-EFI-Token":_efiTok}};
  if(b)o.body=JSON.stringify(b);
  const r=await fetch(p,o);
  const d=await r.json();
  if(!_retried && d && d.error==="未授权：Token 无效"){
    await _ensureTok(true);
    return api(m,p,b,true);
  }
  return d;
}

// ── SSE ─────────────────────────────────────
// EventSource 不支持自定义 Header，通过 URL 传 token（仅 SSE 连接使用此方式）
let _sseRetry=0;
async function _connectSSE(){
  await _ensureTok();
  const sock=new EventSource("/events?_t="+encodeURIComponent(_efiTok));
  sock.addEventListener("connected",()=>{_sseRetry=0;$("st").textContent="已连接 ";});
  sock.addEventListener("log",e=>{const d=JSON.parse(e.data);appendLog(d);});
  sock.addEventListener("progress",e=>{const d=JSON.parse(e.data);updTask(d.task_id,d.progress,d.status,d.detail);});
  sock.addEventListener("kext_installed",()=>loadKexts());
  sock.addEventListener("acpi_installed",()=>loadACPIInst());
  sock.addEventListener("oc_downloaded",e=>{toast("OpenCore 下载完成，可安装到 EFI","success");loadEFITree();});
  sock.addEventListener("efi_updated",()=>loadEFITree());
  sock.onerror=()=>{
    $("st").textContent="连接断开";
    if(_sseRetry<3){
      _sseRetry++;
      setTimeout(async()=>{ sock.close(); await _ensureTok(true); es=await _connectSSE(); },2000);
    }
  };
  return sock;
}
let es;
function appendLog(d){
  const box=$("log-box");
  const div=document.createElement("div");
  div.className=`l${d.level[0]}`;
  div.textContent=`[${d.time}] [${d.level}] ${d.message}`;
  box.appendChild(div);box.scrollTop=box.scrollHeight;
}

// ── 任务条 ──────────────────────────────────
function updTask(id,progress,status,detail){
  const c=$("tw");
  if(c.querySelector("p"))c.innerHTML="";
  let w=document.getElementById(`tk-${id}`);
  if(!w){w=document.createElement("div");w.id=`tk-${id}`;w.style="margin-bottom:8px";c.appendChild(w);}
  const col=status==="error"?"var(--danger)":status==="done"?"var(--accent)":"var(--info)";
  w.innerHTML=`<div style="display:flex;justify-content:space-between;font-size:.74rem;margin-bottom:1px"><span style="color:var(--text2)">${id}</span><span style="color:${col}">${status}</span></div>
    <div class="pw"><div class="pb" style="width:${progress}%;background:${col}"></div></div>
    <div style="font-size:.71rem;color:var(--text3);margin-top:1px">${detail}</div>`;
}

// ── 系统信息 ─────────────────────────────────
async function loadSI(){
  const d=await api("GET","/api/system/info");
  $("si-dir").value=d.base_dir||"-";
  $("si-free").value=`${d.disk_free_gb} GB / ${d.disk_total_gb} GB`;
  $("si-py").value=(d.python_version||"").split(" ")[0];
  $("si-kexts").value=d.kext_count??"-";
  $("si-efis").value=d.efi_count??"-";
  $("si-acpi").value=d.acpi_count??"-";
  $("sd").textContent=d.base_dir||"-";
}
async function loadTasks(){
  const d=await api("GET","/api/tasks");
  const c=$("tw");
  if(!Object.keys(d).length){c.innerHTML='<p style="color:var(--text3);font-size:.8rem">暂无任务</p>';return;}
  c.innerHTML="";
  for(const [id,t]of Object.entries(d))updTask(id,t.progress,t.status,t.detail);
}
async function clearTasks(){
  const r=await api("POST","/api/tasks/clear");
  if(r.removed!==undefined)toast(r.message||"清除完成","success");
  await loadTasks();
}

// ── 健康检查 ───────────────────────────────────
const HEALTH_TAB_LABELS={
  config:"config.plist 编辑",efi:"EFI 目录",kext:"Kext",
  acpi:"SSDT",smbios:"SMBIOS",drv:"UEFI Drivers",ba:"Boot Args",oc:"OpenCore"
};
async function loadHealth(){
  const el=$("health-body");
  if(!el)return;
  el.innerHTML='<p style="color:var(--text4);font-size:.82rem">正在检查...</p>';
  try{
    const r=await api("GET","/api/health/check");
    renderHealth(r);
  }catch(e){
    el.innerHTML='<p style="color:var(--lb-err);font-size:.82rem">检查失败: '+escapeHtml(e.message||e)+'</p>';
  }
}
function renderHealth(r){
  const el=$("health-body");
  const s=r.summary||{errors:0,warnings:0,info:0};
  const total=(s.errors||0)+(s.warnings||0)+(s.info||0);

  // 总体状态横幅
  let bannerColor,bannerBg,bannerIcon,bannerText;
  if(r.status==="healthy"){
    bannerColor="var(--ok-text)";bannerBg="var(--ok-bg)";bannerIcon="";bannerText="一切正常，EFI 配置已就绪";
  }else if(r.status==="error"){
    bannerColor="var(--lb-err)";bannerBg="var(--hc-err-bg)";bannerIcon="";bannerText=`发现 ${s.errors} 个错误，需要修复后才能启动`;
  }else if(r.status==="warning"){
    bannerColor="var(--lb-warn)";bannerBg="var(--hc-warn-bg)";bannerIcon="";bannerText=`发现 ${s.warnings} 个警告，建议处理`;
  }else{
    bannerColor="var(--blue-hl)";bannerBg="var(--hc-info-bg)";bannerIcon="";bannerText=`有 ${s.info} 条建议`;
  }

  let html=`<div style="display:flex;align-items:center;gap:10px;padding:12px 14px;background:${bannerBg};border-radius:8px;margin-bottom:12px">
    <span style="font-size:1.6rem">${bannerIcon}</span>
    <div>
      <div style="font-size:.92rem;font-weight:600;color:${bannerColor}">${bannerText}</div>
      <div style="font-size:.74rem;color:var(--text4);margin-top:2px">`;
  if(r.config_found){
    html+=`config.plist 已加载 · Kext ${r.kext_count||0} 个 · SSDT ${r.acpi_count||0} 个 · OpenCore ${r.oc_installed?"已安装":"未安装"}`;
  }else{
    html+=`config.plist 未找到`;
  }
  html+=`</div></div></div>`;

  // 问题列表
  if(total>0){
    html+=`<div style="display:grid;gap:6px">`;
    for(const i of (r.issues||[])){
      const icon=i.level==="error"?"":i.level==="warn"?"":"";
      const tabLabel=HEALTH_TAB_LABELS[i.tab]||"";
      const actionBtn=tabLabel?`<button class="btn bs sm" style="padding:2px 8px;font-size:.75rem;white-space:nowrap" onclick="nav('${i.tab}',q('[data-tab=${i.tab}]'))">去修复 →</button>`:"";
      html+=`<div style="display:flex;align-items:center;gap:8px;padding:8px 12px;background:var(--bg3);border-radius:6px;border-left:3px solid ${i.level==="error"?"var(--lb-err)":i.level==="warn"?"var(--lb-warn)":"var(--blue-hl)"}">
        <span style="font-size:.9rem">${icon}</span>
        <span style="flex:1;font-size:.8rem;line-height:1.4">${escapeHtml(i.msg)}</span>
        ${actionBtn}
      </div>`;
    }
    html+=`</div>`;
  }

  // 底部统计
  if(total>0){
    html+=`<div style="margin-top:12px;font-size:.74rem;color:var(--text4);text-align:right">
      ${s.errors||0} 错误 · ${s.warnings||0} 警告 · ${s.info||0} 建议
    </div>`;
  }

  el.innerHTML=html;
}

// ── 平台向导 ─────────────────────────────────
async function loadWzGuide(){wGuide=await api("GET","/api/platform/guide");}
function wzPreview(){
  const key=$("wz-p").value;
  if(!key){$("wz-prev").style.display="none";return;}
  const g=wGuide[key];if(!g)return;
  $("wz-prev").style.display="block";
  $("wz-sm").textContent=g.smbios;
  $("wz-kx").innerHTML=(g.kexts||[]).map(k=>`<span class="tag">${escapeHtml(k)}</span>`).join("");
  $("wz-ss").innerHTML=(g.ssdts||[]).map(s=>`<span class="tag">${escapeHtml(s)}</span>`).join("");
  $("wz-dr").innerHTML=(g.drivers||[]).map(d=>`<span class="tag">${escapeHtml(d)}</span>`).join("");
  $("wz-ba").textContent=g.boot_args||"";
}
async function wzApply(){
  const key=$("wz-p").value,path=$("wz-c").value||cfgPath;
  if(!key){toast("请选择平台","warn");return;}
  if(!path){toast("请填写 config.plist 路径","warn");return;}
  const r=await api("POST","/api/platform/apply",{platform:key,config_path:path});
  toast(r.message||r.error,r.error?"error":"success");
}
async function wzDlAll(){
  const key=$("wz-p").value;if(!key){toast("请先选择平台","warn");return;}
  const g=wGuide[key];
  for(const n of(g.kexts||[]))api("POST","/api/kext/download",{name:n}).catch(()=>{});
  for(const n of(g.ssdts||[]))api("POST","/api/acpi/download",{name:n}).catch(()=>{});
  nav("dashboard",q("[data-tab=dashboard]"));
  toast(`后台下载 ${g.kexts.length} Kext + ${(g.ssdts||[]).length} SSDT，请查看任务进度`,"success");
}

// ── EFI 结构 ─────────────────────────────────
async function createEFI(){
  const name=$("efi-n").value.trim()||"MyHackintosh";
  const r=await api("POST","/api/efi/create",{name});
  if(r.error){toast(r.error,"error");return;}
  toast(r.message,"success");
  cfgPath=r.config_plist;
  ["cfg-p","sb-p","ba-p","acpi-cfg","wz-c","oc-tgt"].forEach(id=>{
    const el=$(id);if(el){el.value=id==="oc-tgt"?r.path:r.config_plist;}
  });
  loadEFITree();
}
async function loadEFITree(){
  const d=await api("GET","/api/efi/structure");
  $("efi-root").textContent="根目录: "+d.root;
  if(!d.entries.length){$("efi-tree").innerHTML='<p style="color:var(--text3)">EFI 目录为空</p>';return;}
  $("efi-tree").innerHTML=d.entries.map(e=>`
    <div class="ti ${e.is_dir?"td":"tf"}">
      ${e.is_dir?"":""} ${escapeHtml(e.path)}
      ${!e.is_dir?`<span style="color:var(--text3);font-size:.7rem"> (${e.size}B)</span>`:""}
    </div>`).join("");
}

// ── OpenCore .efi ─────────────────────────────
async function loadOCRel(refresh){
  const el=$("oc-latest");
  el.textContent=refresh?"正在重新获取最新版本…":"正在获取最新版本…";
  const r=await api("GET","/api/oc/releases"+(refresh?"?refresh=1":""));
  if(r.error){
    el.style.color="var(--warn)";
    el.textContent=`无法获取: ${r.error}${r.detail?"（"+r.detail+"）":""} · 可点「重新获取」重试`;
    return;
  }
  el.style.color="";
  el.textContent=`最新版本: ${r.tag}   发布: ${(r.published_at||"").slice(0,10)}   ${r.cached?"缓存":"已重新获取"} ${r.fetched_at||""}`;
}
async function initOCChk(){
  [ocDrv,ocTool]=await Promise.all([api("GET","/api/oc/drivers"),api("GET","/api/oc/tools")]);
  const defaults=["OpenRuntime.efi","OpenHfsPlus.efi","ResetNvramEntry.efi"];
  $("oc-drv-chk").innerHTML=Object.entries(ocDrv).map(([n,i])=>`
    <label class="ci" title="${i.desc}">
      <input type="checkbox" value="${n}" ${(i.required||defaults.includes(n))?"checked":""}> ${n}
    </label>`).join("");
  const toolDef=["OpenShell.efi"];
  $("oc-tool-chk").innerHTML=Object.entries(ocTool).map(([n,i])=>`
    <label class="ci" title="${i.desc}">
      <input type="checkbox" value="${n}" ${toolDef.includes(n)?"checked":""}> ${n}
    </label>`).join("");
}
async function dlOC(){
  const r=await api("POST","/api/oc/download",{arch:$("oc-arch").value});
  if(r.task_id){updTask(r.task_id,0,"queued","准备下载 OpenCore…");
    nav("dashboard",q("[data-tab=dashboard]"));toast("OpenCore 下载任务已启动","success");}
}
async function installOC(){
  const tgt=$("oc-tgt").value;if(!tgt){toast("请填写目标目录","warn");return;}
  const arch=$("oc-arch").value;
  const drivers=[...$("oc-drv-chk").querySelectorAll("input:checked")].map(e=>e.value);
  const tools  =[...$("oc-tool-chk").querySelectorAll("input:checked")].map(e=>e.value);
  const res=$("oc-res").checked;
  const r=await api("POST","/api/oc/install",{efi_target:tgt,arch,drivers,tools,resources:res});
  toast(r.message||r.error,r.error?"error":"success");
  if(!r.error)loadEFITree();
}

// ── Kext ─────────────────────────────────────
async function loadKexts(){
  const [cat,inst]=await Promise.all([api("GET","/api/kext/list"),api("GET","/api/kext/installed")]);
  kextAll=cat;renderKexts(cat);
  const il=$("kext-inst");
  if(inst.kexts.length){
    il.innerHTML=`<div style="margin-bottom:8px;color:var(--text3);font-size:.77rem">目录: ${inst.dir}</div>`
      +`<div style="display:flex;flex-wrap:wrap;gap:6px">`
      +inst.kexts.map(k=>`<div style="display:flex;align-items:center;gap:4px;background:var(--bg3);border:1px solid var(--border);border-radius:6px;padding:4px 9px">
        <span style="font-size:.82rem">${escapeHtml(k)}</span>
        <button class="btn bi sm" onclick="deploySingleKext('${escapeHtml(k).replace(/'/g, "\\'")}')" title="部署到 EFI/OC/Kexts/"><svg class=i><use href=#i-terminal></use></svg></button>
        </div>`).join("")+`</div>`;
    $("kext-deploy-area").style.display="block";
  }else{
    il.innerHTML='<p style="color:var(--text3)">尚未安装 Kext</p>';
    $("kext-deploy-area").style.display="none";
  }
}
function renderKexts(data){
  $("kext-grid").innerHTML=data.map(k=>`
    <div class="ic-card">
      <h3>${escapeHtml(k.name)} ${k.installed?'<span class="BI">已安装</span>':'<span class="BM">未安装</span>'}</h3>
      <p>${escapeHtml(k.desc)}</p>
      <div class="sub">${escapeHtml(k.repo)}</div>
      <div style="display:flex;gap:4px;margin-top:4px">
        <button class="btn bp sm" onclick="dlKext('${escapeHtml(k.name).replace(/'/g, "\\'")}')">下载</button>
        ${k.installed?`<button class="btn bi sm" onclick="deploySingleKext('${escapeHtml(k.name+'.kext').replace(/'/g, "\\'")}')" title="部署到 EFI">部署</button>`:""}
        ${k.installed?`<button class="btn bd sm" onclick="delKext('${escapeHtml(k.name).replace(/'/g, "\\'")}')"><svg class=i><use href=#i-trash></use></svg></button>`:""}
      </div>
    </div>`).join("");
}
function filterKexts(){const q=$("kq").value.toLowerCase();renderKexts(kextAll.filter(k=>k.name.toLowerCase().includes(q)||k.desc.includes(q)));}
async function dlKext(name){
  const r=await api("POST","/api/kext/download",{name});
  if(r.task_id){updTask(r.task_id,0,"queued",`准备下载 ${name}`);
    nav("dashboard",q("[data-tab=dashboard]"));toast(`下载 ${name} 已启动`);}
}
async function delKext(name){
  if(!confirm(`确认删除 ${name}？`))return;
  const r=await api("POST","/api/kext/delete",{name});
  toast(r.message||r.error,r.error?"error":"success");loadKexts();
}
async function importLocalKext(){
  const path=$("kext-local-path").value.trim();
  if(!path){toast("请填写 .kext 路径","warn");return;}
  const st=$("kext-import-status");
  st.innerHTML='<span style="color:var(--text3)">导入中…</span>';
  const r=await api("POST","/api/kext/import",{path});
  if(r.error){st.innerHTML=`<span style="color:var(--danger)">${r.error}</span>`;toast(r.error,"error");}
  else{
    st.innerHTML=`<span style="color:var(--accent)">${r.message}</span>`;
    toast(r.message,"success");
    loadKexts();
    $("kext-local-path").value="";
  }
}
async function deploySingleKext(kextName){
  const tgt=$("kext-deploy-target")?$("kext-deploy-target").value.trim():"";
  const r=await api("POST","/api/kext/deploy",{name:kextName,efi_target:tgt});
  toast(r.message||r.error,r.error?"error":"success");
  if(!r.error)loadEFITree();
}
async function deployKexts(){
  const inst=await api("GET","/api/kext/installed");
  if(!inst.kexts.length){toast("没有已安装的 Kext","warn");return;}
  const tgt=$("kext-deploy-target").value.trim();
  let ok=0,fail=0;
  for(const k of inst.kexts){
    const r=await api("POST","/api/kext/deploy",{name:k,efi_target:tgt});
    r.error?fail++:ok++;
  }
  toast(`部署完成：${ok} 成功 ${fail>0?fail+"失败":""}`,fail?"warn":"success");
  loadEFITree();
}

// ── ACPI ─────────────────────────────────────
async function loadACPI(){
  const cat=await api("GET","/api/acpi/catalog");
  acpiAll=cat;
  $("acpi-grid").innerHTML=cat.map(s=>{
    const na=s.available===false;
    const isOC=s.source==='opencore_release';
    const ocAvail=s.oc_release_available===true;  // url 源但 OC Release 里有同名文件
    const ocNA=isOC&&!s.oc_release_available;
    const dimmed=na||ocNA;
    let badge;
    if(na) badge='<span class="BM">不可用</span>';
    else if(isOC) badge='<span style="font-size:.7rem;background:var(--bg4);color:var(--info);border-radius:4px;padding:1px 4px">OC Release</span>&nbsp;'+(s.installed?'<span class="BI">已提取</span>':'<span class="BM">未提取</span>');
    else if(ocAvail) badge='<span style="font-size:.7rem;background:var(--bg4);color:var(--ok);border-radius:4px;padding:1px 4px">OC 缓存</span>&nbsp;'+(s.installed?'<span class="BI">已下载</span>':'<span class="BM">未下载</span>');
    else badge=s.installed?'<span class="BI">已下载</span>':'<span class="BM">未下载</span>';
    let actionBtn;
    if(na) actionBtn=`<button class="btn bp sm" disabled style="cursor:not-allowed;opacity:.5">不可用</button>`;
    else if(ocNA) actionBtn=`<button class="btn bp sm" disabled style="cursor:not-allowed;opacity:.5" title="请先在「OpenCore .efi」页面下载 OpenCore Release">需先下载 OC</button>`;
    else if(isOC) actionBtn=`<button class="btn bp sm" onclick="dlSSdt('${escapeHtml(s.name).replace(/'/g, "\\'")}')">从 OC 提取</button>`;
    else if(ocAvail) actionBtn=`<button class="btn bp sm" onclick="dlSSdt('${escapeHtml(s.name).replace(/'/g, "\\'")}')" title="OC Release 中已有同名文件，将直接从本地复制（不消耗代理）">从 OC 提取</button>`;
    else actionBtn=`<button class="btn bp sm" onclick="dlSSdt('${escapeHtml(s.name).replace(/'/g, "\\'")}')">下载</button>`;
    return `
    <div class="ic-card"${dimmed?' style="opacity:.6"':''}>
      <h3>${escapeHtml(s.name)} ${badge}</h3>
      <p>${escapeHtml(s.desc)}</p>
      <div class="sub">平台: ${escapeHtml(s.platforms.join(", "))}</div>
      <div class="sub">文件: ${escapeHtml(s.filename)}</div>
      ${na?`<div class="sub" style="color:var(--warn)">${escapeHtml(s.unavailable_reason||"暂无可用下载源")}</div>`:""}
      ${ocNA?`<div class="sub" style="color:var(--warn)">需先在「OpenCore .efi」页面下载 OpenCore Release</div>`:""}
      ${ocAvail&&!isOC?`<div class="sub" style="color:var(--ok)">OpenCore Release 已有同名文件，将直接复制避免下载</div>`:""}
      <div style="display:flex;gap:4px;margin-top:4px">
        ${actionBtn}
        ${s.installed?`<button class="btn bd sm" onclick="delSSdt('${escapeHtml(s.filename).replace(/'/g, "\\'")}')"><svg class=i><use href=#i-trash></use></svg></button>`:""}
      </div>
    </div>`;}).join("");
}
async function loadACPIInst(){
  const d=await api("GET","/api/acpi/installed");
  const inst=$("acpi-inst");
  if(d.files.length){
    inst.innerHTML=`<div style="margin-bottom:4px;color:var(--text3)">目录: ${d.dir}</div>`
      +d.files.map(f=>`<div style="padding:1px 0">${escapeHtml(f)}</div>`).join("");
    $("acpi-reg").style.display="block";
  }else{
    inst.innerHTML='<p style="color:var(--text3)">尚未下载 SSDT</p>';
    $("acpi-reg").style.display="none";
  }
}
async function dlSSdt(name){
  const r=await api("POST","/api/acpi/download",{name});
  if(r.task_id){updTask(r.task_id,0,"queued",`准备下载 ${name}`);
    nav("dashboard",q("[data-tab=dashboard]"));toast(`下载 ${name} 已启动`);}
}
async function delSSdt(filename){
  const r=await api("POST","/api/acpi/delete",{filename});
  toast(r.message||r.error,r.error?"error":"success");loadACPIInst();loadACPI();
}
async function detectCfgForACPI(){
  const r=await api("GET","/api/config/read");
  if(r.error){toast(r.error,"error");return;}
  $("acpi-cfg").value=r.path;toast("已检测到 config.plist");
}
async function regAllACPI(){
  const cfg=$("acpi-cfg").value||cfgPath;
  if(!cfg){toast("请先填写 config.plist 路径","warn");return;}
  const d=await api("GET","/api/acpi/installed");
  if(!d.files.length){toast("没有已下载的 SSDT","warn");return;}
  const r=await api("POST","/api/acpi/register",{config_path:cfg,filenames:d.files});
  toast(r.message||r.error,r.error?"error":"success");
  if(!r.error)loadEFITree();
}

// ── Drivers ──────────────────────────────────
async function loadDrvTbl(){
  const cat=await api("GET","/api/oc/drivers");
  $("drv-tbl").innerHTML=Object.entries(cat).map(([n,i])=>`
    <tr><td>${escapeHtml(n)}</td><td>${escapeHtml(i.desc)}</td><td>${i.required?'<span class="BI">必装</span>':'可选'}</td></tr>`).join("");
}
let _drvCfgPath="";
async function loadDrvCfg(){
  const r=await api("GET","/api/drivers/config");
  if(r.error){toast(r.error,"error");return;}
  _drvCfgPath=r.config_path;
  const info=$("drv-info");
  info.style.display="block";
  info.textContent=`config.plist: ${r.config_path}   |   Drivers 目录: ${r.driver_dir}`;
  // 合并目录文件和目录表
  const allFiles=[...new Set([...r.files,...Object.keys(r.catalog||{})])].sort();
  // 已注册的按顺序作为初始 _drvOrder
  _drvOrder=[...(r.registered||[])];
  $("drv-chk").innerHTML=allFiles.map(f=>`
    <label class="ci">
      <input type="checkbox" value="${escapeHtml(f)}" ${r.registered.includes(f)?"checked":""} onchange="_syncDrvCheckboxes()"> ${escapeHtml(f)}
    </label>`).join("");
  renderDrvSortable();
  $("drv-list").style.display="block";
  toast("Drivers 配置已加载");
}
async function applyDrv(){
  if(!_drvCfgPath){toast("请先加载配置","warn");return;}
  const drivers=_drvOrder.map(f=>({Path:f,Enabled:true}));
  if(!drivers.length){toast("请至少选择一个 Driver","warn");return;}
  const r=await api("POST","/api/drivers/apply",{config_path:_drvCfgPath,drivers});
  toast(r.message||r.error,r.error?"error":"success");
}

// ── Config.plist ──────────────────────────────
async function detectCfg(){
  const r=await api("GET","/api/config/read");
  if(r.error){toast(r.error,"error");return;}
  $("cfg-p").value=r.path;cfgPath=r.path;cfgData=r.data;
  renderCfg();toast("config.plist 已加载");
}
async function loadCfg(){
  const p=$("cfg-p").value.trim();if(!p){toast("请输入路径","warn");return;}
  const r=await api("GET",`/api/plist/read?path=${encodeURIComponent(p)}`);
  if(r.error){toast(r.error,"error");return;}
  cfgPath=p;cfgData=r.data;renderCfg();toast("已加载");
}
function cGet(kp){if(!cfgData)return undefined;let n=cfgData;for(const k of kp.split(".")){if(n==null)return undefined;n=n[k];}return n;}
function cSet(kp,v){if(!cfgData)return;const ks=kp.split(".");let n=cfgData;for(const k of ks.slice(0,-1)){if(n==null)return;n=n[k];}n[ks[ks.length-1]]=v;}
function renderCfg(){
  if(!cfgData)return;
  $("cfg-save").style.display="block";
  const s=$("cfg-sections");
  s.innerHTML=`
    <div class="fr">
      <div><label>SecureBootModel</label>
        <select onchange="cSet('Misc.Security.SecureBootModel',this.value)">
          ${["Disabled","Default","j137ap","j680ap"].map(v=>`<option ${cGet("Misc.Security.SecureBootModel")===v?"selected":""}>${v}</option>`).join("")}
        </select></div>
      <div><label>Timeout（秒）</label>
        <input type="number" value="${cGet('Misc.Boot.Timeout')??5}" onchange="cSet('Misc.Boot.Timeout',parseInt(this.value))"></div>
    </div>
    <div class="fr">
      <div><label>ShowPicker</label>
        <select onchange="cSet('Misc.Boot.ShowPicker',this.value==='true')">
          <option value="true" ${cGet("Misc.Boot.ShowPicker")===true?"selected":""}>true</option>
          <option value="false" ${cGet("Misc.Boot.ShowPicker")===false?"selected":""}>false</option>
        </select></div>
      <div><label>PickerMode</label>
        <select onchange="cSet('Misc.Boot.PickerMode',this.value)">
          ${["Builtin","External","Apple"].map(v=>`<option ${cGet("Misc.Boot.PickerMode")===v?"selected":""}>${v}</option>`).join("")}
        </select></div>
    </div>
    <hr class="dv">
    <h3 style="font-size:.82rem;color:var(--text2);margin-bottom:8px">Kernel Quirks</h3>
    <div class="g3">${[
      ["DisableIoMapper","Kernel.Quirks.DisableIoMapper"],
      ["DisableLinkeditJettison","Kernel.Quirks.DisableLinkeditJettison"],
      ["PanicNoKextDump","Kernel.Quirks.PanicNoKextDump"],
      ["PowerTimeoutKernelPanic","Kernel.Quirks.PowerTimeoutKernelPanic"],
      ["AppleCpuPmCfgLock","Kernel.Quirks.AppleCpuPmCfgLock"],
      ["AppleXcpmCfgLock","Kernel.Quirks.AppleXcpmCfgLock"],
      ["XhciPortLimit","Kernel.Quirks.XhciPortLimit"],
      ["LapicKernelPanic","Kernel.Quirks.LapicKernelPanic"],
      ["ProvideCurrentCpuInfo","Kernel.Quirks.ProvideCurrentCpuInfo"],
    ].map(([l,k])=>`<label class="ci"><input type="checkbox" ${cGet(k)?"checked":""} onchange="cSet('${k}',this.checked)"> ${l}</label>`).join("")}</div>
    <hr class="dv">
    <h3 style="font-size:.82rem;color:var(--text2);margin-bottom:8px">Booter Quirks</h3>
    <div class="g3">${[
      ["AvoidRuntimeDefrag","Booter.Quirks.AvoidRuntimeDefrag"],
      ["EnableSafeModeSlide","Booter.Quirks.EnableSafeModeSlide"],
      ["ProvideCustomSlide","Booter.Quirks.ProvideCustomSlide"],
      ["RebuildAppleMemoryMap","Booter.Quirks.RebuildAppleMemoryMap"],
      ["SetupVirtualMap","Booter.Quirks.SetupVirtualMap"],
      ["SyncRuntimePermissions","Booter.Quirks.SyncRuntimePermissions"],
      ["DevirtualiseMmio","Booter.Quirks.DevirtualiseMmio"],
      ["EnableWriteUnprotector","Booter.Quirks.EnableWriteUnprotector"],
    ].map(([l,k])=>`<label class="ci"><input type="checkbox" ${cGet(k)?"checked":""} onchange="cSet('${k}',this.checked)"> ${l}</label>`).join("")}</div>`;
}
async function saveCfg(){
  if(!cfgPath||!cfgData){toast("请先加载 config.plist","warn");return;}
  // 保存前校验
  const v = await api("POST","/api/plist/validate",{data:cfgData});
  if(v.issues && v.issues.length > 0){
    const errors = v.issues.filter(i=>i.level==="error");
    if(errors.length > 0){
      if(!confirm(`配置存在 ${errors.length} 个错误，仍要保存吗？\n\n${errors.map(e=>""+e.msg).join("\n")}`)) return;
    }
  }
  const r=await api("POST","/api/config/save",{path:cfgPath,data:cfgData});
  toast(r.message||r.error,r.error?"error":"success");
}
async function validateCfg(){
  if(!cfgData){toast("请先加载 config.plist","warn");return;}
  const r = await api("POST","/api/plist/validate",{data:cfgData});
  let msg = "校验结果:\n";
  if(r.valid && (!r.issues || r.issues.length===0)){
    msg += "配置看起来正常，未发现明显问题。";
    toast(msg.replace(/\n/g," "),"success");
    return;
  }
  for(const i of r.issues||[]){
    const icon = i.level==="error" ? "" : i.level==="warn" ? "" : "";
    msg += `${icon} [${i.level}] ${i.msg}\n`;
  }
  // 用 alert 显示完整信息（toast 太短）
  alert(msg);
}

// ── SMBIOS ───────────────────────────────────
async function loadSMBIOS(){
  const m=await api("GET","/api/smbios/models");
  $("sb-m").innerHTML=m.map(v=>`<option>${v}</option>`).join("");
  if(cfgData){
    const cur=cGet("PlatformInfo.Generic.SystemProductName");
    if(cur)$("sb-m").value=cur;
  }
  if(cfgPath)$("sb-p").value=cfgPath;
}
function genRand(){
  const h=()=>Math.floor(Math.random()*16).toString(16).toUpperCase();
  const r=(n)=>[...Array(n)].map(h).join("");
  const uuid=()=>{const s=()=>r(8);return `${s().slice(0,8)}-${s().slice(0,4)}-${s().slice(0,4)}-${s().slice(0,4)}-${s()}`;};
  $("sb-r").value=r(12);
  $("sb-s").value="C02"+r(12).slice(0,9);
  $("sb-b").value=r(17);
  $("sb-u").value=uuid();
}
async function applySmb(){
  const path=$("sb-p").value||cfgPath;if(!path){toast("请填写路径","warn");return;}
  const r=await api("POST","/api/smbios/apply",{
    path,model:$("sb-m").value,mlb:$("sb-b").value,
    serial:$("sb-s").value,rom:$("sb-r").value,uuid:$("sb-u").value
  });
  toast(r.message||r.error,r.error?"error":"success");
}

// ── Boot Args ────────────────────────────────
const BA_PRE=[
  {l:"-v",t:"啰嗦模式"},{l:"keepsyms=1",t:"崩溃保留符号"},
  {l:"debug=0x100",t:"内核调试"},{l:"alcid=1",t:"ALC 声卡 ID"},
  {l:"-wegnoegpu",t:"禁用独显"},{l:"igfxonln=1",t:"强制核显在线"},
  {l:"npci=0x2000",t:"PCI 配置修复"},{l:"agdpmod=pikera",t:"修复 Navi 黑屏"},
  {l:"revpatch=sbvmm",t:"RestrictEvents SB patch"},
];
const BA_DOC=[
  ["-v","啰嗦模式，显示详细启动信息"],["keepsyms=1","崩溃时保留符号名称"],
  ["alcid=X","AppleALC 声卡布局 ID"],["debug=0x100","禁止首次错误触发 panic"],
  ["-wegnoegpu","强制禁用独显（笔记本省电）"],["igfxonln=1","强制核显保持在线"],
  ["agdpmod=pikera","修复 Navi GPU 黑屏"],["npci=0x2000","修复 PCI 配置空间问题"],
  ["revpatch=sbvmm,cpuname","RestrictEvents 补丁"],["msgbuf=1048576","增大内核消息缓冲"],
  ["-liludbgall","Lilu 全量调试日志"],["cpus=1","限制单核（排查问题）"],
];
function initBA(){
  if(cfgPath)$("ba-p").value=cfgPath;
  if(cfgData){const ba=cGet("NVRAM.Add.7C436110-AB2A-4BBB-A880-FE41995C9F82.boot-args");if(ba)$("ba-a").value=ba;}
  $("ba-pre").innerHTML=BA_PRE.map(p=>`<span class="tag" title="${p.t}" onclick="addBA('${p.l}')">+ ${p.l}</span>`).join("");
  $("ba-tbl").innerHTML=BA_DOC.map(([a,d])=>`<tr><td>${a}</td><td>${d}</td></tr>`).join("");
}
function addBA(arg){const c=$("ba-a").value.trim();if(!c.split(" ").includes(arg))$("ba-a").value=(c?c+" ":"")+arg;}
async function applyBA(){
  const path=$("ba-p").value||cfgPath;if(!path){toast("请填写路径","warn");return;}
  const r=await api("POST","/api/bootargs/update",{path,args:$("ba-a").value});
  toast(r.message||r.error,r.error?"error":"success");
}

// ── macOS ────────────────────────────────────
const MACOS_VERSIONS_LOCAL = [
  {name:"High Sierra (10.13)", note:""},
  {name:"Mojave (10.14)",      note:""},
  {name:"Catalina (10.15)",    note:""},
  {name:"Big Sur (11)",        note:""},
  {name:"Monterey (12)",       note:""},
  {name:"Ventura (13)",        note:""},
  {name:"Sonoma (14)",         note:"⭐推荐"},
  {name:"Sequoia (15)",        note:""},
  {name:"Tahoe (26)",          note:"最新"},
];
let _macosSelected = "";

function loadMacosVers(){
  const grid = $("macos-ver-grid");
  grid.innerHTML = MACOS_VERSIONS_LOCAL.map(v=>`
    <div class="macos-card" id="mvc-${v.name.replace(/[^a-z0-9]/gi,'_')}"
         onclick="selectMacosVer('${v.name}')"
         style="padding:12px 12px;background:var(--mvc-bg);border-radius:8px;cursor:pointer;
                border:2px solid var(--mvc-border-idle);transition:border .2s,background .2s">
      <div style="font-weight:600;font-size:.88rem;color:var(--text)">${v.name}</div>
      ${v.note?`<div style="font-size:.75rem;color:var(--lb-warn);margin-top:2px">${v.note}</div>`:""}
    </div>`).join("");
}

function selectMacosVer(name){
  _macosSelected = name;
  const root = document.documentElement;
  const idleColor = getComputedStyle(root).getPropertyValue("--mvc-border-idle").trim();
  const selColor  = getComputedStyle(root).getPropertyValue("--mvc-border-sel").trim();
  document.querySelectorAll(".macos-card").forEach(el=>{
    el.style.borderColor = idleColor;
  });
  const safe = name.replace(/[^a-z0-9]/gi,"_");
  const el = $("mvc-"+safe);
  if(el) el.style.borderColor = selColor;
  $("macos-sel-name").textContent = "已选: "+name;
  $("macos-dl-btn").disabled = false;
  $("macos-prog").style.display = "none";
  $("macos-result").style.display = "none";
}

async function startMacos(){
  if(!_macosSelected){ toast("请先选择一个 macOS 版本","error"); return; }
  $("macos-dl-btn").disabled = true;
  $("macos-prog").style.display = "block";
  $("macos-result").style.display = "none";
  $("macos-bar").style.width = "0%";
  $("macos-st").textContent = "正在连接 Apple 服务器...";
  const r = await api("POST","/api/macos/download",{version:_macosSelected});
  if(!r.task_id){
    const errMsg = r.error || "启动失败";
    // 处理冷却/并发拒绝
    if(r.cooldown && r.cooldown > 0){
      $("macos-prog").style.display = "none";
      toast("下载冷却中，请稍候","warn");
      _startMacosCooldown(r.cooldown);
    } else {
      toast(errMsg,"error");
      $("macos-dl-btn").disabled = false;
      $("macos-prog").style.display = "none";
    }
    return;
  }
  toast("下载任务已启动，请等待...","info");
  const tid = r.task_id;
  const outdir = r.outdir || "";
  const handler = e=>{
    const d = JSON.parse(e.data);
    if(d.task_id !== tid) return;
    const pct = Math.max(0, d.progress);
    $("macos-bar").style.width = pct + "%";
    $("macos-st").textContent = d.detail;
    if(d.status === "done"){
      es.removeEventListener("progress", handler);
      $("macos-dl-btn").disabled = false;
      $("macos-result").style.display = "block";
      $("macos-result").innerHTML =
        `<b>下载完成</b><br>文件保存在：<code>${outdir}</code><br>` +
        `<a href="javascript:void(0)" onclick="window.open('/recovery-guide','_blank');return false" style="color:var(--ok-text);text-decoration:underline;font-size:.78rem;cursor:pointer">镜像怎么用？点这里查看使用说明</a>`;
      toast("macOS 镜像下载完成！","success");
    } else if(d.status === "error"){
      es.removeEventListener("progress", handler);
      $("macos-dl-btn").disabled = false;
      $("macos-bar").style.background = "var(--lb-err)";
      toast("下载失败："+d.detail,"error");
    }
  };
  es.addEventListener("progress", handler);
}

// ── macOS 下载冷却倒计时 ──
let _macosCooldownTimer = null;
function _startMacosCooldown(seconds){
  let remain = seconds;
  const btn = $("macos-dl-btn");
  const st  = $("macos-st");
  if(_macosCooldownTimer) clearInterval(_macosCooldownTimer);
  btn.disabled = true;
  _updateCooldownText(remain);
  st.textContent = `下载冷却中，剩余 ${remain} 秒...`;
  _macosCooldownTimer = setInterval(()=>{
    remain--;
    if(remain <= 0){
      clearInterval(_macosCooldownTimer);
      _macosCooldownTimer = null;
      btn.disabled = false;
      btn.textContent = "开始下载";
      st.textContent = "冷却结束，可以开始下载了。";
    } else {
      _updateCooldownText(remain);
      st.textContent = `下载冷却中，剩余 ${remain} 秒...`;
    }
  }, 1000);
}
function _updateCooldownText(remain){
  $("macos-dl-btn").textContent = `冷却 ${remain}s`;
}

// ── Plist 编辑器 ─────────────────────────────
async function loadPlist(){
  const p=$("pl-p").value.trim();if(!p){toast("请输入路径","warn");return;}
  const r=await api("GET",`/api/plist/read?path=${encodeURIComponent(p)}`);
  if(r.error){toast(r.error,"error");return;}
  plistPath=p;plistData=r.data;
  $("plist-tree").innerHTML=renderNode(r.data,"root");
  toast("已加载");
}
async function savePlist(){
  if(!plistPath){toast("请先加载","warn");return;}
  const r=await api("POST","/api/plist/write",{path:plistPath,data:plistData});
  toast(r.message||r.error,r.error?"error":"success");
}
function renderNode(obj,key,depth=0){
  if(typeof obj==="object"&&obj!==null&&!Array.isArray(obj)){
    if(obj.__type==="data")return`<span class="pd">&lt;data:${obj.hex}&gt;</span>`;
    if(obj.__type==="date")return`<span class="pv">${obj.value}</span>`;
    const es2=Object.entries(obj);if(!es2.length)return"{}";
    return`<details ${depth<2?"open":""}><summary style="cursor:pointer"><span class="pk">${key}</span> <span style="color:var(--text3)">(${es2.length})</span></summary>
      <div class="ps">${es2.map(([k,v])=>`<div><span class="pk">${k}:</span> ${renderNode(v,k,depth+1)}</div>`).join("")}</div></details>`;
  }if(Array.isArray(obj)){
    if(!obj.length)return"[]";
    return`<details><summary style="cursor:pointer"><span class="pk">[${key}]</span> <span style="color:var(--text3)">(${obj.length})</span></summary>
      <div class="ps">${obj.map((v,i)=>`<div>${i}: ${renderNode(v,i,depth+1)}</div>`).join("")}</div></details>`;
  }if(typeof obj==="boolean")return`<span class="${obj?"pt":"pf"}">${obj}</span>`;
  return`<span class="pv">${obj}</span>`;
}

// ── 日志 ─────────────────────────────────────
async function loadLog(){
  const d=await api("GET","/api/log");
  const box=$("log-box");box.innerHTML="";
  d.lines.forEach(line=>{
    const div=document.createElement("div");
    const lv=line.includes("[WARN]")?"W":line.includes("[ERROR]")?"E":"I";
    div.className=`l${lv}`;div.textContent=line.trim();box.appendChild(div);
  });
  box.scrollTop=box.scrollHeight;
}

// ── 设置 ─────────────────────────────────────
let _probeData=null,_probeCurrent="",_probeRunning=false,_probeAutoDone=false;

function showProxySaved(node,ok){
  const el=$("gh-proxy-saved");
  if(!el)return;
  el.style.color=ok?"var(--ok)":"var(--warn)";
  el.textContent=ok?`已保存「${node}」，重启后自动恢复`:`未生效（文件记录：${node||"无"}）`;
}

async function loadSettings(){
  const d = await api("GET","/api/settings");
  // 显示当前代理前缀
  $("gh-proxy-cur").textContent = d.gh_proxy_prefix || "（无，直连）";
  showProxySaved(d.gh_proxy_saved_node,d.gh_proxy_persistent);
  // 由后端返回的全量节点列表填充下拉，并按当前节点名精确选中
  const sel = $("gh-proxy-node");
  const nodes = d.gh_proxy_nodes || [];
  const cur = d.gh_proxy_node || "";
  if(nodes.length){
    sel.innerHTML = nodes.map(n=>`<option value="${escapeHtml(n)}">${escapeHtml(n)}</option>`).join("");
    if(cur && nodes.includes(cur))sel.value = cur;
  }
  // 显示工作目录
  const si = await api("GET","/api/system/info");
  if(si.base_dir){
    $("settings-dirs").innerHTML = [
      ["工作目录",si.base_dir],
      ["Kext 目录",si.base_dir+"/Kexts"],
      ["EFI 目录", si.base_dir+"/EFI"],
      ["macOS 目录",si.base_dir+"/macOS"],
      ["ACPI 目录", si.base_dir+"/ACPI"],
    ].map(([k,v])=>`<div><b style="color:var(--blue-hl)">${k}：</b>${v}</div>`).join("");
  }
  // 首次进入设置页自动测一遍全部节点
  if(!_probeAutoDone && !d.error){ _probeAutoDone=true; probeNodes(); }
}

async function applyGhProxy(){
  const node = $("gh-proxy-node").value;
  const r = await api("POST","/api/settings",{gh_proxy_node: node});
  if(r.ok){
    $("gh-proxy-cur").textContent = r.gh_proxy_prefix || "（无，直连）";
    $("gh-proxy-status").textContent = "" + (r.message||"已保存");
    showProxySaved(node,true);
    toast(r.message||"GitHub 加速设置已更新","success");
  } else {
    toast(r.error||"设置失败","error");
  }
  return r;
}

// ── 加速节点可用性列表 ────────────────────────
function renderProbeList(){
  const d=_probeData; if(!d)return;
  $("gh-probe-sum").textContent=`${d.available}/${d.total} 个可用 · ${d.checked_at} · 耗时 ${d.elapsed_ms} ms`;
  $("gh-probe-list").innerHTML=d.nodes.map((n,i)=>{
    const cur=n.name===_probeCurrent;
    return `<div style="display:flex;align-items:center;gap:12px;padding:8px 12px;border:1px solid var(--border);border-radius:8px;margin-bottom:8px;font-size:.8rem;flex-wrap:wrap">
      <div style="flex:1;min-width:0">
        <div style="color:var(--text)">${escapeHtml(n.name)}${cur?' <span style="color:var(--accent);font-size:.72rem">当前节点</span>':''}</div>
        <div style="font-size:.72rem;color:var(--text3);margin-top:4px"><code>${escapeHtml(n.prefix||"（直连）")}</code> · ${n.ok?`HTTP ${n.status} · ${n.latency_ms} ms`:escapeHtml(n.error||"不可用")}</div>
      </div>
      <span style="font-family:var(--mono);font-size:.75rem;color:${n.ok?"var(--ok)":"var(--text3)"}">${n.ok?"可用":"不可用"}</span>
      <button class="btn bw sm" onclick="useNodeIdx(${i})"${!n.ok?' title="检测不可用，仍可在上方节点选择中手动指定"':''}${cur||!n.ok?' disabled style="cursor:not-allowed;opacity:.5"':''}>${cur?"已选用":"选用"}</button>
    </div>`;
  }).join("");
}

async function probeNodes(){
  if(_probeRunning)return;
  _probeRunning=true;
  $("gh-probe-sum").textContent="正在检测全部节点…";
  $("gh-probe-list").innerHTML='<div style="font-size:.78rem;color:var(--text3);padding:8px 0">并发探测中，最多 8 秒…</div>';
  try{
    const d=await api("GET","/api/settings/probe-nodes?t="+Date.now());
    if(d.error){
      $("gh-probe-sum").textContent="检测失败";
      $("gh-probe-list").innerHTML=`<div style="font-size:.78rem;color:var(--warn)">${escapeHtml(d.error)}</div>`;
      return;
    }
    _probeData=d; _probeCurrent=d.current||"";
    renderProbeList();
  }catch(e){
    $("gh-probe-sum").textContent="检测失败";
  }finally{ _probeRunning=false; }
}

async function useNodeIdx(i){
  const n=_probeData&&_probeData.nodes[i]; if(!n)return;
  const sel=$("gh-proxy-node");
  sel.value=n.name; sel.dispatchEvent(new Event("change",{bubbles:true}));
  const r=await applyGhProxy();
  if(r&&r.ok){ _probeCurrent=n.name; renderProbeList(); }
}

// ── 鸣谢 ─────────────────────────────────────
async function loadCredits(){
  const data = await api("GET","/api/credits");
  const grid = $("credits-grid");
  if(!Array.isArray(data)||!data.length){
    grid.innerHTML='<p style="color:var(--text4)">暂无数据</p>';return;
  }
  grid.innerHTML = data.map(p=>`
    <div class="credit-card">
      <img class="credit-avatar" src="${p.avatar}" alt="${p.name}"
           onerror="this.src='data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%2272%22 height=%2272%22%3E%3Crect width=%2272%22 height=%2272%22 rx=%2212%22 fill=%22%231a1e28%22/%3E%3C/svg%3E'">
      <div class="credit-name">${p.name}</div>
      <div class="credit-desc">${p.desc}</div>
      ${p.bilibili?`<a class="credit-link" href="${p.bilibili}" target="_blank" rel="noopener noreferrer">Bilibili: ${p.bilibili}</a>`:""}
    </div>`).join("");
}

// ═══════════════════════════════════════════════════
//  功能 #1: 多 EFI 项目管理
// ═══════════════════════════════════════════════════
async function loadProjects(){
  const r = await api("GET","/api/efi/projects");
  const list = $("proj-list");
  if(!r.projects || r.projects.length===0){
    list.innerHTML = '<p style="color:var(--text4);font-size:.82rem">暂无项目，请在上方创建。</p>';
    return;
  }
  list.innerHTML = r.projects.map(p=>`
    <div class="card" style="padding:12px">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
        <div>
          <div style="font-weight:600;font-size:1rem">${escapeHtml(p.name)}</div>
          <div style="font-size:.75rem;color:var(--text3);margin-top:2px">${p.has_config ? "包含 config.plist" : "缺少 config.plist"}</div>
        </div>
        <div style="display:flex;gap:4px;flex-wrap:wrap">
          <button class="btn bs sm" onclick="switchProject('${escapeHtml(p.name)}')">切换</button>
          <button class="btn bs sm" onclick="cloneProject('${escapeHtml(p.name)}')">克隆</button>
          <button class="btn bs sm" onclick="renameProject('${escapeHtml(p.name)}')">重命名</button>
          <button class="btn bd sm" onclick="deleteProject('${escapeHtml(p.name)}')">删除</button>
        </div>
      </div>
    </div>`).join("");
}
async function createProject(){
  const name = $("proj-new-name").value.trim();
  if(!name){ toast("请输入项目名","error"); return; }
  const r = await api("POST","/api/efi/project/create",{name});
  if(r.error){ toast(r.error,"error"); return; }
  toast(r.message); $("proj-new-name").value="";
  loadProjects(); loadEFITree(); loadSI();
}
async function switchProject(name){
  const r = await api("POST","/api/efi/project/switch",{name});
  if(r.error){ toast(r.error,"error"); return; }
  toast(`已切换到项目: ${name}`); loadEFITree(); loadSI();
}
async function cloneProject(source){
  const newName = prompt(`克隆 "${source}" 为新项目名:`);
  if(!newName) return;
  const r = await api("POST","/api/efi/project/clone",{source, new_name:newName});
  if(r.error){ toast(r.error,"error"); return; }
  toast(r.message); loadProjects(); loadEFITree(); loadSI();
}
async function renameProject(oldName){
  const newName = prompt(`将 "${oldName}" 重命名为:`);
  if(!newName) return;
  const r = await api("POST","/api/efi/project/rename",{old:oldName, new:newName});
  if(r.error){ toast(r.error,"error"); return; }
  toast(r.message); loadProjects(); loadEFITree(); loadSI();
}
async function deleteProject(name){
  if(!confirm(`确定删除项目 "${name}"? 此操作不可恢复！`)) return;
  const r = await api("POST","/api/efi/project/delete",{name});
  if(r.error){ toast(r.error,"error"); return; }
  toast(r.message); loadProjects(); loadEFITree(); loadSI();
}

// 功能 #4: 导出/导入
async function exportProject(){
  const name = prompt("要导出哪个项目？");
  if(!name) return;
  const r = await api("POST","/api/efi/export",{project:name});
  if(r.error){ toast(r.error,"error"); return; }
  toast(`${r.message} 文件: ${r.zip}`);
  // 自动触发下载链接
  const a = document.createElement("a");
  a.href = `/api/backup/download?zip=${encodeURIComponent(r.zip)}`;
  a.download = r.zip;
  a.click();
}
function triggerImport(){
  $("import-file").click();
}
async function importProject(el){
  const file = el.files[0];
  if(!file) return;
  const project = prompt(`将 "${file.name}" 导入为项目名称:`);
  if(!project) return;
  const reader = new FileReader();
  reader.onload = async function(e){
    const arr = new Uint8Array(e.target.result);
    // 分块处理避免 spread 参数超限
    let base64 = "";
    const chunk = 32768;
    for(let i=0; i<arr.length; i+=chunk){
      base64 += btoa(String.fromCharCode.apply(null, arr.subarray(i, i+chunk)));
    }
    const uploadR = await api("POST","/api/efi/import",{zip:file.name, project:project, data:base64});
    if(uploadR.error){ toast(uploadR.error,"error"); return; }
    toast(uploadR.message); loadProjects(); loadEFITree(); loadSI();
  };
  reader.readAsArrayBuffer(file);
}

// ═══════════════════════════════════════════════════
//  功能 #2: 备份/恢复
// ═══════════════════════════════════════════════════
async function loadBackups(){
  // 先刷新项目下拉
  const projSel = $("bak-proj-sel");
  const projR = await api("GET","/api/efi/projects");
  projSel.innerHTML = '<option value="">选择项目…</option>' + (projR.projects||[]).map(p=>`<option value="${escapeHtml(p.name)}">${escapeHtml(p.name)}</option>`).join("");
  // 再加载备份列表
  const r = await api("GET","/api/backup/list");
  const list = $("bak-list");
  if(!r.backups || r.backups.length===0){
    list.innerHTML = '<p style="color:var(--text4);font-size:.82rem">暂无备份，请先创建。</p>';
    return;
  }
  list.innerHTML = r.backups.map(b=>`
    <div class="card" style="padding:12px;display:flex;justify-content:space-between;align-items:center;gap:8px">
      <div>
        <div style="font-weight:600">${escapeHtml(b.name)}</div>
        <div style="font-size:.75rem;color:var(--text3)">${b.created} · ${(b.size/1024/1024).toFixed(2)} MB</div>
      </div>
      <div style="display:flex;gap:4px">
        <button class="btn bs sm" onclick="restoreBackup('${escapeHtml(b.name)}')">恢复</button>
        <button class="btn bd sm" onclick="deleteBackup('${escapeHtml(b.name)}')">删除</button>
      </div>
    </div>`).join("");
}
async function createBackup(){
  const project = $("bak-proj-sel").value;
  if(!project){ toast("请选择项目","error"); return; }
  const r = await api("POST","/api/backup/create",{project});
  if(r.error){ toast(r.error,"error"); return; }
  toast(r.message); loadBackups();
}
async function restoreBackup(zipName){
  const project = $("bak-proj-sel").value;
  if(!project){ toast("请选择要恢复到的项目","error"); return; }
  if(!confirm(`确定将备份 "${zipName}" 恢复到 "${project}"?\n当前项目内容将被覆盖，但会先自动备份。`)) return;
  const r = await api("POST","/api/backup/restore",{zip:zipName, project});
  if(r.error){ toast(r.error,"error"); return; }
  toast(r.message); loadBackups(); loadEFITree(); loadSI();
}
async function deleteBackup(zipName){
  if(!confirm(`确定删除备份 "${zipName}"?`)) return;
  const r = await api("POST","/api/backup/delete",{zip:zipName});
  if(r.error){ toast(r.error,"error"); return; }
  toast(r.message); loadBackups();
}

// ═══════════════════════════════════════════════════
//  功能 #6: 硬件自动检测
// ═══════════════════════════════════════════════════
async function detectHardware(){
  const el = $("hw-result");
  el.innerHTML = '<p style="color:var(--text3)">正在检测硬件…</p>';
  const r = await api("GET","/api/hardware/detect");
  if(r.error){
    el.innerHTML = `<p style="color:var(--danger)">检测失败: ${escapeHtml(r.error)}</p>`;
    return;
  }
  let html = '<div style="display:grid;gap:10px">';
  // CPU
  if(r.cpu && r.cpu.name){
    html += `<div class="card"><h3>CPU</h3><div class="fr3"><div><label>型号</label><input readonly value="${escapeHtml(r.cpu.name)}"></div><div><label>厂商</label><input readonly value="${escapeHtml(r.cpu.vendor||'')}"></div><div><label>代际</label><input readonly value="${escapeHtml(r.cpu.gen||'')}"></div></div></div>`;
  }
  // GPU
  if(r.gpu && r.gpu.length){
    html += `<div class="card"><h3>显卡</h3><div class="fr3">${r.gpu.map(g=>`<div><input readonly value="${escapeHtml(g)}"></div>`).join("")}</div></div>`;
  }
  // 网卡
  if(r.network && r.network.length){
    html += `<div class="card"><h3>网卡</h3><div style="display:grid;gap:4px">${r.network.slice(0,6).map(n=>`<div style="font-size:.85rem;padding:4px 0;border-bottom:1px solid var(--border)">${escapeHtml(n)}</div>`).join("")}</div></div>`;
  }
  // 声卡
  if(r.audio && r.audio.length){
    html += `<div class="card"><h3>声卡</h3><div style="display:grid;gap:4px">${r.audio.slice(0,6).map(a=>`<div style="font-size:.85rem;padding:4px 0;border-bottom:1px solid var(--border)">${escapeHtml(a)}</div>`).join("")}</div></div>`;
  }
  // 推荐
  if(r.recommendations && r.recommendations.length){
    html += `<div class="card"><h3>推荐配置</h3><div style="display:grid;gap:6px">${r.recommendations.map(rec=>`<div style="font-size:.85rem;padding:6px 8px;background:var(--bg2);border-radius:6px"><span style="color:var(--accent);font-weight:600">[${rec.type}]</span> ${rec.desc}</div>`).join("")}</div></div>`;
  }
  html += '</div>';
  el.innerHTML = html;
}

// ═══════════════════════════════════════════════════
//  Kext 更新检查
// ═══════════════════════════════════════════════════
async function checkKextUpdates(){
  const el=$("kext-update-result");
  el.style.display="block";
  el.innerHTML='<p style="color:var(--text3);font-size:.82rem">正在检查更新…</p>';
  const r=await api("GET","/api/kext/check-updates");
  if(r.error){el.innerHTML=`<p style="color:var(--danger)">${r.error}</p>`;return;}
  if(!r.updates||!r.updates.length){
    el.innerHTML=`<p style="color:var(--ok-text)">${r.message||"所有 Kext 均为最新版本"}（已检查 ${r.checked} 个）</p>`;
    return;
  }
  el.innerHTML=`<div style="padding:12px;background:var(--bg3);border-radius:8px">
    <div style="font-size:.84rem;font-weight:600;margin-bottom:8px">发现 ${r.updates.length} 个可更新的 Kext</div>
    <div style="display:grid;gap:6px">${r.updates.map(u=>`
      <div style="display:flex;align-items:center;gap:8px;padding:6px 10px;background:var(--bg2);border-radius:6px">
        <span style="flex:1;font-size:.8rem"><b>${escapeHtml(u.name)}</b> &nbsp; <span style="color:var(--text4)">${escapeHtml(u.installed)}</span> → <span style="color:var(--ok-text)">${escapeHtml(u.latest)}</span></span>
        <button class="btn bp sm" onclick="dlKext('${escapeHtml(u.name).replace(/'/g,"\\'")}')">更新</button>
      </div>`).join("")}</div>
    <button class="btn bp sm" style="margin-top:8px" onclick="updateAllKexts()">一键更新全部</button>
  </div>`;
}
async function updateAllKexts(){
  const el=$("kext-update-result");
  const r=await api("GET","/api/kext/check-updates");
  if(!r.updates||!r.updates.length)return;
  for(const u of r.updates){
    await api("POST","/api/kext/download",{name:u.name}).catch(()=>{});
  }
  nav("dashboard",q("[data-tab=dashboard]"));
  toast(`已启动 ${r.updates.length} 个 Kext 更新任务`,"success");
  el.style.display="none";
}

// ═══════════════════════════════════════════════════
//  Drivers 拖拽排序
// ═══════════════════════════════════════════════════
let _drvOrder=[]; // 已选 drivers 的有序列表
let _draggedDrvIdx=null;
function renderDrvSortable(){
  const c=$("drv-sortable");
  c.innerHTML=_drvOrder.map((f,i)=>`
    <div class="drv-item" draggable="true" data-idx="${i}"
         ondragstart="_draggedDrvIdx=${i}"
         ondragover="event.preventDefault();this.style.borderTop='2px solid var(--blue-hl)'"
         ondragleave="this.style.borderTop=''"
         ondrop="_drvReorder(${i});return false"
         style="display:flex;align-items:center;gap:8px;padding:8px 12px;background:var(--bg2);border-radius:6px;cursor:move;user-select:none;border-top:2px solid transparent">
      <span style="color:var(--text4);font-size:.9rem">⠿</span>
      <span style="flex:1;font-size:.82rem">${escapeHtml(f)}</span>
      <button class="btn bd sm" onclick="_drvRemove(${i})" style="padding:1px 6px;font-size:.7rem">×</button>
    </div>`).join("");
}
function _drvReorder(toIdx){
  if(_draggedDrvIdx===null||_draggedDrvIdx===toIdx)return;
  const item=_drvOrder.splice(_draggedDrvIdx,1)[0];
  _drvOrder.splice(toIdx,0,item);
  _draggedDrvIdx=null;
  renderDrvSortable();
}
function _drvRemove(idx){
  const fname=_drvOrder[idx];
  _drvOrder.splice(idx,1);
  renderDrvSortable();
  // 取消对应的 checkbox
  if(fname){
    const cb=[...$("drv-chk").querySelectorAll("input")].find(e=>e.value===fname);
    if(cb)cb.checked=false;
  }
}
function _syncDrvCheckboxes(){
  // 从 checkbox 列表同步到 _drvOrder
  const checked=[...$("drv-chk").querySelectorAll("input:checked")].map(e=>e.value);
  const unchecked=[...$("drv-chk").querySelectorAll("input:not(:checked)")].map(e=>e.value);
  // 保留已有顺序，追加新增的
  _drvOrder=_drvOrder.filter(f=>checked.includes(f));
  for(const f of checked){
    if(!_drvOrder.includes(f))_drvOrder.push(f);
  }
  renderDrvSortable();
}

// ═══════════════════════════════════════════════════
//  config.plist 脱敏
// ═══════════════════════════════════════════════════
async function sanitizeCfg(){
  const path=cfgPath||$("cfg-p").value;
  if(!path){toast("请先加载 config.plist","warn");return;}
  const r=await api("POST","/api/config/sanitize",{path});
  if(r.error){toast(r.error,"error");return;}
  // 生成下载
  const blob=new Blob([JSON.stringify(r.data,null,2)],{type:"application/json"});
  const a=document.createElement("a");
  a.href=URL.createObjectURL(blob);
  a.download="config_sanitized.plist.json";
  a.click();
  toast("脱敏副本已下载（序列号/MLB/UUID/ROM 已替换）","success");
}

// ═══════════════════════════════════════════════════
//  配置 Diff 对比
// ═══════════════════════════════════════════════════
let _diffBackups=[];
async function showDiffDialog(){
  const r=await api("GET","/api/backup/list");
  if(!r.backups||r.backups.length<2){
    toast("至少需要 2 个备份才能对比","warn");return;
  }
  _diffBackups=r.backups;
  const dlg=$("diff-dialog");
  dlg.style.display="block";
  dlg.innerHTML=`<div class="card" style="border:1px solid var(--border)">
    <h3 style="margin:0 0 10px">选择两个备份进行对比</h3>
    <div class="fr">
      <div><label>备份 A</label>
        <select id="diff-a">${r.backups.map(b=>`<option value="${escapeHtml(b.name)}">${escapeHtml(b.name)} (${b.created})</option>`).join("")}</select></div>
      <div><label>备份 B</label>
        <select id="diff-b">${r.backups.map(b=>`<option value="${escapeHtml(b.name)}">${escapeHtml(b.name)} (${b.created})</option>`).join("")}</select></div>
    </div>
    <button class="btn bp sm" onclick="runDiff()">开始对比</button>
    <button class="btn bs sm" onclick="$('diff-dialog').style.display='none'" style="margin-left:6px">取消</button>
  </div>`;
}
async function runDiff(){
  const a=$("diff-a").value,b=$("diff-b").value;
  if(a===b){toast("请选择不同的备份","warn");return;}
  const res=$("diff-result");
  res.style.display="block";
  res.innerHTML='<p style="color:var(--text3)">正在对比…</p>';
  const r=await api("GET",`/api/config/diff?backup1=${encodeURIComponent(a)}&backup2=${encodeURIComponent(b)}`);
  if(r.error){res.innerHTML=`<p style="color:var(--danger)">${r.error}</p>`;return;}
  const s=r.summary||{added:0,removed:0,changed:0};
  if(!r.diffs||!r.diffs.length){
    res.innerHTML='<p style="color:var(--ok-text)">两个备份完全一致，无差异</p>';return;
  }
  let html=`<div class="card" style="border:1px solid var(--border)">
    <h3 style="margin:0 0 8px">对比结果</h3>
    <div style="font-size:.78rem;color:var(--text3);margin-bottom:12px">
      <span style="color:var(--ok-text)">新增 ${s.added}</span> ·
      <span style="color:var(--danger)">删除 ${s.removed}</span> ·
      <span style="color:var(--lb-warn)">修改 ${s.changed}</span>
    </div>
    <div style="max-height:400px;overflow:auto;display:grid;gap:4px">`;
  for(const d of r.diffs){
    const icon=d.action==="added"?"":d.action==="removed"?"":"";
    const oldVal=d.old!==null?(typeof d.old==="object"?JSON.stringify(d.old):String(d.old)):"（无）";
    const newVal=d.new!==null?(typeof d.new==="object"?JSON.stringify(d.new):String(d.new)):"（无）";
    html+=`<div style="display:flex;gap:8px;padding:4px 8px;background:var(--bg2);border-radius:4px;font-size:.76rem;font-family:monospace">
      <span>${icon}</span>
      <span style="flex:1;color:var(--blue-hl)">${escapeHtml(d.path)}</span>
      ${d.action!=="added"?`<span style="color:var(--danger);text-decoration:line-through;max-width:200px;overflow:hidden;text-overflow:ellipsis">${escapeHtml(oldVal)}</span>`:""}
      ${d.action==="changed"?'<span style="color:var(--text4)">→</span>':""}
      ${d.action!=="removed"?`<span style="color:var(--ok-text);max-width:200px;overflow:hidden;text-overflow:ellipsis">${escapeHtml(newVal)}</span>`:""}
    </div>`;
  }
  html+="</div></div>";
  res.innerHTML=html;
}

// ═══════════════════════════════════════════════════
//  GPU DeviceProperties 生成器
// ═══════════════════════════════════════════════════
let _gpuCatalog={};
async function loadGpuCatalog(){
  _gpuCatalog=await api("GET","/api/gpu/catalog");
  gpuTypeChange();
  if(cfgPath)$("gpu-cfg-path").value=cfgPath;
}
function gpuTypeChange(){
  const type=$("gpu-type").value;
  const sel=$("gpu-model");
  const data=type==="intel_igpu"?_gpuCatalog.intel_igpu:_gpuCatalog.discrete;
  if(!data)return;
  sel.innerHTML=Object.entries(data).map(([k,v])=>`<option value="${k}">${escapeHtml(v.label)}</option>`).join("");
  // headless checkbox 只对 Intel 核显有意义
  $("gpu-headless-wrap").style.display=type==="intel_igpu"?"":"none";
}
async function gpuGenerate(writeToConfig){
  const type=$("gpu-type").value;
  const key=$("gpu-model").value;
  const headless=$("gpu-headless").checked;
  const body={gpu_key:key,gpu_type:type,headless};
  if(writeToConfig){
    const path=$("gpu-cfg-path").value||cfgPath;
    if(!path){toast("请填写 config.plist 路径","warn");return;}
    body.config_path=path;
  }
  const r=await api("POST","/api/gpu/properties",body);
  if(r.error){toast(r.error,"error");return;}
  const el=$("gpu-preview");
  el.style.display="block";
  let html=`<div style="padding:12px;background:var(--bg3);border-radius:8px">
    <div style="font-size:.84rem;font-weight:600;margin-bottom:8px">${writeToConfig?""+r.message:"预览（未写入）"}</div>`;
  if(r.device_path){
    html+=`<div style="font-size:.76rem;color:var(--text4);margin-bottom:8px">DevicePath: <code>${escapeHtml(r.device_path)}</code></div>`;
  }
  if(r.boot_args){
    html+=`<div style="font-size:.78rem;color:var(--lb-warn);margin-bottom:8px">请在 boot-args 中添加: <code>${escapeHtml(r.boot_args)}</code></div>`;
  }
  if(r.properties&&Object.keys(r.properties).length){
    html+=`<pre style="background:var(--bg2);padding:12px;border-radius:6px;font-size:.74rem;color:var(--text3);overflow-x:auto">${escapeHtml(JSON.stringify(r.properties,null,2))}</pre>`;
  }
  html+="</div>";
  el.innerHTML=html;
  if(writeToConfig)toast(r.message,"success");
}

// ═══════════════════════════════════════════════════
//  快速启动向导
// ═══════════════════════════════════════════════════
let _qsPlatformGuide={};
let _qsDetectedPlatform="";
let _qsSelectedPlatform="";
let _qsEfiPath="";
let _qsConfigPath="";
async function qsInit(){
  if(!Object.keys(_qsPlatformGuide).length){
    _qsPlatformGuide=await api("GET","/api/platform/guide");
  }
  const sel=$("qs-platform");
  sel.innerHTML='<option value="">— 选择平台 —</option>'
    +'<optgroup label="台式机">'
    +Object.entries(_qsPlatformGuide).filter(([k])=>k.startsWith("desktop")).map(([k,v])=>`<option value="${k}">${escapeHtml(v.label||k)}</option>`).join("")
    +'</optgroup><optgroup label="笔记本">'
    +Object.entries(_qsPlatformGuide).filter(([k])=>k.startsWith("laptop")).map(([k,v])=>`<option value="${k}">${escapeHtml(v.label||k)}</option>`).join("")
    +'</optgroup>';
}
function _qsSetStepStatus(step,status,color){
  const el=$("qs-"+step+"-status");
  if(el){el.textContent=status;el.style.color=color||"var(--text4)";}
  const card=$("qs-step-"+step);
  if(card){card.style.borderLeftColor=color||"var(--border)";}
}
async function qsDetectHardware(){
  _qsSetStepStatus("hw","正在检测…","var(--blue-hl)");
  const el=$("qs-hw-result");
  el.innerHTML='<p style="color:var(--text3);font-size:.8rem">检测中…</p>';
  const r=await api("GET","/api/hardware/detect");
  if(r.error){_qsSetStepStatus("hw","检测失败","var(--danger)");el.innerHTML=`<p style="color:var(--danger)">${escapeHtml(r.error)}</p>`;return;}
  let html='<div style="font-size:.8rem;display:grid;gap:4px">';
  if(r.cpu&&r.cpu.name)html+=`<div><b>CPU:</b> ${escapeHtml(r.cpu.name)} (${escapeHtml(r.cpu.gen||"")})</div>`;
  if(r.gpu&&r.gpu.length)html+=`<div><b>GPU:</b> ${r.gpu.map(escapeHtml).join(", ")}</div>`;
  if(r.network&&r.network.length)html+=`<div><b>网卡:</b> ${r.network.slice(0,2).map(escapeHtml).join(", ")}</div>`;
  if(r.audio&&r.audio.length)html+=`<div><b>声卡:</b> ${r.audio.slice(0,2).map(escapeHtml).join(", ")}</div>`;
  // 自动推荐平台
  if(r.recommendations){
    for(const rec of r.recommendations){
      if(rec.type==="platform"&&rec.platform_key){
        _qsDetectedPlatform=rec.platform_key;
        html+=`<div style="color:var(--ok-text);margin-top:4px">推荐平台: ${escapeHtml(rec.desc)}</div>`;
      }
    }
  }
  html+="</div>";
  el.innerHTML=html;
  _qsSetStepStatus("hw","已完成","var(--ok-text)");
  // 自动选择推荐平台
  if(_qsDetectedPlatform){
    $("qs-platform").value=_qsDetectedPlatform;
    qsPlatformSelected();
  }
}
function qsPlatformSelected(){
  const key=$("qs-platform").value;
  if(!key){_qsSetStepStatus("plat","待执行","var(--border)");$("qs-plat-preview").innerHTML="";return;}
  _qsSelectedPlatform=key;
  const g=_qsPlatformGuide[key];
  if(!g)return;
  $("qs-plat-preview").innerHTML=`<div style="font-size:.78rem;display:grid;gap:4px">
    <div>SMBIOS: <code>${escapeHtml(g.smbios)}</code></div>
    <div>Kext: ${(g.kexts||[]).map(k=>`<span class="tag" style="font-size:.75rem">${escapeHtml(k)}</span>`).join(" ")}</div>
    <div>SSDT: ${(g.ssdts||[]).map(s=>`<span class="tag" style="font-size:.75rem">${escapeHtml(s)}</span>`).join(" ")}</div>
    <div>Drivers: ${(g.drivers||[]).map(d=>`<span class="tag" style="font-size:.75rem">${escapeHtml(d)}</span>`).join(" ")}</div>
  </div>`;
  _qsSetStepStatus("plat","已选择","var(--ok-text)");
}
async function qsCreateAndDownloadOC(){
  const name=$("qs-efi-name").value.trim()||"MyHackintosh";
  _qsSetStepStatus("oc","正在创建…","var(--blue-hl)");
  const el=$("qs-oc-result");
  el.innerHTML='<p style="font-size:.8rem;color:var(--text3)">创建 EFI 结构…</p>';
  // 创建 EFI
  const r1=await api("POST","/api/efi/create",{name});
  if(r1.error){_qsSetStepStatus("oc","创建失败","var(--danger)");el.innerHTML=`<p style="color:var(--danger)">${r1.error}</p>`;return;}
  _qsEfiPath=r1.path;_qsConfigPath=r1.config_plist;
  cfgPath=r1.config_plist;
  el.innerHTML='<p style="font-size:.8rem;color:var(--text3)">EFI 已创建，开始下载 OpenCore…</p>';
  // 下载 OC
  const r2=await api("POST","/api/oc/download",{arch:"X64"});
  if(r2.task_id){
    el.innerHTML+='<p style="font-size:.8rem;color:var(--ok-text)">OC 下载任务已启动，请到概览页查看进度</p>';
  }
  _qsSetStepStatus("oc","已创建 + 下载中","var(--ok-text)");
  el.innerHTML+=`<div style="font-size:.76rem;color:var(--text4);margin-top:4px">EFI 路径: ${escapeHtml(_qsEfiPath)}</div>`;
}
async function qsDownloadAll(){
  if(!_qsSelectedPlatform){toast("请先选择平台","warn");return;}
  _qsSetStepStatus("dl","正在下载…","var(--blue-hl)");
  const g=_qsPlatformGuide[_qsSelectedPlatform];
  const el=$("qs-dl-result");
  el.innerHTML='<p style="font-size:.8rem;color:var(--text3)">启动下载任务…</p>';
  let kCount=0,sCount=0;
  for(const n of(g.kexts||[])){await api("POST","/api/kext/download",{name:n}).catch(()=>{});kCount++;}
  for(const n of(g.ssdts||[])){await api("POST","/api/acpi/download",{name:n}).catch(()=>{});sCount++;}
  el.innerHTML=`<p style="font-size:.8rem;color:var(--ok-text)">已启动 ${kCount} 个 Kext + ${sCount} 个 SSDT 下载任务</p>
    <p style="font-size:.76rem;color:var(--text4)">请到概览页查看下载进度</p>`;
  _qsSetStepStatus("dl","下载任务已启动","var(--ok-text)");
}
async function qsApplyConfig(){
  if(!_qsSelectedPlatform){toast("请先选择平台","warn");return;}
  if(!_qsConfigPath){toast("请先创建 EFI","warn");return;}
  _qsSetStepStatus("apply","正在应用…","var(--blue-hl)");
  const el=$("qs-apply-result");
  el.innerHTML='<p style="font-size:.8rem;color:var(--text3)">应用 Quirks + SMBIOS + Boot Args…</p>';
  const r=await api("POST","/api/platform/apply",{platform:_qsSelectedPlatform,config_path:_qsConfigPath});
  if(r.error){_qsSetStepStatus("apply","应用失败","var(--danger)");el.innerHTML=`<p style="color:var(--danger)">${r.error}</p>`;return;}
  el.innerHTML=`<p style="font-size:.8rem;color:var(--ok-text)">${r.message}</p>`;
  // 安装默认 OC drivers
  try{
    const inst=await api("POST","/api/oc/install",{efi_target:_qsEfiPath,arch:"X64",drivers:["OpenRuntime.efi","OpenHfsPlus.efi","ResetNvramEntry.efi"],tools:["OpenShell.efi"],resources:true});
    if(!inst.error)el.innerHTML+='<p style="font-size:.78rem;color:var(--ok-text)">OC .efi + Drivers + Tools 已安装</p>';
  }catch(e){}
  _qsSetStepStatus("apply","配置已完成","var(--ok-text)");
  el.innerHTML+=`<div style="margin-top:8px;padding:12px;background:var(--ok-bg);border-radius:8px">
    <div style="font-size:.88rem;font-weight:600;color:var(--ok-text)">EFI 配置基本完成</div>
    <div style="font-size:.78rem;color:var(--text3);margin-top:4px">下一步：下载 macOS 镜像，写入 U 盘启动安装</div>
    <button class="btn bp sm" style="margin-top:8px" onclick="nav('macos',q('[data-tab=macos]'))">去下载 macOS</button>
    <button class="btn bs sm" style="margin-left:4px" onclick="openEditor()">用编辑器微调 config.plist</button>
  </div>`;
}

// ── EFI 分区挂载助手 ───────────────────────────
async function loadEfiDisks(){
  const el=$("efi-disks-result");
  // 注意:Windows 上 PowerShell 首次扫描需 5-15 秒
  const isWin=navigator.platform.toLowerCase().includes('win');
  const waitingHint=isWin?'正在扫描磁盘…<br><span style="font-size:.7rem;color:var(--text3)">首次扫描可能需要 5-15 秒（PowerShell 冷启动）</span>':'正在扫描磁盘…';
  el.innerHTML=`<p style="font-size:.82rem;color:var(--text3)">${waitingHint}</p>`;
  try{
    const r=await api("GET","/api/efi/disks");
    if(r.error){
      const tip=r.tip?`<br><span style="font-size:.74rem">${escapeHtml(r.tip)}</span>`:'';
      el.innerHTML=`<div style="color:var(--danger);font-size:.85rem">${escapeHtml(r.error)}${tip}</div>`;
      return;
    }
    if(!r.disks||r.disks.length===0){
      const tip=r.tip?`<br><span style="font-size:.74rem">${escapeHtml(r.tip)}</span>`:'';
      el.innerHTML=`<div style="color:var(--warn-text);font-size:.85rem">${escapeHtml(r.error||'未检测到磁盘')}${tip}</div>`;
      return;
    }
  _renderEfiDisks(el,r);
  }catch(e){
    el.innerHTML=`<div style="color:var(--danger);font-size:.85rem">请求失败: ${escapeHtml(String(e))}</div>`;
  }
}
function _renderEfiDisks(el,r){
  const plat=r.platform||'';
  let h=`<p style="font-size:.78rem;color:var(--text3);margin-bottom:8px">平台: ${escapeHtml(plat)} | 检测到 ${r.disks.length} 个磁盘</p>`;
  for(const disk of r.disks){
    h+=`<div style="border:1px solid var(--border);border-radius:8px;padding:12px;margin-bottom:12px">`;
    h+=`<div style="font-weight:600;font-size:.85rem;margin-bottom:8px">${escapeHtml(disk.name||'Disk')} ${disk.size?'('+escapeHtml(disk.size)+')':''} <span style="font-size:.75rem;color:var(--text3)">${escapeHtml(disk.device||'')}</span></div>`;
    if(disk.partitions&&disk.partitions.length>0){
      h+='<table style="width:100%;font-size:.78rem;border-collapse:collapse">';
      h+='<tr style="color:var(--text3);border-bottom:1px solid var(--border)"><td style="padding:4px 8px">#</td><td>名称</td><td>类型</td><td>大小</td><td>设备</td><td>操作</td></tr>';
      for(const p of disk.partitions){
        const efiStyle=p.is_efi?'style="background:var(--ok-bg)"':'';
        const efiIcon=p.is_efi?'EFI':'';
        h+=`<tr ${efiStyle}>`;
        h+=`<td style="padding:4px 8px">${escapeHtml(p.index||'')}</td>`;
        h+=`<td>${escapeHtml(p.name||'')} ${efiIcon}</td>`;
        h+=`<td>${escapeHtml(p.type||'')}</td>`;
        h+=`<td>${escapeHtml(p.size||'')}</td>`;
        h+=`<td style="font-size:.75rem">${escapeHtml(p.device||'')}</td>`;
        if(p.is_efi){
          const mp=p.mountpoint||p.drive_letter||'';
          if(mp){
            h+=`<td><span style="font-size:.75rem;color:var(--ok-text)">已挂载: ${escapeHtml(mp)}</span> <button class="btn sm" style="padding:2px 8px;font-size:.7rem" onclick="unmountEfi('${escapeHtml(mp)}')">卸载</button></td>`;
          }else{
            // Windows 下使用 diskpart 精确选择 disk/partition 分配盘符
            h+=`<td><button class="btn bs sm" style="padding:2px 8px;font-size:.7rem" onclick="mountEfi('${escapeHtml(p.device)}')">挂载</button></td>`;
          }
        }else{
          h+='<td style="color:var(--text3)">—</td>';
        }
        h+='</tr>';
      }
      h+='</table>';
    }else{
      h+='<p style="font-size:.76rem;color:var(--text3)">无分区信息</p>';
    }
    h+='</div>';
  }
  // 平台提示
  if(plat==='win32'){
    h+=`<div style="margin-top:8px;padding:12px;background:var(--warn-bg);border-radius:8px;font-size:.76rem;color:var(--warn-text)">
      Windows 提示：EFI 分区默认不分配盘符。挂载后通过 takeown + icacls 取得当前用户访问权限，之后即可在资源管理器中打开。
    </div>`;
  }else if(plat==='darwin'){
    h+=`<div style="margin-top:8px;padding:12px;background:var(--info-bg);border-radius:8px;font-size:.76rem;color:var(--info-text)">
      macOS 提示：挂载后 EFI 分区将出现在 /Volumes/EFI。可用 <code>open /Volumes/EFI</code> 在 Finder 中打开。
    </div>`;
  }else if(plat&&plat.startsWith('linux')){
    h+=`<div style="margin-top:8px;padding:12px;background:var(--info-bg);border-radius:8px;font-size:.76rem;color:var(--info-text)">
      Linux 提示：需要 sudo 权限。挂载点默认为 /mnt/efi。
    </div>`;
  }
  el.innerHTML=h;
}

async function mountEfi(device){
  $("efi-mount-status").innerHTML=`<p style="font-size:.82rem;color:var(--text3)">正在挂载 ${escapeHtml(device)}…</p>`;
  const body={device};
  // 检测平台 (与扫描保持一致用 navigator.platform)
  const np=(navigator.platform||'').toLowerCase();
  if(np.startsWith('linux')){body.mount_point='/mnt/efi';}
  const r=await api("POST","/api/efi/mount",body);
  if(r.error){$("efi-mount-status").innerHTML=`<p style="color:var(--danger)">${r.error}</p>`;return;}
  $("efi-mount-status").innerHTML=`<p style="color:var(--ok-text)">${r.message}</p>`;
  // 挂载成功后打开文件浏览器
  efiFsReset();
  $("efi-fs-card").style.display="block";
  await efiFsLoad("/");
  // 重新扫描
  setTimeout(()=>loadEfiDisks(),1000);
}

async function unmountEfi(mountPoint){
  $("efi-mount-status").innerHTML=`<p style="font-size:.82rem;color:var(--text3)">正在卸载 ${escapeHtml(mountPoint)}…</p>`;
  const r=await api("POST","/api/efi/unmount",{mount_point:mountPoint});
  if(r.error){$("efi-mount-status").innerHTML=`<p style="color:var(--danger)">${r.error}</p>`;return;}
  $("efi-mount-status").innerHTML=`<p style="color:var(--ok-text)">${r.message}</p>`;
  // 卸载后隐藏文件浏览器
  $("efi-fs-card").style.display="none";
  $("efi-fs-list").innerHTML="";
  $("efi-fs-crumb").textContent="";
  // 重新扫描
  setTimeout(()=>loadEfiDisks(),1000);
}

// ── EFI 文件浏览器 ───────────────────────────
let efiFsPath="/";
let efiFsEditPath="";
const EFI_TEXT_EXT=new Set(["plist","txt","md","json","xml","html","css","js","sh","bat","cmd","conf","ini","cfg","log","aml","dsl","efi","lua","lst","template"]);

function efiFsReset(){
  efiFsPath="/";
  efiFsEditPath="";
  $("efi-fs-editor").style.display="none";
  $("efi-fs-status").innerHTML="";
}

function efiFsJoin(dir,name){
  const d=dir.endsWith("/")?dir.slice(0,-1):dir;
  return (d===""||d==="/")?("/"+name):(d+"/"+name);
}
function efiFsParent(path){
  const parts=path.split("/").filter(Boolean);
  parts.pop();
  return "/"+parts.join("/");
}
function efiFsBase(path){
  const parts=path.split("/").filter(Boolean);
  return parts.pop()||"/";
}

async function efiFsLoad(path){
  efiFsPath=path||"/";
  const listEl=$("efi-fs-list");
  listEl.innerHTML=`<p style="font-size:.8rem;color:var(--text3)">加载目录…</p>`;
  const r=await api("GET","/api/efi/ls?path="+encodeURIComponent(efiFsPath));
  if(r.error||r.mounted===false){
    listEl.innerHTML=`<p style="font-size:.8rem;color:var(--danger)">${escapeHtml(r.error||"未挂载")}</p>`;
    return;
  }
  // 面包屑
  const parts=efiFsPath.split("/").filter(Boolean);
  let crumb=`<span class="crumb" style="cursor:pointer;color:var(--acc)" onclick="efiFsLoad('/')">根目录</span>`;
  let acc="";
  parts.forEach((p,i)=>{
    acc=efiFsJoin(acc,p);
    crumb+=` <span style="color:var(--text3)">/</span> <span class="crumb" style="cursor:pointer;color:var(--acc)" onclick="efiFsLoad('${escapeHtml(acc)}')">${escapeHtml(p)}</span>`;
  });
  $("efi-fs-crumb").innerHTML=crumb;
  // 文件列表
  if(!r.entries||!r.entries.length){
    listEl.innerHTML=`<p style="font-size:.8rem;color:var(--text3)">（空目录）</p>`;
    return;
  }
  let h=`<table class="tbl" style="width:100%"><thead><tr><th>名称</th><th style="width:90px">大小</th><th style="width:200px">操作</th></tr></thead><tbody>`;
  r.entries.forEach(ent=>{
    const icon=ent.is_dir?"":"";
    const nm=escapeHtml(ent.name);
    const full=efiFsJoin(efiFsPath,ent.name);
    const fq=escapeHtml(full);
    let size=ent.is_dir?"—":efiFsFmt(ent.size);
    let ops="";
    if(ent.is_dir){
      ops=`<button class="btn sm" style="padding:2px 8px;font-size:.7rem" onclick="efiFsLoad('${fq}')">打开</button>`;
    }else{
      ops+=`<button class="btn sm" style="padding:2px 8px;font-size:.7rem" onclick="efiFsDownload('${fq}')">下载</button> `;
      ops+=`<button class="btn sm" style="padding:2px 8px;font-size:.7rem" onclick="efiFsEdit('${fq}')">编辑</button> `;
    }
    ops+=`<button class="btn sm" style="padding:2px 8px;font-size:.7rem" onclick="efiFsRename('${fq}')">重命名</button> `;
    ops+=`<button class="btn sm" style="padding:2px 8px;font-size:.7rem;color:var(--danger)" onclick="efiFsDelete('${fq}')">删除</button>`;
    h+=`<tr><td><span style="cursor:pointer" onclick="ent.is_dir?efiFsLoad('${fq}'):efiFsEdit('${fq}')">${icon} ${nm}</span></td><td style="font-size:.75rem;color:var(--text3)">${size}</td><td>${ops}</td></tr>`;
  });
  h+='</tbody></table>';
  listEl.innerHTML=h;
}

function efiFsFmt(n){
  if(n>=1024*1024*1024)return (n/1024/1024/1024).toFixed(1)+" GB";
  if(n>=1024*1024)return (n/1024/1024).toFixed(1)+" MB";
  if(n>=1024)return (n/1024).toFixed(1)+" KB";
  return n+" B";
}

async function efiFsRefresh(){await efiFsLoad(efiFsPath);}
async function efiFsUp(){await efiFsLoad(efiFsParent(efiFsPath));}

async function efiFsDownload(path){
  const r=await api("POST","/api/efi/download",{path});
  if(r.error){$("efi-fs-status").innerHTML=`<p style="color:var(--danger)">${escapeHtml(r.error)}</p>`;return;}
  const bytes=Uint8Array.from(atob(r.data),c=>c.charCodeAt(0));
  const blob=new Blob([bytes]);
  const a=document.createElement("a");
  a.href=URL.createObjectURL(blob);
  a.download=r.name||"download";
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),2000);
  $("efi-fs-status").innerHTML=`<p style="color:var(--ok-text)">已开始下载 ${escapeHtml(r.name)}</p>`;
}

async function efiFsEdit(path){
  const r=await api("POST","/api/efi/read",{path});
  if(r.error){$("efi-fs-status").innerHTML=`<p style="color:var(--danger)">${escapeHtml(r.error)}</p>`;return;}
  if(r.encoding==="binary"){
    $("efi-fs-status").innerHTML=`<p style="color:var(--warn-text)">二进制文件，不支持在线编辑，请下载后用本地工具修改。</p>`;
    return;
  }
  efiFsEditPath=path;
  $("efi-fs-editor-title").textContent="编辑: "+efiFsBase(path);
  $("efi-fs-editor-text").value=r.text||"";
  $("efi-fs-editor").style.display="block";
  $("efi-fs-status").innerHTML="";
}

async function efiFsSave(){
  if(!efiFsEditPath)return;
  const content=$("efi-fs-editor-text").value;
  const r=await api("POST","/api/efi/write",{path:efiFsEditPath,content});
  if(r.error){$("efi-fs-status").innerHTML=`<p style="color:var(--danger)">${escapeHtml(r.error)}</p>`;return;}
  $("efi-fs-status").innerHTML=`<p style="color:var(--ok-text)">${escapeHtml(r.message)}</p>`;
  $("efi-fs-editor").style.display="none";
  efiFsEditPath="";
  await efiFsRefresh();
}

function efiFsCancel(){
  $("efi-fs-editor").style.display="none";
  efiFsEditPath="";
  $("efi-fs-status").innerHTML="";
}

async function efiFsDelete(path){
  if(!confirm(`确认删除 ${efiFsBase(path)} ?`))return;
  const r=await api("POST","/api/efi/delete",{path});
  if(r.error){$("efi-fs-status").innerHTML=`<p style="color:var(--danger)">${escapeHtml(r.error)}</p>`;return;}
  $("efi-fs-status").innerHTML=`<p style="color:var(--ok-text)">${escapeHtml(r.message)}</p>`;
  await efiFsRefresh();
}

async function efiFsRename(path){
  const old=efiFsBase(path);
  const nn=prompt(`重命名 ${old} 为:`,old);
  if(!nn||nn===old)return;
  const r=await api("POST","/api/efi/rename",{path,new_name:nn});
  if(r.error){$("efi-fs-status").innerHTML=`<p style="color:var(--danger)">${escapeHtml(r.error)}</p>`;return;}
  $("efi-fs-status").innerHTML=`<p style="color:var(--ok-text)">${escapeHtml(r.message)}</p>`;
  await efiFsRefresh();
}

async function efiFsMkdir(){
  const nn=prompt("新文件夹名称:","NewFolder");
  if(!nn)return;
  const r=await api("POST","/api/efi/mkdir",{dir:efiFsPath,name:nn});
  if(r.error){$("efi-fs-status").innerHTML=`<p style="color:var(--danger)">${escapeHtml(r.error)}</p>`;return;}
  $("efi-fs-status").innerHTML=`<p style="color:var(--ok-text)">${escapeHtml(r.message)}</p>`;
  await efiFsRefresh();
}

// 拖拽上传
function efiFsDropHint(el,ev){
  // 仅在悬停且未拖拽时提示
}
function efiFsDrop(ev){
  ev.preventDefault();
  ev.currentTarget.style.background="";
  const files=ev.dataTransfer.files;
  if(!files||!files.length){efiFsPick();return;}
  efiFsUploadFiles(files);
}
function efiFsPick(){
  $("efi-fs-file").click();
}
$("efi-fs-file")&&($("efi-fs-file").addEventListener("change",e=>{
  if(e.target.files&&e.target.files.length)efiFsUploadFiles(e.target.files);
  e.target.value="";
}));
async function efiFsUploadFiles(files){
  $("efi-fs-status").innerHTML=`<p style="font-size:.8rem;color:var(--text3)">正在上传 ${files.length} 个文件…</p>`;
  let ok=0,fail=0,last="";
  for(const f of files){
    const buf=await f.arrayBuffer();
    const bytes=new Uint8Array(buf);
    let bin="";
    // 分批构建 base64 避免栈溢出
    const CHUNK=0x8000;
    for(let i=0;i<bytes.length;i+=CHUNK){
      bin+=String.fromCharCode.apply(null,bytes.subarray(i,i+CHUNK));
    }
    const b64=btoa(bin);
    const r=await api("POST","/api/efi/upload",{dir:efiFsPath,name:f.name,data:b64});
    if(r.error){fail++;last=`${f.name}: ${r.error}`;}
    else{ok++;last=r.message;}
  }
  $("efi-fs-status").innerHTML=`<p style="color:var(--ok-text)">上传完成: 成功 ${ok} 个${fail?`, 失败 ${fail} 个（${escapeHtml(last)}）`:""}</p>`;
  await efiFsRefresh();
}

// ── 引导日志分析器 ───────────────────────────────────
let _logAnalyzeLastResult = null;

function logAnalyzePick(){
  $("log-analyze-file").click();
}

function logAnalyzePaste(){
  const ta=$("log-analyze-textarea");
  if(ta.value.trim()){toast("已有内容，请先清空再粘贴","warn");return;}
  navigator.clipboard.readText().then(t=>{
    ta.value=t;
    _logAnalyzeCharCount();
    toast("已粘贴剪贴板内容","success");
  }).catch(()=>toast("剪贴板读取失败，请手动粘贴","error"));
}

function logAnalyzeClear(){
  $("log-analyze-textarea").value="";
  _logAnalyzeCharCount();
  $("log-analyze-results").innerHTML="";
  _logAnalyzeLastResult=null;
}

$("log-analyze-file").addEventListener("change",e=>{
  const file=e.target.files[0];
  if(!file)return;
  const reader=new FileReader();
  reader.onload=()=>{$("log-analyze-textarea").value=reader.result;_logAnalyzeCharCount();};
  reader.readAsText(file,"utf-8");
  e.target.value="";
});

$("log-analyze-textarea").addEventListener("input",_logAnalyzeCharCount);

function _logAnalyzeCharCount(){
  const v=$("log-analyze-textarea").value;
  const n=v.length;
  $("log-analyze-charcount").textContent=`${n.toLocaleString()} 字符 · ${Math.ceil(n/80)} 行`;
}

async function runLogAnalyze(){
  const raw=$("log-analyze-textarea").value.trim();
  if(!raw){toast("请先选择或粘贴日志内容","warn");return;}
  if(raw.length>10*1024*1024){toast("日志过大（最大 10MB）","error");return;}

  const btn=$("log-analyze-btn");
  const ld=$("log-analyze-loading");
  btn.disabled=true;ld.style.display="inline";
  $("log-analyze-results").innerHTML="";

  try{
    // 分批 base64 避免栈溢出
    let bin="";const CHUNK=0x8000;
    for(let i=0;i<raw.length;i+=CHUNK){
      bin+=String.fromCharCode.apply(null,raw.split("").slice(i,i+CHUNK));
    }
    const b64=btoa(bin);

    const r=await api("POST","/api/bootlog/analyze",{content:b64});
    if(r.error){throw new Error(r.error);}

    _logAnalyzeLastResult=r;
    _renderLogResults(r);
  }catch(e){
    $("log-analyze-results").innerHTML=`<div class="card" style="margin-top:8px;border-left:3px solid var(--danger)"><h3 style="color:var(--danger)">分析失败</h3><p style="font-size:.8rem;color:var(--text3)">${escapeHtml(e.message)}</p></div>`;
  }finally{
    btn.disabled=false;ld.style.display="none";
  }
}

function _renderLogResults(r){
  const el=$("log-analyze-results");
  if(!r||!r.errors&&!r.warnings&&!r.suggestions){
    el.innerHTML=`<div class="card" style="margin-top:8px;border-left:3px solid var(--ok)"><h3 style="color:var(--ok)">未发现问题</h3><p style="font-size:.8rem;color:var(--text3)">日志内容看起来正常，共 ${r.line_count||0} 行。</p></div>`;
    return;
  }

  let html="";

  // 统计卡片
  const colorMap={error:"var(--danger)",warning:"var(--warn)",suggestion:"var(--info)"};
  const labelMap={error:"错误",warning:"警告",suggestion:"建议"};
  html+=`<div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px">`;
  [["errors",r.error_count,`${r.error_count} 个错误`,colorMap.error],
   ["warnings",r.warning_count,`${r.warning_count} 个警告`,colorMap.warning],
   ["suggestions",r.suggestion_count,`${r.suggestion_count} 条建议`,colorMap.suggestion]]
  .forEach(([key,count,label,color])=>{
    html+=`<div style="flex:1;min-width:120px;padding:12px;border-radius:8px;border-left:3px solid ${color};background:var(--bg2)">
      <div style="font-size:.85rem;font-weight:600;color:${color}">${label}</div>
      <div style="font-size:1.4rem;font-weight:600;color:${color};margin-top:2px">${count}</div>
    </div>`;
  });
  html+=`<div style="flex:1;min-width:120px;padding:12px;border-radius:8px;border-left:3px solid var(--text3);background:var(--bg2)">
    <div style="font-size:.85rem;font-weight:600;color:var(--text3)">日志行数</div>
    <div style="font-size:1.4rem;font-weight:600;color:var(--text3);margin-top:2px">${r.line_count||0}</div>
  </div></div>`;

  // 各类型详情
  const renderItems=(items,color,title)=>{
    if(!items.length)return"";
    let s=`<div style="margin-top:12px"><h3 style="font-size:.85rem;color:${color};margin-bottom:8px">${title}</h3>`;
    s+=`<div style="max-height:260px;overflow-y:auto;border:1px solid var(--border);border-radius:6px">`;
    items.forEach(item=>{
      s+=`<div style="padding:6px 10px;font-size:.76rem;color:var(--text);border-bottom:1px solid var(--border);font-family:ui-monospace,Consolas,monospace;line-height:1.5">
        <span style="color:${color};margin-right:6px">●</span>${escapeHtml(item)}
      </div>`;
    });
    s+=`</div></div>`;
    return s;
  };

  html+=renderItems(r.errors,"var(--danger)","错误（"+r.errors.length+" 条）");
  html+=renderItems(r.warnings,"var(--warn)","警告（"+r.warnings.length+" 条）");
  html+=renderItems(r.suggestions,"var(--info)","建议（"+r.suggestions.length+" 条）");

  el.innerHTML=html;
}

// ── 初始化 ───────────────────────────────────
(async()=>{
  applyTheme(localStorage.getItem("efi-theme")||"dark");
  await _ensureTok();      // 预取 Token，存入 sessionStorage
  es = await _connectSSE(); // 建立 SSE 连接（带 Token）
  await loadSI();await loadTasks();
})();
// ── 选择框增强：包成可控下拉，原生 select 仍是唯一数据/事件源 ──
(()=>{
  const SVG=(n,c)=>`<svg class="${c}"><use href="#i-${n}"></use></svg>`;
  const optVal=o=>o.hasAttribute("value")?o.getAttribute("value"):o.text;
  const closeAll=()=>document.querySelectorAll(".hs.hs-open").forEach(w=>w.classList.remove("hs-open"));

  // 程序化 sel.value=... 不触发 change / MutationObserver，拦截 setter 同步显示层
  const d=Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype,"value");
  Object.defineProperty(HTMLSelectElement.prototype,"value",{
    configurable:true,enumerable:d.enumerable,get:d.get,
    set(v){ d.set.call(this,v); if(this._hsSync) this._hsSync(); }
  });

  function sync(sel){
    const w=sel._hsWrap; if(!w) return;
    const tr=w.querySelector(".hs-trigger"),lb=w.querySelector(".hs-label"),pn=w.querySelector(".hs-panel");
    const cur=sel.value, opts=Array.from(sel.options);
    let label="";
    pn.innerHTML=opts.map(o=>{
      const v=optVal(o),t=o.text,on=v===cur;
      if(on) label=t;
      return `<div class="hs-opt${on?" sel":""}" data-v="${escapeHtml(v)}" role="option" aria-selected="${on}">${SVG("check","hs-check")}<span class="hs-txt">${escapeHtml(t)}</span></div>`;
    }).join("") || `<div class="hs-empty" style="padding:8px;font-size:.82rem">暂无选项</div>`;
    lb.textContent=label||"选择…";
    lb.classList.toggle("ph",!label);
    tr.disabled=sel.disabled;
    w.classList.toggle("is-disabled",sel.disabled);
    w.querySelectorAll(".hs-opt.cur").forEach(o=>o.classList.remove("cur"));
  }

  function enhance(sel){
    if(sel._hsWrap||!sel.parentNode) return;
    const w=document.createElement("div");
    w.className="hs";
    const st=sel.getAttribute("style");
    if(st) w.setAttribute("style",st);
    sel.removeAttribute("style");
    // 先挂标记，避免 appendChild(sel) 触发 body observer 重入
    sel._hsWrap=w; sel._hsSync=()=>sync(sel);
    const tr=document.createElement("button");
    tr.type="button"; tr.className="hs-trigger"; tr.setAttribute("aria-haspopup","listbox");
    tr.innerHTML=`<span class="hs-label"></span>${SVG("chevron-down","hs-caret")}`;
    const pn=document.createElement("div");
    pn.className="hs-panel"; pn.setAttribute("role","listbox");
    w.appendChild(tr); w.appendChild(pn);
    sel.parentNode.insertBefore(w,sel);
    w.appendChild(sel);
    sel.classList.add("hs-native");
    sync(sel);

    tr.addEventListener("click",e=>{
      e.stopPropagation();
      if(sel.disabled) return;
      const open=w.classList.contains("hs-open");
      closeAll();
      if(!open){
        sync(sel);
        w.classList.add("hs-open");
        const first=w.querySelector(".hs-opt.sel");
        if(first) first.scrollIntoView({block:"nearest"});
      }
    });
    pn.addEventListener("click",e=>{
      const o=e.target.closest(".hs-opt"); if(!o) return;
      sel.value=o.dataset.v;
      sel.dispatchEvent(new Event("change",{bubbles:true}));
      sync(sel); closeAll(); tr.focus();
    });
    sel.addEventListener("change",()=>sync(sel));
    new MutationObserver(()=>sync(sel)).observe(sel,{
      childList:true,subtree:true,attributes:true,attributeFilter:["selected","disabled"]
    });
  }

  document.addEventListener("click",e=>{ if(!e.target.closest(".hs")) closeAll(); });
  document.addEventListener("keydown",e=>{
    const w=document.querySelector(".hs.hs-open"); if(!w) return;
    if(e.key==="Escape"){ closeAll(); w.querySelector(".hs-trigger").focus(); return; }
    const opts=Array.from(w.querySelectorAll(".hs-opt"));
    if(e.key==="ArrowDown"||e.key==="ArrowUp"){
      e.preventDefault();
      let i=opts.findIndex(o=>o.classList.contains("cur"));
      i=i<0?(e.key==="ArrowDown"?-1:0):i+(e.key==="ArrowDown"?1:-1);
      i=Math.max(0,Math.min(opts.length-1,i));
      opts.forEach(o=>o.classList.remove("cur"));
      if(opts[i]){ opts[i].classList.add("cur"); opts[i].scrollIntoView({block:"nearest"}); }
    }else if(e.key==="Enter"){
      const o=w.querySelector(".hs-opt.cur");
      if(o){ e.preventDefault(); o.click(); }
    }
  });

  new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(n=>{
    if(n.nodeType!==1) return;
    if(n.tagName==="SELECT") enhance(n);
    else if(n.querySelectorAll) n.querySelectorAll("select").forEach(enhance);
  }))).observe(document.body,{childList:true,subtree:true});
  document.querySelectorAll("select").forEach(enhance);
})();
// ── B: 侧栏筛选 + 分组折叠（折叠状态持久化） ──
(()=>{
  const navEl=document.querySelector(".sidebar");
  const filter=document.getElementById("nav-filter");
  if(!navEl||!filter) return;
  const heads=Array.from(navEl.querySelectorAll(".ng"));
  const groups=heads.map((ng,i)=>{
    const items=[];
    let n=ng.nextElementSibling;
    while(n&&!n.classList.contains("ng")){
      if(n.classList.contains("ni")) items.push(n);
      n=n.nextElementSibling;
    }
    return {ng,items,collapsed:i>=2};
  });
  let saved={};
  try{ saved=JSON.parse(localStorage.getItem("efi-nav-groups")||"{}"); }catch(e){}
  groups.forEach((g,i)=>{ if(typeof saved[i]==="boolean") g.collapsed=saved[i]; });
  const save=()=>{ try{ localStorage.setItem("efi-nav-groups",JSON.stringify(groups.map(g=>g.collapsed))); }catch(e){} };

  window.filterNav=function(){
    const term=(filter.value||"").trim().toLowerCase();
    const mobile=window.matchMedia("(max-width:680px)").matches;
    const filtering=term.length>0;
    groups.forEach(g=>{
      const open=filtering||!g.collapsed;
      let matched=0;
      g.items.forEach(it=>{
        const text=(it.textContent||"").toLowerCase();
        const key=(it.getAttribute("data-tab")||"").toLowerCase();
        const match=!filtering||text.includes(term)||key.includes(term);
        if(match) matched++;
        const show=mobile||(open&&match);
        it.classList.toggle("nav-hidden",!show);
      });
      g.ng.classList.toggle("nav-hidden",mobile||(filtering&&matched===0));
      g.ng.classList.toggle("collapsed",!mobile&&!filtering&&g.collapsed);
    });
  };
  heads.forEach((ng,i)=>ng.addEventListener("click",()=>{
    groups[i].collapsed=!groups[i].collapsed;
    save(); window.filterNav();
  }));
  // 切换页面时展开当前页所在组，避免侧栏高亮消失；折叠操作不触发
  new MutationObserver(ms=>{
    if(!ms.some(m=>m.target.classList&&m.target.classList.contains("ni")&&m.target.classList.contains("active")
      &&!(m.oldValue||"").split(/\s+/).includes("active"))) return;
    const act=navEl.querySelector(".ni.active");
    if(!act) return;
    const g=groups.find(g=>g.items.includes(act));
    if(g&&g.collapsed){ g.collapsed=false; save(); window.filterNav(); }
  }).observe(navEl,{subtree:true,attributes:true,attributeFilter:["class"],attributeOldValue:true});
  window.addEventListener("resize",()=>window.filterNav());
  filter.addEventListener("input",window.filterNav);
  window.filterNav();
})();
</script>
</body>
</html>
"""
