# efi_editor_page.py — EFI plist 编辑器独立页面（类 OCAT 风格）

EDITOR_PAGE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EFI Plist Editor — Hackintosh EFI Configurator</title>
<link rel="icon" type="image/png" href="/Image/logo-64.png">
<style>
*{box-sizing:border-box;margin:0;padding:0}
/* 统一线图标：一套 lucide 风格符号，16px / 1.5 描边 / currentColor */
.i{width:16px;height:16px;flex-shrink:0;stroke:currentColor;fill:none;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;vertical-align:-3px;margin-right:8px}
.tb-btn .i,.ctx-item .i,.topbar-back .i{margin-right:0}
:root{
  /* ── 中性 ramp（ink）：chrome 全中性，类型色只出现在 plist 内容里 ── */
  --bg:#0b0d14;--bg2:#11141c;--bg3:#07080d;--bg4:#1a1e28;--bg5:#0b0d14;
  --border:rgba(238,240,245,.08);--border2:rgba(238,240,245,.12);
  --text:#eef0f5;--text2:#a3a9b8;--text3:#7a8296;--text4:var(--text3);--text5:var(--text2);
  --accent:#00d4aa;--accent2:#00b899;--on-accent:#07120e;
  --danger:#e5484d;
  --sel-bg:var(--bg4);--sel-border:var(--accent);
  --tree-indent:16px;
  --font-ui:"Noto Sans SC","PingFang SC","Microsoft YaHei",'Segoe UI',system-ui,sans-serif;
  --mono:"JetBrains Mono","Cascadia Code",Consolas,"Noto Sans SC",monospace;
  /* 类型色（内容 moment）：每种颜色对应一种 plist 值类型 */
  --tc-string:#ce9178;--tc-int:#b5cea8;--tc-real:#b5cea8;--tc-bool:#569cd6;
  --tc-data:#4ec9b0;--tc-date:#c586c0;--tc-key:#9cdcfe;--tc-dict:#e8c47f;
  --tc-array:#e8c47f;
  --tb-bg:var(--bg3);--tb-btn:var(--bg4);--tb-hover:var(--bg2);
  --sb-bg:var(--bg2);
  --row-hover:var(--bg4);
  /* ── 设计令牌（与主页面统一：emil-design-eng / apple-design） ── */
  --ease-out:cubic-bezier(0.23,1,0.32,1);
  --ease-in-out:cubic-bezier(0.77,0,0.175,1);
  --ease-toast:ease;
  --dur-press:140ms;--dur-ui:180ms;--dur-row:100ms;--dur-theme:220ms;
  --shadow-sm:0 1px 2px rgba(0,0,0,.28);
  --shadow-md:0 4px 14px rgba(0,0,0,.34);
  --shadow-lg:0 12px 32px rgba(0,0,0,.42);
  --ring:0 0 0 3px rgba(0,212,170,.20);
}
[data-theme="light"]{
  --bg:#f5f7fa;--bg2:#ffffff;--bg3:#eff2f7;--bg4:#eceff4;--bg5:#f5f7fa;
  --border:rgba(17,24,39,.09);--border2:rgba(17,24,39,.14);
  --text:#111827;--text2:#4b5565;--text3:#6b7487;--text4:var(--text3);--text5:var(--text2);
  --accent:#007f66;--accent2:#006b56;--on-accent:#ffffff;
  --danger:#c0392b;
  --sel-bg:var(--bg4);--sel-border:var(--accent);
  --tc-string:#a31515;--tc-int:#098658;--tc-real:#098658;--tc-bool:#0000ff;
  --tc-data:#267f99;--tc-date:#811f3f;--tc-key:#001080;--tc-dict:#7d4f00;
  --tc-array:#7d4f00;
  --tb-bg:var(--bg3);--tb-btn:var(--bg4);--tb-hover:var(--bg5);
  --sb-bg:var(--bg2);
  --row-hover:var(--bg4);
  --shadow-sm:0 1px 2px rgba(16,24,40,.07);
  --shadow-md:0 4px 14px rgba(16,24,40,.13);
  --shadow-lg:0 12px 32px rgba(16,24,40,.18);
  --ring:0 0 0 3px rgba(0,127,102,.16);
}
body{font-family:var(--font-ui);background:var(--bg);color:var(--text);height:100vh;display:flex;flex-direction:column;overflow:hidden;font-size:14px;font-optical-sizing:auto;
  line-height:1.6;letter-spacing:0;line-break:strict;font-variant-numeric:tabular-nums}
