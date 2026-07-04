# efi_editor_page.py — EFI plist 编辑器独立页面（类 OCAT 风格）

EDITOR_PAGE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>🍎 EFI Plist Editor — Hackintosh EFI Configurator</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
:root{
  --bg:#1e1e1e;--bg2:#252526;--bg3:#2d2d30;--bg4:#3c3c3c;--bg5:#1a1a1a;
  --border:#3c3c3c;--border2:#4a4a4a;
  --text:#cccccc;--text2:#9d9d9d;--text3:#6d9eeb;--text4:#888;--text5:#bbb;
  --accent:#0098ff;--accent2:#007acc;
  --sel-bg:#04395e;--sel-border:#007fd4;
  --tree-indent:16px;
  /* type colors */
  --tc-string:#ce9178;--tc-int:#b5cea8;--tc-real:#b5cea8;--tc-bool:#569cd6;
  --tc-data:#4ec9b0;--tc-date:#c586c0;--tc-key:#9cdcfe;--tc-dict:#e8c47f;
  --tc-array:#e8c47f;
  --tb-bg:#333;--tb-btn:#444;--tb-hover:#555;
  --sb-bg:#252526;
  --row-hover:#2a2d2e;
}
[data-theme="light"]{
  --bg:#f3f3f3;--bg2:#ffffff;--bg3:#ececec;--bg4:#e0e0e0;--bg5:#f8f8f8;
  --border:#d0d0d0;--border2:#c0c0c0;
  --text:#1e1e1e;--text2:#616161;--text3:#0070c1;--text4:#aaa;--text5:#555;
  --accent:#005fb8;--accent2:#0066cc;
  --sel-bg:#cce4f7;--sel-border:#005fb8;
  --tc-string:#a31515;--tc-int:#098658;--tc-real:#098658;--tc-bool:#0000ff;
  --tc-data:#267f99;--tc-date:#811f3f;--tc-key:#001080;--tc-dict:#7d4f00;
  --tc-array:#7d4f00;
  --tb-bg:#e8e8e8;--tb-btn:#d4d4d4;--tb-hover:#c8c8c8;
  --sb-bg:#f3f3f3;
  --row-hover:#e8f0fc;
}
body{font-family:'Segoe UI',system-ui,sans-serif;background:var(--bg);color:var(--text);height:100vh;display:flex;flex-direction:column;overflow:hidden;font-size:13px}
/* ── 顶栏 ── */
.topbar{background:var(--bg2);border-bottom:1px solid var(--border);display:flex;align-items:center;gap:0;padding:0;height:36px;flex-shrink:0}
.topbar-title{padding:0 16px;font-size:.85rem;font-weight:600;color:var(--text);white-space:nowrap;border-right:1px solid var(--border)}
.topbar-back{padding:0 12px;height:100%;display:flex;align-items:center;gap:5px;color:var(--text2);font-size:.8rem;cursor:pointer;border:none;background:none;transition:.15s}
.topbar-back:hover{background:var(--bg3);color:var(--text)}
.topbar-sep{width:1px;height:100%;background:var(--border);flex-shrink:0}
/* ── 工具栏 ── */
.toolbar{background:var(--tb-bg);border-bottom:1px solid var(--border);display:flex;align-items:center;gap:2px;padding:3px 8px;flex-shrink:0;height:34px}
.tb-btn{display:inline-flex;align-items:center;gap:4px;padding:3px 9px;border:1px solid transparent;border-radius:3px;cursor:pointer;font-size:.75rem;background:var(--tb-btn);color:var(--text);transition:.1s}
.tb-btn:hover{background:var(--tb-hover);border-color:var(--border2)}
.tb-btn:disabled{opacity:.4;cursor:not-allowed}
.tb-btn.danger{color:#f48}
.tb-btn.danger:hover{background:#400;border-color:#600}
.tb-sep{width:1px;height:20px;background:var(--border);margin:0 4px}
.tb-spacer{flex:1}
.file-selector{display:flex;align-items:center;gap:6px;font-size:.75rem;color:var(--text2)}
.file-selector select{background:var(--bg3);border:1px solid var(--border2);color:var(--text);border-radius:3px;padding:2px 6px;font-size:.75rem;max-width:300px}
.file-selector select:focus{outline:none;border-color:var(--accent)}
/* ── 主体布局 ── */
.main-layout{display:flex;flex:1;overflow:hidden}
/* ── 树面板 ── */
.tree-panel{width:55%;min-width:300px;border-right:1px solid var(--border);display:flex;flex-direction:column;overflow:hidden;background:var(--bg5)}
.tree-header{background:var(--bg2);border-bottom:1px solid var(--border);padding:4px 10px;display:flex;gap:0;font-size:.72rem;font-weight:600;color:var(--text2);flex-shrink:0}
.tree-header .col-name{flex:1;padding:2px 4px}
.tree-header .col-type{width:90px;padding:2px 4px;text-align:left}
.tree-header .col-value{width:200px;padding:2px 4px;min-width:0}
.tree-scroll{flex:1;overflow:auto}
.tree-body{min-width:max-content}
/* ── 树行 ── */
.tr{display:flex;align-items:center;min-height:22px;cursor:pointer;border-bottom:1px solid transparent;user-select:none;transition:background .08s}
.tr:hover{background:var(--row-hover)}
.tr.selected{background:var(--sel-bg);border-bottom:1px solid var(--sel-border)}
.tr .col-name{flex:1;display:flex;align-items:center;padding:2px 4px 2px 0;min-width:200px;white-space:nowrap;overflow:hidden}
.tr .col-type{width:90px;padding:2px 4px;font-size:.72rem;white-space:nowrap}
.tr .col-value{width:200px;padding:2px 4px;font-size:.75rem;color:var(--text5);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.indent{display:inline-block;flex-shrink:0}
.toggle{width:16px;height:16px;display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;font-size:.65rem;color:var(--text4);margin-right:2px;cursor:pointer;transition:transform .12s}
.toggle.open{transform:rotate(90deg)}
.toggle.leaf{opacity:0;pointer-events:none}
.key-name{color:var(--tc-key);font-size:.8rem;font-weight:500}
.key-idx{color:var(--text4);font-size:.75rem;font-style:italic}
.key-root{color:var(--text);font-size:.8rem;font-weight:700}
/* type badges */
.type-badge{font-size:.65rem;padding:1px 5px;border-radius:3px;font-weight:600;opacity:.9}
.t-string{background:#3a1c10;color:var(--tc-string)}
.t-integer{background:#1a2a15;color:var(--tc-int)}
.t-real{background:#1a2a15;color:var(--tc-real)}
.t-boolean{background:#0f1e38;color:var(--tc-bool)}
.t-data{background:#0d2622;color:var(--tc-data)}
.t-date{background:#2a1a2a;color:var(--tc-date)}
.t-dict{background:#2c2310;color:var(--tc-dict)}
.t-array{background:#2c2310;color:var(--tc-array)}
[data-theme="light"] .t-string{background:#fdf0ee;color:var(--tc-string)}
[data-theme="light"] .t-integer{background:#eef5ec;color:var(--tc-int)}
[data-theme="light"] .t-real{background:#eef5ec;color:var(--tc-real)}
[data-theme="light"] .t-boolean{background:#eef3fc;color:var(--tc-bool)}
[data-theme="light"] .t-data{background:#e8f5f5;color:var(--tc-data)}
[data-theme="light"] .t-date{background:#f5eef5;color:var(--tc-date)}
[data-theme="light"] .t-dict{background:#fdf5e0;color:var(--tc-dict)}
[data-theme="light"] .t-array{background:#fdf5e0;color:var(--tc-array)}
/* bool value color */
.v-true{color:#4fc3f7}
.v-false{color:#ef9a9a}
/* ── 编辑面板 ── */
.edit-panel{flex:1;display:flex;flex-direction:column;overflow:hidden;background:var(--bg2)}
.edit-header{background:var(--bg3);border-bottom:1px solid var(--border);padding:6px 14px;font-size:.75rem;color:var(--text2);flex-shrink:0;display:flex;align-items:center;gap:8px}
.edit-header .breadcrumb{color:var(--text3);font-family:monospace;font-size:.75rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.edit-body{flex:1;overflow-y:auto;padding:14px}
.edit-body.no-sel{display:flex;align-items:center;justify-content:center;color:var(--text4);font-size:.85rem;flex-direction:column;gap:8px}
.field-group{margin-bottom:14px}
.field-label{font-size:.72rem;color:var(--text2);margin-bottom:4px;font-weight:600;text-transform:uppercase;letter-spacing:.06em}
.field-input{width:100%;background:var(--bg);border:1px solid var(--border);color:var(--text);border-radius:4px;padding:7px 10px;font-size:.84rem;font-family:monospace;transition:border-color .15s}
.field-input:focus{outline:none;border-color:var(--accent)}
textarea.field-input{resize:vertical;min-height:80px}
.type-select{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:14px}
.type-opt{padding:3px 10px;border:1px solid var(--border);border-radius:3px;cursor:pointer;font-size:.73rem;background:var(--bg3);color:var(--text2);transition:.1s}
.type-opt:hover{background:var(--bg4)}
.type-opt.active{background:var(--accent);color:#fff;border-color:var(--accent)}
.save-row{display:flex;gap:8px;align-items:center;padding-top:8px;border-top:1px solid var(--border)}
.save-btn{padding:5px 16px;border:none;border-radius:4px;cursor:pointer;font-size:.8rem;font-weight:600;background:var(--accent);color:#fff;transition:.15s}
.save-btn:hover{background:var(--accent2)}
.save-btn:disabled{opacity:.4;cursor:not-allowed}
.del-btn{padding:5px 12px;border:1px solid #f44;border-radius:4px;cursor:pointer;font-size:.8rem;font-weight:600;background:transparent;color:#f44;transition:.15s}
.del-btn:hover{background:#400;border-color:#f66}
.msg{font-size:.78rem;padding:4px 8px;border-radius:3px;transition:.3s}
.msg.ok{background:#1a3a1a;color:#6f6}
.msg.err{background:#3a1a1a;color:#f66}
[data-theme="light"] .msg.ok{background:#e6f4ea;color:#1e6b3a}
[data-theme="light"] .msg.err{background:#fce8e6;color:#c5221f}
/* ── bool toggle ── */
.bool-toggle{display:flex;gap:8px}
.bool-opt{padding:4px 14px;border:1px solid var(--border);border-radius:4px;cursor:pointer;font-size:.82rem;background:var(--bg3);color:var(--text2);transition:.1s}
.bool-opt:hover{background:var(--bg4)}
.bool-opt.active-true{background:#0d3a5a;color:#4fc3f7;border-color:#4fc3f7}
.bool-opt.active-false{background:#3a0d0d;color:#ef9a9a;border-color:#ef9a9a}
[data-theme="light"] .bool-opt.active-true{background:#e3f2fd;color:#1565c0;border-color:#1565c0}
[data-theme="light"] .bool-opt.active-false{background:#ffebee;color:#c62828;border-color:#c62828}
/* ── 状态栏 ── */
.statusbar{background:var(--bg2);border-top:1px solid var(--border);padding:3px 12px;font-size:.72rem;color:var(--text2);display:flex;gap:12px;flex-shrink:0;height:22px;align-items:center}
.statusbar .sb-path{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.statusbar .sb-count{white-space:nowrap}
.statusbar .sb-saved{color:#6f6}
[data-theme="light"] .statusbar .sb-saved{color:#1e6b3a}
/* ── add node panel ── */
.add-panel{border:1px solid var(--border);border-radius:6px;padding:12px;background:var(--bg3);margin-bottom:14px}
.add-panel h4{font-size:.78rem;color:var(--text3);margin-bottom:10px;font-weight:600}
/* ── 搜索 ── */
.search-bar{display:flex;align-items:center;gap:6px;padding:4px 8px;background:var(--bg3);border-bottom:1px solid var(--border)}
.search-bar input{background:var(--bg);border:1px solid var(--border2);color:var(--text);border-radius:3px;padding:3px 8px;font-size:.78rem;width:200px}
.search-bar input:focus{outline:none;border-color:var(--accent)}
.search-highlight{background:#ff0;color:#000;border-radius:2px}
[data-theme="light"] .search-highlight{background:#ffef00}
/* ── 展开/折叠 badge ── */
.count-badge{font-size:.65rem;color:var(--text4);margin-left:4px}
/* ── 右键菜单 ── */
.ctx-menu{position:fixed;background:var(--bg2);border:1px solid var(--border2);border-radius:5px;box-shadow:0 4px 16px rgba(0,0,0,.4);z-index:9999;min-width:160px;padding:3px 0;display:none}
.ctx-item{padding:5px 16px;font-size:.8rem;cursor:pointer;color:var(--text);transition:.1s}
.ctx-item:hover{background:var(--accent);color:#fff}
.ctx-sep{height:1px;background:var(--border);margin:3px 0}
.ctx-item.danger{color:#f48}
.ctx-item.danger:hover{background:#600}
/* scrollbar */
::-webkit-scrollbar{width:8px;height:8px}
::-webkit-scrollbar-track{background:var(--bg)}
::-webkit-scrollbar-thumb{background:var(--border2);border-radius:4px}
::-webkit-scrollbar-thumb:hover{background:var(--text4)}
/* resize handle */
.resize-handle{width:4px;background:transparent;cursor:col-resize;flex-shrink:0;transition:background .15s}
.resize-handle:hover,.resize-handle.dragging{background:var(--accent)}
</style>
</head>
<body>
<!-- 顶栏 -->
<div class="topbar">
  <button class="topbar-back" onclick="goHome()">← 返回主界面</button>
  <div class="topbar-sep"></div>
  <div class="topbar-title">🍎 EFI Plist Editor</div>
  <div style="flex:1"></div>
  <button class="topbar-back" onclick="toggleTheme()" title="切换主题">🌓</button>
</div>
<!-- 工具栏 -->
<div class="toolbar">
  <!-- 文件选择 -->
  <div class="file-selector">
    <span>文件：</span>
    <select id="fileSelect" onchange="loadSelectedFile()">
      <option value="">— 选择 plist 文件 —</option>
    </select>
    <button class="tb-btn" onclick="refreshFileList()" title="刷新文件列表">🔄</button>
  </div>
  <!-- 外部文件夹 -->
  <div style="display:flex;align-items:center;gap:3px;margin-left:8px">
    <input id="extDirInput" type="text" placeholder="📂 外部文件夹路径..."
      style="background:var(--bg);border:1px solid var(--border2);color:var(--text);border-radius:3px;padding:3px 8px;font-size:.75rem;width:220px"
      onkeydown="if(event.key==='Enter')openExtDir()">
    <button class="tb-btn" onclick="openExtDir()" title="打开外部文件夹">打开</button>
    <button class="tb-btn" onclick="resetToLocal()" title="返回项目目录">🏠</button>
  </div>
  <div class="tb-sep"></div>
  <button class="tb-btn" onclick="saveFile()" id="btnSave" disabled>💾 保存</button>
  <button class="tb-btn" onclick="expandAll()">⬇ 全部展开</button>
  <button class="tb-btn" onclick="collapseAll()">⬆ 全部折叠</button>
  <div class="tb-sep"></div>
  <button class="tb-btn" onclick="addNodeToSelected()" id="btnAdd" disabled>➕ 添加子项</button>
  <button class="tb-btn danger" onclick="deleteSelected()" id="btnDel" disabled>🗑 删除</button>
  <div class="tb-sep"></div>
  <button class="tb-btn" onclick="moveSelectedUp()" id="btnUp" disabled>↑ 上移</button>
  <button class="tb-btn" onclick="moveSelectedDown()" id="btnDown" disabled>↓ 下移</button>
  <div class="tb-spacer"></div>
  <!-- 搜索 -->
  <div style="display:flex;align-items:center;gap:5px">
    <input id="searchInput" type="text" placeholder="🔍 搜索键名..." style="background:var(--bg);border:1px solid var(--border2);color:var(--text);border-radius:3px;padding:3px 8px;font-size:.78rem;width:170px" oninput="doSearch(this.value)" onkeydown="searchNav(event)">
    <span id="searchCount" style="font-size:.72rem;color:var(--text4)"></span>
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
      <div>📌</div>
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
  <div class="ctx-item" onclick="ctxAction('add')">➕ 添加子项</div>
  <div class="ctx-item" onclick="ctxAction('addSibling')">📄 添加同级项</div>
  <div class="ctx-sep"></div>
  <div class="ctx-item" onclick="ctxAction('up')">↑ 上移</div>
  <div class="ctx-item" onclick="ctxAction('down')">↓ 下移</div>
  <div class="ctx-sep"></div>
  <div class="ctx-item" onclick="ctxAction('copy')">📋 复制键路径</div>
  <div class="ctx-item" onclick="ctxAction('expand')">⬇ 展开全部子项</div>
  <div class="ctx-item" onclick="ctxAction('collapse')">⬆ 折叠全部子项</div>
  <div class="ctx-sep"></div>
  <div class="ctx-item danger" onclick="ctxAction('del')">🗑 删除</div>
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
  document.getElementById('editBody').innerHTML = '<div>📌</div><div>从左侧树中选择一个节点</div>';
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
    html += '<button class="del-btn" onclick="deleteSelected()">🗑 删除</button>';
  }
  html += '<button class="save-btn" id="panelSaveBtn" onclick="saveNodeValue()">✓ 应用</button>';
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
    '<h4>➕ 添加子项</h4>' +
    (!isArr ? '<div class="field-group"><div class="field-label">键名</div><input class="field-input" id="addKey" placeholder="新键名" style="margin-bottom:6px"></div>' : '') +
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
  el.textContent = saved ? '✓ 已保存' : '';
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
</script>
</body>
</html>
"""