/* ── 顶栏 ── */
.topbar{background:var(--bg2);border-bottom:1px solid var(--border);display:flex;align-items:center;gap:0;padding:0;height:40px;flex-shrink:0}
.topbar-title{padding:0 16px;font-size:.875rem;font-weight:600;color:var(--text);white-space:nowrap;border-right:1px solid var(--border)}
.topbar-back{padding:0 12px;height:100%;display:flex;align-items:center;gap:8px;color:var(--text2);font-size:.875rem;cursor:pointer;border:none;background:none;transition:background-color var(--dur-ui) var(--ease-out),color var(--dur-ui) var(--ease-out),transform var(--dur-press) var(--ease-out)}
.topbar-back:active{transform:scale(.97)}
.topbar-sep{width:1px;height:100%;background:var(--border);flex-shrink:0}
/* ── 工具栏 ── */
.toolbar{background:var(--tb-bg);border-bottom:1px solid var(--border);display:flex;align-items:center;gap:4px;padding:4px 8px;flex-shrink:0;height:36px}
.tb-btn{display:inline-flex;align-items:center;gap:8px;padding:4px 12px;border:1px solid var(--border);border-radius:4px;cursor:pointer;font-size:.75rem;font-family:var(--mono);background:var(--tb-btn);color:var(--text2);transition:transform var(--dur-press) var(--ease-out),background-color var(--dur-ui) var(--ease-out),border-color var(--dur-ui) var(--ease-out)}
.tb-btn:not(:disabled):active{transform:scale(.97)}
.tb-btn:disabled{opacity:.4;cursor:not-allowed}
.tb-btn.danger{color:var(--danger)}
.tb-btn.danger:hover{background:var(--bg4);border-color:var(--danger)}
.tb-sep{width:1px;height:20px;background:var(--border);margin:0 4px}
.tb-spacer{flex:1}
.file-selector{display:flex;align-items:center;gap:8px;font-size:.75rem;font-family:var(--mono);color:var(--text3)}
.file-selector select{background:var(--bg3);border:1px solid var(--border2);color:var(--text);border-radius:4px;padding:4px 8px;font-size:.75rem;max-width:300px}
.file-selector select:focus{outline:none;border-color:var(--accent)}
/* ── 主体布局 ── */
.main-layout{display:flex;flex:1;overflow:hidden}
/* ── 树面板 ── */
.tree-panel{width:55%;min-width:300px;border-right:1px solid var(--border);display:flex;flex-direction:column;overflow:hidden;background:var(--bg5)}
.tree-header{background:var(--bg2);border-bottom:1px solid var(--border);padding:8px 12px;display:flex;gap:0;font-size:.75rem;font-family:var(--mono);font-weight:400;color:var(--text3);flex-shrink:0}
.tree-header .col-name{flex:1;padding:4px}
.tree-header .col-type{width:96px;padding:4px;text-align:left}
.tree-header .col-value{width:200px;padding:4px;min-width:0}
.tree-scroll{flex:1;overflow:auto}
.tree-body{min-width:max-content}
/* ── 树行 ── */
.tr{display:flex;align-items:center;min-height:24px;cursor:pointer;border-bottom:1px solid transparent;user-select:none;transition:background-color var(--dur-row) var(--ease-out)}
.tr.selected{background:var(--sel-bg);border-bottom:1px solid var(--sel-border)}
.tr .col-name{flex:1;display:flex;align-items:center;padding:4px 4px 4px 0;min-width:200px;white-space:nowrap;overflow:hidden}
.tr .col-type{width:96px;padding:4px;font-size:.75rem;white-space:nowrap}
.tr .col-value{width:200px;padding:4px;font-size:.75rem;font-family:var(--mono);color:var(--text2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.indent{display:inline-block;flex-shrink:0}
.toggle{width:16px;height:16px;display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;font-size:.75rem;font-family:var(--mono);color:var(--text3);margin-right:4px;cursor:pointer;transition:transform var(--dur-press) var(--ease-out)}
.toggle.open{transform:rotate(90deg)}
.toggle.leaf{opacity:0;pointer-events:none}
.key-name{color:var(--tc-key);font-size:.875rem;font-family:var(--mono);font-weight:400}
.key-idx{color:var(--text3);font-size:.75rem;font-family:var(--mono)}
.key-root{color:var(--text);font-size:.875rem;font-family:var(--mono);font-weight:600}
/* type badges：安静的 mono 键帽，颜色只标含义 */
.type-badge{font-size:.75rem;padding:0 4px;border-radius:4px;font-family:var(--mono);font-weight:400;background:var(--bg4);border:1px solid var(--border);opacity:1}
.t-string{color:var(--tc-string)}
.t-integer{color:var(--tc-int)}
.t-real{color:var(--tc-real)}
.t-boolean{color:var(--tc-bool)}
.t-data{color:var(--tc-data)}
.t-date{color:var(--tc-date)}
.t-dict{color:var(--tc-dict)}
.t-array{color:var(--tc-array)}
/* bool value color */
.v-true{color:var(--accent)}
.v-false{color:var(--text3)}
/* ── 编辑面板 ── */
.edit-panel{flex:1;display:flex;flex-direction:column;overflow:hidden;background:var(--bg2)}
.edit-header{background:var(--bg3);border-bottom:1px solid var(--border);padding:8px 16px;font-size:.75rem;color:var(--text3);flex-shrink:0;display:flex;align-items:center;gap:8px}
.edit-header .breadcrumb{color:var(--text2);font-family:var(--mono);font-size:.75rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.edit-body{flex:1;overflow-y:auto;padding:16px}
.edit-body.no-sel{display:flex;align-items:center;justify-content:center;color:var(--text3);font-size:.875rem;flex-direction:column;gap:8px}
.field-group{margin-bottom:16px}
.field-label{font-size:.75rem;color:var(--text3);margin-bottom:4px;font-family:var(--mono);font-weight:400;letter-spacing:0}
.field-input{width:100%;background:var(--bg);border:1px solid var(--border);color:var(--text);border-radius:4px;padding:8px 12px;font-size:.875rem;font-family:var(--mono);transition:border-color var(--dur-ui) var(--ease-out),box-shadow var(--dur-ui) var(--ease-out)}
.field-input:focus{outline:none;border-color:var(--accent);box-shadow:var(--ring)}
textarea.field-input{resize:vertical;min-height:80px}
.type-select{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:16px}
.type-opt{padding:4px 12px;border:1px solid var(--border);border-radius:4px;cursor:pointer;font-size:.75rem;font-family:var(--mono);background:var(--bg3);color:var(--text2);transition:transform var(--dur-press) var(--ease-out),background-color var(--dur-ui) var(--ease-out)}
.type-opt:active{transform:scale(.97)}
.type-opt.active{background:var(--accent);color:var(--on-accent);border-color:var(--accent)}
.save-row{display:flex;gap:8px;align-items:center;padding-top:8px;border-top:1px solid var(--border)}
.save-btn{padding:8px 16px;border:1px solid transparent;border-radius:4px;cursor:pointer;font-size:.875rem;font-weight:500;background:var(--accent);color:var(--on-accent);transition:transform var(--dur-press) var(--ease-out),background-color var(--dur-ui) var(--ease-out)}
.save-btn:not(:disabled):active{transform:scale(.97)}
.save-btn:hover{background:var(--accent2)}
.save-btn:disabled{opacity:.4;cursor:not-allowed}
.del-btn{padding:8px 12px;border:1px solid var(--border);border-radius:4px;cursor:pointer;font-size:.875rem;font-weight:500;background:transparent;color:var(--danger);transition:transform var(--dur-press) var(--ease-out),background-color var(--dur-ui) var(--ease-out),border-color var(--dur-ui) var(--ease-out)}
.del-btn:active{transform:scale(.97)}
.del-btn:hover{background:var(--bg4);border-color:var(--danger)}
.msg{font-size:.75rem;padding:4px 8px;border-radius:4px;font-family:var(--mono);transition:opacity var(--dur-ui) var(--ease-out)}
.msg.ok{background:var(--bg4);color:var(--accent)}
.msg.err{background:var(--bg4);color:var(--danger)}
/* ── bool toggle ── */
.bool-toggle{display:flex;gap:8px}
.bool-opt{padding:4px 16px;border:1px solid var(--border);border-radius:4px;cursor:pointer;font-size:.875rem;font-family:var(--mono);background:var(--bg3);color:var(--text2);transition:transform var(--dur-press) var(--ease-out),background-color var(--dur-ui) var(--ease-out)}
.bool-opt:active{transform:scale(.97)}
.bool-opt.active-true{background:var(--bg4);color:var(--accent);border-color:var(--accent)}
.bool-opt.active-false{background:var(--bg4);color:var(--text3);border-color:var(--border2)}
/* ── 状态栏 ── */
.statusbar{background:var(--bg2);border-top:1px solid var(--border);padding:4px 12px;font-size:.75rem;font-family:var(--mono);color:var(--text3);display:flex;gap:16px;flex-shrink:0;height:24px;align-items:center}
.statusbar .sb-path{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.statusbar .sb-count{white-space:nowrap}
.statusbar .sb-saved{color:var(--accent)}
/* ── add node panel ── */
.add-panel{border:1px solid var(--border);border-radius:8px;padding:16px;background:var(--bg3);margin-bottom:16px}
.add-panel h4{font-size:.875rem;color:var(--text2);margin-bottom:12px;font-weight:500}
/* ── 搜索 ── */
.search-bar{display:flex;align-items:center;gap:8px;padding:8px 12px;background:var(--bg3);border-bottom:1px solid var(--border)}
.search-bar input{background:var(--bg);border:1px solid var(--border2);color:var(--text);border-radius:4px;padding:4px 8px;font-size:.75rem;font-family:var(--mono);width:200px}
.search-bar input:focus{outline:none;border-color:var(--accent)}
.search-highlight{background:var(--accent);color:var(--on-accent);border-radius:4px}
/* ── 展开/折叠 badge ── */
.count-badge{font-size:.75rem;font-family:var(--mono);color:var(--text3);margin-left:4px}
/* ── 右键菜单 ── */
.ctx-menu{position:fixed;background:var(--bg2);border:1px solid var(--border2);border-radius:8px;box-shadow:var(--shadow-md);z-index:9999;min-width:160px;padding:4px 0;display:none;transform-origin:top left}
.ctx-item{padding:8px 16px;font-size:.875rem;cursor:pointer;color:var(--text2);transition:background-color var(--dur-row) var(--ease-out),color var(--dur-row) var(--ease-out)}
.ctx-sep{height:1px;background:var(--border);margin:4px 0}
.ctx-item.danger{color:var(--danger)}
.ctx-item.danger:hover{background:var(--bg4)}
/* scrollbar */
::-webkit-scrollbar{width:8px;height:8px}
::-webkit-scrollbar-track{background:var(--bg)}
::-webkit-scrollbar-thumb{background:var(--border2);border-radius:4px}
::-webkit-scrollbar-thumb:hover{background:var(--text4)}
/* resize handle */
.resize-handle{width:4px;background:transparent;cursor:col-resize;flex-shrink:0;transition:background-color var(--dur-ui) var(--ease-out)}
.resize-handle:hover,.resize-handle.dragging{background:var(--accent)}

/* 触屏 tap 会误触发 sticky hover，仅指针设备启用行高亮 */
@media (hover:hover) and (pointer:fine){
  .tr:hover{background:var(--row-hover)}
  .topbar-back:hover{background:var(--bg3);color:var(--text)}
  .tb-btn:hover{background:var(--tb-hover);border-color:var(--border2)}
  .type-opt:hover,.bool-opt:hover{background:var(--bg4)}
  .ctx-item:hover{background:var(--accent);color:var(--on-accent)}
}
@media (hover:none){.tr:hover{background:transparent}}
/* 减少动态效果：保留颜色/透明度过渡，去掉位移与缩放 */
@media (prefers-reduced-motion:reduce){
  .topbar-back:active,.tb-btn:not(:disabled):active,.type-opt:active,
  .save-btn:not(:disabled):active,.del-btn:active,.bool-opt:active{transform:none}
  .toggle{transition:none}
  .tr,.tb-btn,.topbar-back,.type-opt,.save-btn,.del-btn,.bool-opt,
  .ctx-item,.msg,.field-input,.resize-handle{transition-duration:.01ms}
}
/* ── 选择框：自定义下拉（原生 select 保留为逻辑载体，隐藏但可读写） ── */
.hs{position:relative;display:block;width:100%;font-family:inherit}
.hs-native{position:absolute!important;inset:0;width:100%!important;height:100%!important;opacity:0;pointer-events:none;z-index:-1}
.hs-trigger{display:flex;align-items:center;gap:8px;width:100%;padding:8px 12px;background:var(--bg3);color:var(--text);border:1px solid var(--border);border-radius:8px;cursor:pointer;font-family:inherit;font-size:.875rem;font-weight:400;line-height:1.25;text-align:left;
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
/* ── 编辑器工具栏适配 ── */
.file-selector .hs{flex:0 1 300px;max-width:300px;min-width:0;width:auto}
.file-selector .hs-trigger{height:26px;padding:4px 8px;background:var(--bg3);border:1px solid var(--border2);border-radius:4px;font-family:var(--mono);font-size:.75rem;color:var(--text)}
.file-selector .hs-label{color:var(--text2)}
.file-selector .hs-caret{width:14px;height:14px}
.file-selector .hs-panel{border-radius:4px;font-family:var(--mono);font-size:.75rem}
.file-selector .hs-opt{min-height:28px;border-radius:4px}
/* ── Liquid Glass（编辑器页轻量化：chrome 玻璃 + 控件圆滑，密集数据区保持不透明） ── */
:root{
  --glass-blur:blur(16px) saturate(150%);
  --glass-btn-blur:blur(8px) saturate(140%);
  --glass-chrome:rgba(17,20,28,.66);
  --glass-float:rgba(28,33,44,.80);
  --glass-input:rgba(255,255,255,.045);
  --glass-btn:rgba(255,255,255,.07);
  --glass-border:rgba(255,255,255,.12);
  --glass-hi:rgba(255,255,255,.12);
  --glass-hi-grad:rgba(255,255,255,.09);
  --glass-hi-bp:rgba(255,255,255,.16);
  --glass-shadow:0 10px 30px rgba(0,0,0,.26);
  --glass-glow-a:rgba(0,212,170,.09);
  --glass-glow-b:rgba(94,124,226,.08);
}
[data-theme="light"]{
  --glass-chrome:rgba(255,255,255,.72);
  --glass-float:rgba(255,255,255,.86);
  --glass-input:rgba(255,255,255,.55);
  --glass-btn:rgba(255,255,255,.62);
  --glass-border:rgba(255,255,255,.85);
  --glass-hi:rgba(255,255,255,.50);
  --glass-hi-grad:rgba(255,255,255,.14);
  --glass-hi-bp:rgba(255,255,255,.28);
  --glass-shadow:0 10px 30px rgba(16,24,40,.09);
  --glass-glow-a:rgba(0,127,102,.07);
  --glass-glow-b:rgba(90,130,220,.06);
}
body{background-image:radial-gradient(1100px 620px at 8% -12%,var(--glass-glow-a),transparent 62%),
                      radial-gradient(900px 700px at 102% 8%,var(--glass-glow-b),transparent 60%);
  background-attachment:fixed}
/* chrome 玻璃：顶栏 / 工具栏 / 状态栏 / 两个面板头 */
.topbar,.toolbar,.statusbar,.tree-header,.edit-header{background:var(--glass-chrome);border-color:var(--glass-border);
  -webkit-backdrop-filter:var(--glass-blur);backdrop-filter:var(--glass-blur)}
.topbar,.toolbar{box-shadow:inset 0 -1px 0 var(--glass-hi)}
/* 浮层玻璃 */
.hs-panel{background:var(--glass-float);border-color:var(--glass-border);border-radius:14px;
  box-shadow:inset 0 1px 0 var(--glass-hi),var(--glass-shadow);
  -webkit-backdrop-filter:var(--glass-blur);backdrop-filter:var(--glass-blur)}
.hs-opt{border-radius:8px}
/* 按钮：胶囊 + 镜面渐变 + 内高光 */
.tb-btn,.save-btn,.del-btn,.type-opt,.bool-opt,.msg{border-radius:999px}
.tb-btn,.del-btn,.type-opt,.bool-opt{
  background-image:linear-gradient(180deg,var(--glass-hi-grad),transparent 60%);
  -webkit-backdrop-filter:var(--glass-btn-blur);backdrop-filter:var(--glass-btn-blur)}
.tb-btn{background-color:var(--glass-btn);box-shadow:inset 0 1px 0 var(--glass-hi)}
/* 保存按钮是实色 accent 主按钮，不叠镜面渐变（避免「果冻条」） */
.save-btn{background-image:none;box-shadow:inset 0 1px 0 var(--glass-hi-bp),var(--shadow-sm)}
.save-btn:hover{background-image:none}
.tb-btn:hover,.del-btn:hover,.tb-btn.danger:hover,
.type-opt.active,.bool-opt.active-true,.bool-opt.active-false{
  background-image:linear-gradient(180deg,var(--glass-hi-grad),transparent 60%)}
.file-selector .hs-trigger{border-radius:999px}
.file-selector .hs-panel{border-radius:14px}
.file-selector .hs-opt{border-radius:8px}
.field-input{border-radius:12px;background-color:var(--glass-input)}
/* 下拉浮层：工具栏的 backdrop-filter 是独立层叠上下文，主体布局会盖住面板。
   打开时提升工具栏，并让顶栏/状态栏保持最上层。 */
.toolbar:has(.hs-open){position:relative;z-index:70}
.topbar,.statusbar{position:relative;z-index:80}
/* 浮层菜单要压住背后文字，半透明玻璃底会与主体内容叠字影响可读性 */
.hs-panel{background:rgba(26,30,40,.97)}
[data-theme="light"] .hs-panel{background:rgba(255,255,255,.97)}
/* ── unslop polish（第二轮：沿用既有方向，只收敛审计发现的离群处） ── */
/* Spacing/Layout：控件成组换行，中文标签不再被压成竖排；浮层仍不被裁剪 */
.toolbar{flex-wrap:wrap;height:auto;min-height:36px;row-gap:4px}
.tb-btn,.file-selector,.file-selector .hs,.tb-sep{white-space:nowrap;flex-shrink:0}
.tb-btn{gap:6px}
.toolbar > div:last-child{margin-left:auto}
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
<symbol id="i-volume" viewBox="0 0 24 24"><path d="M4 9v6h4l5 4V5L8 9z"/><path d="M17 9a4 4 0 0 1 0 6"/></symbol>
<symbol id="i-film" viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 4v16M17 4v16M3 9h4M3 15h4M17 9h4M17 15h4"/></symbol>
<symbol id="i-info" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7h.01"/></symbol>
<symbol id="i-party" viewBox="0 0 24 24"><path d="m3 21 7-14 7 7z"/><path d="M14 3h.01M20 7h.01M19 13h.01M8 3h.01"/></symbol>
<symbol id="i-database" viewBox="0 0 24 24"><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/></symbol>
</defs></svg>

<!-- 顶栏 -->
<div class="topbar">
  <button class="topbar-back" onclick="goHome()">← 返回主界面</button>
  <div class="topbar-sep"></div>
  <div class="topbar-title">EFI Plist Editor</div>
  <div style="flex:1"></div>
  <button class="topbar-back" onclick="toggleTheme()" title="切换主题"><svg class="i"><use href="#i-moon"></use></svg></button>
</div>
<!-- 工具栏 -->
<div class="toolbar">
  <!-- 文件选择 -->
  <div class="file-selector">
    <span>文件：</span>
    <select id="fileSelect" onchange="loadSelectedFile()">
      <option value="">— 选择 plist 文件 —</option>
    </select>
    <button class="tb-btn" onclick="refreshFileList()" title="刷新文件列表"><svg class="i"><use href="#i-refresh"></use></svg></button>
  </div>
  <!-- 外部文件夹 -->
  <div style="display:flex;align-items:center;gap:4px;margin-left:8px">
    <input id="extDirInput" type="text" placeholder="外部文件夹路径..."
      style="background:var(--bg);border:1px solid var(--border2);color:var(--text);border-radius:4px;padding:4px 8px;font-size:.75rem;width:220px"
      onkeydown="if(event.key==='Enter')openExtDir()">
    <button class="tb-btn" onclick="openExtDir()" title="打开外部文件夹">打开</button>
    <button class="tb-btn" onclick="resetToLocal()" title="返回项目目录"><svg class="i"><use href="#i-home"></use></svg></button>
  </div>
  <div class="tb-sep"></div>
  <button class="tb-btn" onclick="saveFile()" id="btnSave" disabled><svg class="i"><use href="#i-save"></use></svg>保存</button>
  <button class="tb-btn" onclick="expandAll()"><svg class="i"><use href="#i-chevron-down"></use></svg>全部展开</button>
  <button class="tb-btn" onclick="collapseAll()"><svg class="i"><use href="#i-chevron-up"></use></svg>全部折叠</button>
  <div class="tb-sep"></div>
  <button class="tb-btn" onclick="addNodeToSelected()" id="btnAdd" disabled><svg class="i"><use href="#i-plus"></use></svg>添加子项</button>
  <button class="tb-btn danger" onclick="deleteSelected()" id="btnDel" disabled><svg class="i"><use href="#i-trash"></use></svg>删除</button>
  <div class="tb-sep"></div>
  <button class="tb-btn" onclick="moveSelectedUp()" id="btnUp" disabled><svg class="i"><use href="#i-arrow-up"></use></svg>上移</button>
  <button class="tb-btn" onclick="moveSelectedDown()" id="btnDown" disabled><svg class="i"><use href="#i-arrow-down"></use></svg>下移</button>
  <div class="tb-spacer"></div>
  <!-- 搜索 -->
  <div style="display:flex;align-items:center;gap:4px">
    <input id="searchInput" type="text" placeholder="搜索键名..." style="background:var(--bg);border:1px solid var(--border2);color:var(--text);border-radius:4px;padding:4px 8px;font-size:.78rem;width:170px" oninput="doSearch(this.value)" onkeydown="searchNav(event)">
    <span id="searchCount" style="font-size:.75rem;color:var(--text4)"></span>
  </div>
</div>
<!-- 主体 -->
<div class="main-layout">
  <!-- 树面板 -->
  <div class="tree-panel" id="treePanel">
    <div class="tree-header">
      <div class="col-name">键名</div>
      <div class="col-type">类型</div>
      <div class="col-value">值</div>
    </div>
    <div class="tree-scroll" id="treeScroll">
      <div class="tree-body" id="treeBody">
        <div style="padding:32px;text-align:center;color:var(--text4)">请选择一个 plist 文件</div>
      </div>
    </div>
  </div>
  <!-- 拖拽分割线 -->
  <div class="resize-handle" id="resizeHandle"></div>
  <!-- 编辑面板 -->
  <div class="edit-panel" id="editPanel">
    <div class="edit-header">
      <span>属性</span>
      <span class="breadcrumb" id="editBreadcrumb">未选择节点</span>
    </div>
    <div class="edit-body no-sel" id="editBody">
      <div></div>
      <div>从左侧树中选择一个节点</div>
    </div>
  </div>
</div>
<!-- 状态栏 -->
<div class="statusbar">
  <span class="sb-path" id="sbPath">未打开文件</span>
  <span class="sb-count" id="sbCount"></span>
  <span id="sbSaved"></span>
</div>
<!-- 右键菜单 -->
<div class="ctx-menu" id="ctxMenu">
  <div class="ctx-item" onclick="ctxAction('add')"><svg class="i"><use href="#i-plus"></use></svg>添加子项</div>
  <div class="ctx-item" onclick="ctxAction('addSibling')"><svg class="i"><use href="#i-file"></use></svg>添加同级项</div>
  <div class="ctx-sep"></div>
  <div class="ctx-item" onclick="ctxAction('up')"><svg class="i"><use href="#i-arrow-up"></use></svg>上移</div>
  <div class="ctx-item" onclick="ctxAction('down')"><svg class="i"><use href="#i-arrow-down"></use></svg>下移</div>
  <div class="ctx-sep"></div>
  <div class="ctx-item" onclick="ctxAction('copy')"><svg class="i"><use href="#i-clipboard"></use></svg>复制键路径</div>
  <div class="ctx-item" onclick="ctxAction('expand')"><svg class="i"><use href="#i-chevron-down"></use></svg>展开全部子项</div>
  <div class="ctx-item" onclick="ctxAction('collapse')"><svg class="i"><use href="#i-chevron-up"></use></svg>折叠全部子项</div>
  <div class="ctx-sep"></div>
  <div class="ctx-item danger" onclick="ctxAction('del')"><svg class="i"><use href="#i-trash"></use></svg>删除</div>
</div>

<script>
// ═══════════════════════════════════════════════
//  全局状态
// ═══════════════════════════════════════════════
let TOKEN = "";
let currentFile = "";
let plistData = null;        // 当前 plist JSON 树
let selectedPath = null;     // 选中节点的 key_path 数组
let expandedPaths = new Set();  // 展开的路径集合（序列化为 JSON 字符串）
let isDirty = false;
let searchMatches = [];
let searchIdx = 0;
let ctxTargetPath = null;

// 在独立页面中通过 /api/token 获取 Token
async function initToken(){
  try {
    const r = await fetch('/api/token');
    const d = await r.json();
    TOKEN = d.token || "";
  } catch(e){ TOKEN = ""; }
}

function api(path, opts={}){
  const headers = Object.assign({"X-EFI-Token": TOKEN, "Content-Type":"application/json"}, opts.headers||{});
  return fetch(path, {...opts, headers});
}

// ═══════════════════════════════════════════════
//  返回主页
// ═══════════════════════════════════════════════
function goHome(){
  if (window.opener) { window.opener.focus(); window.close(); }
  else { window.location.href = '/'; }
}

// ═══════════════════════════════════════════════
//  主题
// ═══════════════════════════════════════════════
function toggleTheme(){
  const t = document.documentElement.getAttribute('data-theme') === 'light' ? '' : 'light';
  document.documentElement.setAttribute('data-theme', t);
  localStorage.setItem('plistEditorTheme', t);
}
(()=>{ const t=localStorage.getItem('plistEditorTheme'); if(t) document.documentElement.setAttribute('data-theme',t); })();

// ═══════════════════════════════════════════════
//  文件列表
// ═══════════════════════════════════════════════
let currentBaseDir = ''; // 当前浏览的目录（空=默认项目目录）

async function refreshFileList(){
  const qs = currentBaseDir ? '?dir=' + encodeURIComponent(currentBaseDir) : '';
  const r = await api('/api/plist/list' + qs);
  const d = await r.json();
  const sel = document.getElementById('fileSelect');
  const prev = sel.value;
  while(sel.options.length > 1) sel.remove(1);
  for(const f of (d.plists||[])){
    const opt = new Option(f.rel + ' (' + (f.size/1024).toFixed(1) + ' KB)', f.path);
    sel.add(opt);
  }
  if(prev) sel.value = prev;
  document.getElementById('extDirInput').value = currentBaseDir;
  setStatus(currentBaseDir || '项目目录', '已加载 ' + (d.plists||[]).length + ' 个文件');
}

function openExtDir(){
  const inp = document.getElementById('extDirInput').value.trim();
  if(!inp) return alert('请输入文件夹路径');
  currentBaseDir = inp;
  refreshFileList();
}

function resetToLocal(){
  currentBaseDir = '';
  document.getElementById('extDirInput').value = '';
  refreshFileList();
}

async function loadSelectedFile(){
  const sel = document.getElementById('fileSelect');
  const path = sel.value;
  if(!path) return;
  currentFile = path;
  expandedPaths = new Set();
  selectedPath = null;
  isDirty = false;
  setSaved(false);
  setStatus(path, '');
  document.getElementById('editBody').className = 'edit-body no-sel';
  document.getElementById('editBody').innerHTML = '<div></div><div>从左侧树中选择一个节点</div>';
  document.getElementById('editBreadcrumb').textContent = '未选择节点';
  const r = await api('/api/plist/read?path=' + encodeURIComponent(path));
  const d = await r.json();
  if(d.error){ showMsg('err', '读取失败: ' + d.error); return; }
  plistData = d.data;
  // 默认展开根节点
  expandedPaths.add('[]');
  renderTree();
  updateToolbar();
  setStatus(path, countNodes(plistData) + ' 个节点');
}

function countNodes(obj, cnt=0){
  if(typeof obj === 'object' && obj !== null && !obj.__type){
    cnt++;
    const vals = Array.isArray(obj) ? obj : Object.values(obj);
    for(const v of vals) cnt = countNodes(v, cnt);
  } else cnt++;
  return cnt;
}

// ═══════════════════════════════════════════════
//  类型检测与工具
// ═══════════════════════════════════════════════
function getType(v){
  if(v === null || v === undefined) return 'string';
  if(typeof v === 'boolean') return 'boolean';
  if(typeof v === 'number') return Number.isInteger(v) ? 'integer' : 'real';
  if(typeof v === 'string') return 'string';
  if(Array.isArray(v)) return 'array';
  if(typeof v === 'object'){
    if(v.__type === 'data') return 'data';
    if(v.__type === 'date') return 'date';
    return 'dict';
  }
  return 'string';
}

function typeLabel(t){ return {string:'String',integer:'Integer',real:'Real',boolean:'Boolean',data:'Data',date:'Date',dict:'Dict',array:'Array'}[t]||t; }
function typeCls(t){ return 't-'+t; }

function formatValue(v, type){
  if(type === 'boolean') return v ? '<span class="v-true">true</span>' : '<span class="v-false">false</span>';
  if(type === 'data') return '<span style="color:var(--tc-data)">&lt;' + v.hex + '&gt;</span>';
  if(type === 'date') return '<span style="color:var(--tc-date)">' + v.value + '</span>';
  if(type === 'dict') return '<span class="count-badge">{ ' + Object.keys(v).length + ' }</span>';
  if(type === 'array') return '<span class="count-badge">[ ' + v.length + ' ]</span>';
  const s = String(v);
  return '<span style="color:var(--tc-' + type + ')">' + escHtml(s.length > 60 ? s.slice(0,60)+'…' : s) + '</span>';
}

function escHtml(s){ return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }

function pathKey(kp){ return JSON.stringify(kp); }

function getNodeByPath(data, kp){
  let node = data;
  for(let k of kp){
    if(node === null || node === undefined) return undefined;
    if(Array.isArray(node)) node = node[parseInt(k)];
    else node = node[k];
  }
  return node;
}

function getParentNode(data, kp){
  return kp.length === 0 ? null : getNodeByPath(data, kp.slice(0,-1));
}

// ═══════════════════════════════════════════════
//  渲染树
// ═══════════════════════════════════════════════
function renderTree(){
  if(!plistData){ document.getElementById('treeBody').innerHTML='<div style="padding:32px;text-align:center;color:var(--text4)">请选择一个 plist 文件</div>'; return; }
  const rows = [];
  buildRows(plistData, [], 'Root', rows);
  document.getElementById('treeBody').innerHTML = rows.join('');
  // restore selection highlight
  if(selectedPath){
    const el = document.querySelector('.tr[data-path="' + escAttr(pathKey(selectedPath)) + '"]');
    if(el) el.classList.add('selected');
  }
  applySearchHighlight();
}

function escAttr(s){ return s.replace(/"/g,'&quot;'); }

function buildRows(node, kp, displayKey, rows, depth=0){
  const type = getType(node);
  const pk = pathKey(kp);
  const isExpanded = expandedPaths.has(pk);
  const isContainer = (type === 'dict' || type === 'array');
  const isRoot = kp.length === 0;
  const indent = depth * parseInt(getComputedStyle(document.documentElement).getPropertyValue('--tree-indent')||'16');
  const hasChildren = isContainer && (Array.isArray(node) ? node.length > 0 : Object.keys(node).length > 0);

  const toggleCls = isContainer ? (isExpanded ? 'open' : '') : 'leaf';
  const keyDisplay = isRoot
    ? '<span class="key-root">' + escHtml(displayKey) + '</span>'
    : (typeof kp[kp.length-1] === 'number' || (typeof displayKey==='string' && !isNaN(parseInt(displayKey)) && parseInt(displayKey).toString()===displayKey))
      ? '<span class="key-idx">[' + displayKey + ']</span>'
      : '<span class="key-name" data-search-target>' + escHtml(String(displayKey)) + '</span>';

  const badge = '<span class="type-badge ' + typeCls(type) + '">' + typeLabel(type) + '</span>';
  const val = isContainer ? formatValue(node, type) : formatValue(node, type);

  rows.push(
    '<div class="tr" data-path="' + escAttr(pk) + '" data-depth="' + depth + '"' +
    ' onclick="selectRow(this)" ondblclick="toggleRow(\'' + escAttr(pk) + '\')"' +
    ' oncontextmenu="showCtx(event, \'' + escAttr(pk) + '\')">' +
    '<div class="col-name">' +
      '<span class="indent" style="width:' + (indent) + 'px"></span>' +
      '<span class="toggle ' + toggleCls + '" onclick="event.stopPropagation();toggleRow(\'' + escAttr(pk) + '\')">▶</span>' +
      keyDisplay +
    '</div>' +
    '<div class="col-type">' + badge + '</div>' +
    '<div class="col-value">' + val + '</div>' +
    '</div>'
  );

  if(isContainer && isExpanded){
    if(Array.isArray(node)){
      node.forEach((item, idx)=>{
        buildRows(item, [...kp, idx], idx, rows, depth+1);
      });
    } else {
      Object.entries(node).forEach(([k,v])=>{
        buildRows(v, [...kp, k], k, rows, depth+1);
      });
    }
  }
}

function toggleRow(pkStr){
  const kp = JSON.parse(pkStr);
  if(expandedPaths.has(pkStr)){
    // collapse — also collapse all children
    for(const ep of [...expandedPaths]){
      if(ep === pkStr || (ep.startsWith(pkStr.slice(0,-1)) && ep !== '[]')) expandedPaths.delete(ep);
    }
    expandedPaths.delete(pkStr);
  } else {
    expandedPaths.add(pkStr);
  }
  renderTree();
}

function selectRow(el){
  document.querySelectorAll('.tr.selected').forEach(r=>r.classList.remove('selected'));
  el.classList.add('selected');
  const pk = el.getAttribute('data-path');
  selectedPath = JSON.parse(pk);
  updateEditPanel();
  updateToolbar();
}

// ═══════════════════════════════════════════════
//  编辑面板
// ═══════════════════════════════════════════════
let editType = '';
let editBoolValue = false;

function updateEditPanel(){
  if(!selectedPath){ return; }
  const node = getNodeByPath(plistData, selectedPath);
  const type = getType(node);
  editType = type;
  const keyName = selectedPath.length > 0 ? selectedPath[selectedPath.length-1] : 'Root';
  const bc = selectedPath.length === 0 ? 'Root' : selectedPath.join(' › ');
  document.getElementById('editBreadcrumb').textContent = bc;
  const body = document.getElementById('editBody');
  body.className = 'edit-body';

  let html = '';
  // Key name (rename) — only for dict children, not root, not array index
  const parent = getParentNode(plistData, selectedPath);
  const isArrayChild = Array.isArray(parent);
  const isRoot = selectedPath.length === 0;
  if(!isRoot && !isArrayChild){
    html += '<div class="field-group"><div class="field-label">键名</div>' +
      '<input class="field-input" id="editKeyName" value="' + escHtml(String(keyName)) + '" placeholder="键名"></div>';
  }
  // Type selector
  html += '<div class="field-group"><div class="field-label">类型</div><div class="type-select" id="typeSelect">';
  ['string','integer','real','boolean','data','date','dict','array'].forEach(t=>{
    html += '<div class="type-opt ' + (t===type?'active':'') + '" onclick="changeType(\'' + t + '\')">' + typeLabel(t) + '</div>';
  });
  html += '</div></div>';
  // Value editor
  html += renderValueEditor(type, node);
  // Actions
  html += '<div class="save-row">';
  if(!isRoot){
    html += '<button class="del-btn" onclick="deleteSelected()">删除</button>';
  }
  html += '<button class="save-btn" id="panelSaveBtn" onclick="saveNodeValue()">应用</button>';
  html += '<span class="msg" id="editMsg"></span>';
  html += '</div>';
  // Add child (container only)
  if(type === 'dict' || type === 'array'){
    html += '<hr style="border:none;border-top:1px solid var(--border);margin:12px 0">';
    html += renderAddPanel(type);
  }
  body.innerHTML = html;
  if(type === 'boolean') editBoolValue = node;
}

function renderValueEditor(type, node){
  if(type === 'boolean'){
    const t = node === true;
    return '<div class="field-group"><div class="field-label">值</div>' +
      '<div class="bool-toggle">' +
      '<div class="bool-opt ' + (t ? 'active-true':'') + '" id="boolTrue" onclick="setBool(true)">TRUE</div>' +
      '<div class="bool-opt ' + (!t ? 'active-false':'') + '" id="boolFalse" onclick="setBool(false)">FALSE</div>' +
      '</div></div>';
  }
  if(type === 'dict' || type === 'array'){
    const cnt = Array.isArray(node) ? node.length : Object.keys(node).length;
    return '<div class="field-group"><div class="field-label">包含 ' + cnt + ' 个子项</div>' +
      '<div style="color:var(--text4);font-size:.78rem">请在左侧树中展开后编辑子项</div></div>';
  }
  if(type === 'data'){
    const hexVal = node && node.hex ? node.hex : '';
    return '<div class="field-group"><div class="field-label">值（十六进制）</div>' +
      '<input class="field-input" id="editValue" value="' + escHtml(hexVal) + '" placeholder="十六进制字符串，如 00010203" style="font-family:monospace"></div>';
  }
  if(type === 'date'){
    const dv = node && node.value ? node.value : new Date().toISOString();
    return '<div class="field-group"><div class="field-label">值（ISO 8601）</div>' +
      '<input class="field-input" id="editValue" value="' + escHtml(dv) + '" placeholder="2024-01-01T00:00:00"></div>';
  }
  const rawVal = (node !== null && node !== undefined) ? String(node) : '';
  const multiline = rawVal.length > 80 || rawVal.includes('\n');
  if(multiline){
    return '<div class="field-group"><div class="field-label">值</div>' +
      '<textarea class="field-input" id="editValue" rows="4">' + escHtml(rawVal) + '</textarea></div>';
  }
  return '<div class="field-group"><div class="field-label">值</div>' +
    '<input class="field-input" id="editValue" value="' + escHtml(rawVal) + '"></div>';
}

function renderAddPanel(parentType){
  const isArr = parentType === 'array';
  return '<div class="add-panel">' +
    '<h4>添加子项</h4>' +
    (!isArr ? '<div class="field-group"><div class="field-label">键名</div><input class="field-input" id="addKey" placeholder="新键名" style="margin-bottom:8px"></div>' : '') +
    '<div class="field-group"><div class="field-label">类型</div><div class="type-select" id="addTypeSelect">' +
    ['string','integer','real','boolean','data','dict','array'].map(t=>
      '<div class="type-opt ' + (t==='string'?'active':'') + '" onclick="selectAddType(\'' + t + '\')">' + typeLabel(t) + '</div>'
    ).join('') + '</div></div>' +
    '<div id="addValueArea"><div class="field-group"><div class="field-label">初始值</div><input class="field-input" id="addValue" placeholder="初始值（可为空）"></div></div>' +
    '<div style="display:flex;gap:8px;align-items:center"><button class="save-btn" onclick="addChildNode()">添加</button><span class="msg" id="addMsg"></span></div>' +
    '</div>';
}

function selectAddType(t){
  document.querySelectorAll('#addTypeSelect .type-opt').forEach(e=>e.classList.remove('active'));
  const el = document.querySelector('#addTypeSelect .type-opt[onclick*="' + t + '"]');
  if(el) el.classList.add('active');
  const area = document.getElementById('addValueArea');
  if(!area) return;
  if(t === 'boolean'){
    area.innerHTML = '<div class="field-group"><div class="field-label">初始值</div>' +
      '<div class="bool-toggle">' +
      '<div class="bool-opt active-true" id="addBoolTrue" onclick="toggleAddBool(true)">TRUE</div>' +
      '<div class="bool-opt" id="addBoolFalse" onclick="toggleAddBool(false)">FALSE</div>' +
      '</div></div>';
  } else if(t === 'dict' || t === 'array'){
    area.innerHTML = '<div style="color:var(--text4);font-size:.78rem;margin-bottom:8px">将创建一个空的 ' + typeLabel(t) + '</div>';
  } else {
    area.innerHTML = '<div class="field-group"><div class="field-label">初始值</div><input class="field-input" id="addValue" placeholder="初始值（可为空）"></div>';
  }
}

let addBoolValue = true;
function toggleAddBool(v){
  addBoolValue = v;
  document.getElementById('addBoolTrue').className = 'bool-opt' + (v?' active-true':'');
  document.getElementById('addBoolFalse').className = 'bool-opt' + (!v?' active-false':'');
}

function setBool(v){
  editBoolValue = v;
  document.getElementById('boolTrue').className = 'bool-opt' + (v?' active-true':'');
  document.getElementById('boolFalse').className = 'bool-opt' + (!v?' active-false':'');
}

function changeType(t){
  editType = t;
  document.querySelectorAll('#typeSelect .type-opt').forEach(e=>e.classList.remove('active'));
  const el = document.querySelector('#typeSelect .type-opt[onclick*="' + t + '"]');
  if(el) el.classList.add('active');
  // update value editor area
  const body = document.getElementById('editBody');
  const existing = body.querySelector('.field-group');
  // re-render value editor part
  const node = getNodeByPath(plistData, selectedPath);
  // replace just the value editor div (after type-select group)
  const groups = body.querySelectorAll('.field-group');
  // find value group (last before save-row, not key-name, not type)
  // simpler: just regenerate value area
  const saveRow = body.querySelector('.save-row');
  const addPnl  = body.querySelector('.add-panel');
  const hr      = body.querySelector('hr');
  // default value for new type
  let defaultNode = '';
  if(t==='boolean') defaultNode=false;
  else if(t==='integer') defaultNode=0;
  else if(t==='real') defaultNode=0.0;
  else if(t==='data') defaultNode={__type:'data',hex:''};
  else if(t==='date') defaultNode={__type:'date',value:new Date().toISOString()};
  else if(t==='dict') defaultNode={};
  else if(t==='array') defaultNode=[];
  // remove old value group(s) except key-name and type groups
  const allGroups = [...body.querySelectorAll('.field-group')];
  allGroups.slice(allGroups.length === 2 ? 1 : (allGroups.length >= 2 ? 1 : 0)).forEach(g=>{
    // only remove value group — identify by not containing #typeSelect
    if(!g.querySelector('#typeSelect') && !g.querySelector('#editKeyName')) g.remove();
  });
  const ve = document.createElement('div');
  ve.innerHTML = renderValueEditor(t, defaultNode);
  saveRow.parentNode.insertBefore(ve.firstElementChild, saveRow);
  if(t==='boolean') editBoolValue=false;
  // rebuild add panel
  if(hr) hr.remove();
  if(addPnl) addPnl.remove();
  if(t==='dict'||t==='array'){
    const hr2=document.createElement('hr');
    hr2.style.cssText='border:none;border-top:1px solid var(--border);margin:12px 0';
    body.appendChild(hr2);
    const ap=document.createElement('div');
    ap.innerHTML=renderAddPanel(t);
    body.appendChild(ap.firstElementChild);
  }
}

// ═══════════════════════════════════════════════
//  保存节点值
// ═══════════════════════════════════════════════
async function saveNodeValue(){
  if(!selectedPath || !currentFile) return;
  const type = editType;
  let value;
  if(type==='boolean') value=editBoolValue;
  else if(type==='dict'||type==='array') {
    // type conversion only
    value = type==='dict' ? {} : [];
  } else {
    const inp = document.getElementById('editValue');
    value = inp ? inp.value : '';
  }
  // rename key if needed
  const keyInp = document.getElementById('editKeyName');
  const parent = getParentNode(plistData, selectedPath);
  const isArrayChild = Array.isArray(parent);
  if(keyInp && !isArrayChild){
    const oldKey = selectedPath[selectedPath.length-1];
    const newKey = keyInp.value.trim();
    if(newKey && newKey !== oldKey){
      const r = await api('/api/plist/node/move', {method:'POST', body: JSON.stringify({
        path: currentFile,
        key_path: selectedPath.slice(0,-1),
        old_key: oldKey,
        new_key: newKey,
      })});
      const d = await r.json();
      if(d.error){ setEditMsg('err', d.error); return; }
      selectedPath = [...selectedPath.slice(0,-1), newKey];
    }
  }
  const r2 = await api('/api/plist/node/set', {method:'POST', body: JSON.stringify({
    path: currentFile,
    key_path: selectedPath,
    type: type,
    value: value,
  })});
  const d2 = await r2.json();
  if(d2.error){ setEditMsg('err', d2.error); return; }
  setEditMsg('ok', '已保存');
  setSaved(true);
  await reloadTree();
}

// ═══════════════════════════════════════════════
//  添加子节点
// ═══════════════════════════════════════════════
async function addChildNode(){
  if(!selectedPath || !currentFile) return;
  const pNode = getNodeByPath(plistData, selectedPath);
  const pType = getType(pNode);
  const activeTypeEl = document.querySelector('#addTypeSelect .type-opt.active');
  const newType = activeTypeEl ? activeTypeEl.textContent.toLowerCase() : 'string';
  // canonical type name
  const typeMap={string:'string',integer:'integer',real:'real',boolean:'boolean',data:'data',dict:'dict',array:'array'};
  const t = Object.keys(typeMap).find(k=>typeLabel(k).toLowerCase()===newType)||newType;
  let newKey = '', newValue = '';
  if(pType === 'dict'){
    const ki = document.getElementById('addKey');
    newKey = ki ? ki.value.trim() : '';
    if(!newKey){ setAddMsg('err','请输入键名'); return; }
  }
  if(t === 'boolean'){
    newValue = addBoolValue;
  } else {
    const vi = document.getElementById('addValue');
    newValue = vi ? vi.value : '';
  }
  const r = await api('/api/plist/node/add', {method:'POST', body:JSON.stringify({
    path: currentFile,
    key_path: selectedPath,
    new_key: newKey,
    type: t,
    value: newValue,
  })});
  const d = await r.json();
  if(d.error){ setAddMsg('err', d.error); return; }
  setAddMsg('ok', '已添加');
  setSaved(true);
  expandedPaths.add(pathKey(selectedPath));
  await reloadTree();
}

// ═══════════════════════════════════════════════
//  删除节点
// ═══════════════════════════════════════════════
async function deleteSelected(){
  if(!selectedPath || !currentFile || selectedPath.length===0) return;
  const keyName = selectedPath[selectedPath.length-1];
  if(!confirm('确认删除节点 "' + keyName + '"？此操作将立即写入磁盘。')) return;
  const r = await api('/api/plist/node/del', {method:'POST', body:JSON.stringify({
    path: currentFile,
    key_path: selectedPath,
  })});
  const d = await r.json();
  if(d.error){ setEditMsg('err', d.error); return; }
  const parentPath = selectedPath.slice(0,-1);
  selectedPath = null;
  setSaved(true);
  await reloadTree();
  // select parent
  if(parentPath.length >= 0){
    const el = document.querySelector('.tr[data-path="' + escAttr(pathKey(parentPath)) + '"]');
    if(el) selectRow(el);
  }
}

// ═══════════════════════════════════════════════
//  保存整个文件
// ═══════════════════════════════════════════════
async function saveFile(){
  if(!currentFile || !plistData) return;
  const r = await api('/api/plist/write', {method:'POST', body:JSON.stringify({path:currentFile, data:plistData})});
  const d = await r.json();
  if(d.error){ alert('保存失败: ' + d.error); return; }
  isDirty = false;
  setSaved(true);
}

// ═══════════════════════════════════════════════
//  重载树（不重置展开状态）
// ═══════════════════════════════════════════════
async function reloadTree(){
  if(!currentFile) return;
  const r = await api('/api/plist/read?path=' + encodeURIComponent(currentFile));
  const d = await r.json();
  if(d.error) return;
  plistData = d.data;
  renderTree();
  updateToolbar();
  setStatus(currentFile, countNodes(plistData) + ' 个节点');
  if(selectedPath) updateEditPanel();
}

// ═══════════════════════════════════════════════
//  展开/折叠全部
// ═══════════════════════════════════════════════
function expandAll(){
  expandAllNode(plistData, []);
  renderTree();
}
function expandAllNode(node, kp){
  const type = getType(node);
  if(type==='dict'||type==='array'){
    expandedPaths.add(pathKey(kp));
    if(Array.isArray(node)) node.forEach((v,i)=>expandAllNode(v,[...kp,i]));
    else Object.entries(node).forEach(([k,v])=>expandAllNode(v,[...kp,k]));
  }
}
function collapseAll(){
  expandedPaths.clear();
  expandedPaths.add('[]');
  renderTree();
}

// ═══════════════════════════════════════════════
//  上移/下移（仅 array 和 dict 中）
// ═══════════════════════════════════════════════
async function moveSelectedUp(){
  if(!selectedPath || selectedPath.length===0) return;
  const parent = getParentNode(plistData, selectedPath);
  const key = selectedPath[selectedPath.length-1];
  if(Array.isArray(parent)){
    const idx = parseInt(key);
    if(idx <= 0) return;
    await moveNode(selectedPath.slice(0,-1), idx, idx-1);
  } else {
    const keys = Object.keys(parent);
    const idx = keys.indexOf(String(key));
    if(idx <= 0) return;
    await moveNodeDict(selectedPath.slice(0,-1), String(key), keys[idx-1]);
  }
}
async function moveSelectedDown(){
  if(!selectedPath || selectedPath.length===0) return;
  const parent = getParentNode(plistData, selectedPath);
  const key = selectedPath[selectedPath.length-1];
  if(Array.isArray(parent)){
    const idx = parseInt(key);
    if(idx >= parent.length-1) return;
    await moveNode(selectedPath.slice(0,-1), idx, idx+1);
  } else {
    const keys = Object.keys(parent);
    const idx = keys.indexOf(String(key));
    if(idx >= keys.length-1) return;
    await moveNodeDict(selectedPath.slice(0,-1), String(key), keys[idx+1]);
  }
}
async function moveNode(parentPath, fromIdx, toIdx){
  const r = await api('/api/plist/node/move', {method:'POST', body:JSON.stringify({
    path:currentFile, key_path:parentPath, old_key:String(fromIdx), new_key:String(toIdx)
  })});
  const d = await r.json();
  if(d.error){ alert(d.error); return; }
  selectedPath = [...parentPath, toIdx];
  await reloadTree();
}
async function moveNodeDict(parentPath, oldKey, swapKey){
  // For dict: swap values
  const r = await api('/api/plist/node/move', {method:'POST', body:JSON.stringify({
    path:currentFile, key_path:parentPath, old_key:oldKey, new_key:swapKey+'__tmp__'+Date.now()
  })});
  // Note: dict in plist doesn't maintain order; show notice
  alert('注意：plist 的 dict 类型是无序的，上移/下移只影响显示顺序，保存后顺序可能不保留。');
}

// ═══════════════════════════════════════════════
//  搜索
// ═══════════════════════════════════════════════
let searchTimer=null;
function doSearch(q){
  clearTimeout(searchTimer);
  searchTimer=setTimeout(()=>{
    if(!q.trim()){ searchMatches=[]; searchIdx=0; document.getElementById('searchCount').textContent=''; renderTree(); return; }
    searchMatches=[];
    collectSearchMatches(plistData, [], q.toLowerCase());
    searchIdx=0;
    document.getElementById('searchCount').textContent = searchMatches.length ? (searchIdx+1)+'/'+searchMatches.length : '无结果';
    renderTree();
    scrollToMatch();
  }, 250);
}
function collectSearchMatches(node, kp, q){
  if(kp.length>0){
    const key=String(kp[kp.length-1]);
    if(key.toLowerCase().includes(q)) searchMatches.push([...kp]);
  }
  const type=getType(node);
  if(type==='dict') Object.entries(node).forEach(([k,v])=>collectSearchMatches(v,[...kp,k],q));
  else if(type==='array') node.forEach((v,i)=>collectSearchMatches(v,[...kp,i],q));
}
function searchNav(e){
  if(e.key==='Enter'){
    e.shiftKey ? searchIdx=Math.max(0,searchIdx-1) : searchIdx=Math.min(searchMatches.length-1,searchIdx+1);
    document.getElementById('searchCount').textContent=(searchIdx+1)+'/'+searchMatches.length;
    scrollToMatch();
  }
}
function scrollToMatch(){
  if(!searchMatches.length) return;
  const kp=searchMatches[searchIdx];
  // expand ancestors
  for(let i=1;i<=kp.length;i++) expandedPaths.add(pathKey(kp.slice(0,i-1)));
  renderTree();
  const el=document.querySelector('.tr[data-path="'+escAttr(pathKey(kp))+'"]');
  if(el){ el.scrollIntoView({block:'center'}); selectRow(el); }
}
function applySearchHighlight(){
  if(!searchMatches.length) return;
  const q=document.getElementById('searchInput').value.toLowerCase();
  document.querySelectorAll('[data-search-target]').forEach(el=>{
    const txt=el.textContent;
    if(txt.toLowerCase().includes(q)){
      const idx=txt.toLowerCase().indexOf(q);
      el.innerHTML=escHtml(txt.slice(0,idx))+'<span class="search-highlight">'+escHtml(txt.slice(idx,idx+q.length))+'</span>'+escHtml(txt.slice(idx+q.length));
    }
  });
}

// ═══════════════════════════════════════════════
//  右键菜单
// ═══════════════════════════════════════════════
function showCtx(e, pkStr){
  e.preventDefault();
  ctxTargetPath = JSON.parse(pkStr);
  // also select the row
  const el=document.querySelector('.tr[data-path="'+escAttr(pkStr)+'"]');
  if(el) selectRow(el);
  const menu=document.getElementById('ctxMenu');
  menu.style.display='block';
  menu.style.left=Math.min(e.clientX, window.innerWidth-170)+'px';
  menu.style.top=Math.min(e.clientY, window.innerHeight-180)+'px';
}
document.addEventListener('click', ()=>{ document.getElementById('ctxMenu').style.display='none'; });

async function ctxAction(act){
  document.getElementById('ctxMenu').style.display='none';
  if(!ctxTargetPath) return;
  if(act==='add'){ selectedPath=ctxTargetPath; addNodeToSelected(); }
  else if(act==='addSibling'){
    if(ctxTargetPath.length===0) return;
    selectedPath=ctxTargetPath.slice(0,-1);
    addNodeToSelected();
  }
  else if(act==='up'){ selectedPath=ctxTargetPath; moveSelectedUp(); }
  else if(act==='down'){ selectedPath=ctxTargetPath; moveSelectedDown(); }
  else if(act==='del'){ selectedPath=ctxTargetPath; deleteSelected(); }
  else if(act==='copy'){
    const path=ctxTargetPath.join(' › ');
    navigator.clipboard.writeText(path).catch(()=>alert('路径: '+path));
  }
  else if(act==='expand'){
    expandAllNode(getNodeByPath(plistData,ctxTargetPath), ctxTargetPath);
    renderTree();
  }
  else if(act==='collapse'){
    for(const ep of [...expandedPaths]){
      const p=pathKey(ctxTargetPath);
      if(ep.startsWith(p.slice(0,-1)) && ep!=='[]') expandedPaths.delete(ep);
    }
    renderTree();
  }
}

function addNodeToSelected(){
  if(!selectedPath) return;
  const node=getNodeByPath(plistData,selectedPath);
  const type=getType(node);
  if(type!=='dict'&&type!=='array'){ alert('请选择一个 Dict 或 Array 节点'); return; }
  // expand and update panel
  expandedPaths.add(pathKey(selectedPath));
  renderTree();
  // re-select to refresh panel
  const el=document.querySelector('.tr[data-path="'+escAttr(pathKey(selectedPath))+'"]');
  if(el) selectRow(el);
  // scroll to add panel
  const ap=document.getElementById('editBody').querySelector('.add-panel');
  if(ap) ap.scrollIntoView({behavior:'smooth'});
}

// ═══════════════════════════════════════════════
//  拖拽分割线
// ═══════════════════════════════════════════════
(()=>{
  const handle=document.getElementById('resizeHandle');
  const treePanel=document.getElementById('treePanel');
  let dragging=false, startX=0, startW=0;
  handle.addEventListener('mousedown',e=>{
    dragging=true; startX=e.clientX; startW=treePanel.offsetWidth;
    handle.classList.add('dragging');
    document.body.style.cursor='col-resize';
    document.body.style.userSelect='none';
  });
  document.addEventListener('mousemove',e=>{
    if(!dragging) return;
    const newW=Math.max(220, Math.min(window.innerWidth*0.75, startW+(e.clientX-startX)));
    treePanel.style.width=newW+'px';
  });
  document.addEventListener('mouseup',()=>{
    if(!dragging) return;
    dragging=false;
    handle.classList.remove('dragging');
    document.body.style.cursor='';
    document.body.style.userSelect='';
  });
})();

// ═══════════════════════════════════════════════
//  工具栏状态
// ═══════════════════════════════════════════════
function updateToolbar(){
  const hasSel = selectedPath !== null;
  document.getElementById('btnSave').disabled = !currentFile;
  document.getElementById('btnAdd').disabled = !hasSel || !currentFile;
  document.getElementById('btnDel').disabled = !hasSel || !currentFile || selectedPath.length===0;
  document.getElementById('btnUp').disabled = !hasSel || !currentFile || selectedPath.length===0;
  document.getElementById('btnDown').disabled = !hasSel || !currentFile || selectedPath.length===0;
}

// ═══════════════════════════════════════════════
//  状态栏 & 消息
// ═══════════════════════════════════════════════
function setStatus(path, count){
  document.getElementById('sbPath').textContent = path || '未打开文件';
  document.getElementById('sbCount').textContent = count || '';
}
function setSaved(saved){
  const el=document.getElementById('sbSaved');
  el.textContent = saved ? '已保存' : '';
  el.className = saved ? 'sb-saved' : '';
}
function setEditMsg(type, msg){
  const el=document.getElementById('editMsg');
  if(!el) return;
  el.className='msg '+(type==='ok'?'ok':'err');
  el.textContent=msg;
  setTimeout(()=>{ el.textContent=''; el.className='msg'; }, 3000);
}
function setAddMsg(type, msg){
  const el=document.getElementById('addMsg');
  if(!el) return;
  el.className='msg '+(type==='ok'?'ok':'err');
  el.textContent=msg;
  setTimeout(()=>{ el.textContent=''; el.className='msg'; }, 3000);
}

// ═══════════════════════════════════════════════
//  初始化
// ═══════════════════════════════════════════════
(async()=>{
  await initToken();
  await refreshFileList();
  // auto-load first plist (config.plist preferred)
  const sel=document.getElementById('fileSelect');
  let autoVal='';
  for(let i=1;i<sel.options.length;i++){
    if(sel.options[i].text.includes('config.plist')){ autoVal=sel.options[i].value; break; }
  }
  if(!autoVal && sel.options.length>1) autoVal=sel.options[1].value;
  if(autoVal){ sel.value=autoVal; await loadSelectedFile(); }
  updateToolbar();
})();
// ── 选择框增强：包成可控下拉，原生 select 仍是唯一数据/事件源 ──
(()=>{
  const escapeHtml=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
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
</script>
</body>
</html>
"""
