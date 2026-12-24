#!/usr/bin/env node
/*
 * ui_audit.cjs — 把页面真的渲染出来，量一遍，再截图。
 *
 * 用法:
 *   node ui_audit.cjs <url 或 本地 html 路径> [选项]
 *
 * 选项:
 *   --widths 375,768,1440   要截图 / 检查的视口宽度（默认这三档）
 *   --out <目录>            截图和 audit.json 的输出目录（默认 ./ui-audit）
 *   --selector <css>        只审查某个容器内部（默认 body）
 *   --ignore <css>          跳过这些元素及其内部（插画、产品示意图、图表）。它们不是界面，
 *                           不受界面刻度约束。页面里带 data-audit-ignore 的元素自动跳过
 *   --dark                  再跑一遍暗色：模拟 prefers-color-scheme: dark，并给 <html> 加
 *                           class="dark" 和 data-theme="dark"（三种常见切换方式都覆盖）
 *   --wait <毫秒>           页面加载后多等一会儿（默认 300）
 *   --no-focus              跳过 Tab 键焦点检查
 *   --strict                有 ✗ 时退出码为 1（给 CI 用）
 *
 * 依赖: playwright（或 playwright-core / @playwright/test）。
 * 它量的是「计算后的样式」，所以 Tailwind、CSS-in-JS、组件库都一样能查。
 *
 * 报告里三种记号:
 *   ✗ 该修   —— 有客观标准（WCAG 对比度、点击区域、横向溢出、无焦点样式）
 *   ! 去看看 —— 多半是没有用统一的尺度（间距不在网格上、字号太多…），看截图判断
 *   ✓ 没问题
 */
'use strict';

const fs = require('fs');
const path = require('path');
const { createRequire } = require('module');
const { pathToFileURL } = require('url');

function loadPlaywright() {
  const bases = [path.join(process.cwd(), 'noop.js'), __filename];
  const names = ['playwright', 'playwright-core', '@playwright/test'];
  for (const base of bases) {
    const req = createRequire(base);
    for (const name of names) {
      try {
        const mod = req(name);
        if (mod && mod.chromium) return mod;
      } catch (_) { /* try next */ }
    }
  }
  console.error(
    '找不到 playwright。在项目里装一个即可:\n' +
    '  npm i -D playwright && npx playwright install chromium\n' +
    '装不了的话，跳过这个脚本，改为手动截图并按 SKILL.md 的清单自查。'
  );
  process.exit(2);
}

function parseArgs(argv) {
  const opts = {
    target: null, widths: [375, 768, 1440], out: 'ui-audit', selector: null,
    dark: false, wait: 300, focus: true, strict: false, ignore: null,
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--widths') opts.widths = argv[++i].split(',').map(Number).filter(Boolean);
    else if (a === '--out') opts.out = argv[++i];
    else if (a === '--selector') opts.selector = argv[++i];
    else if (a === '--ignore') opts.ignore = argv[++i];
    else if (a === '--dark') opts.dark = true;
    else if (a === '--wait') opts.wait = Number(argv[++i]) || 0;
    else if (a === '--no-focus') opts.focus = false;
    else if (a === '--strict') opts.strict = true;
    else if (a === '-h' || a === '--help') opts.help = true;
    else if (!opts.target) opts.target = a;
  }
  return opts;
}

/* ------------------------------------------------------------------ */
/* 在页面里执行：收集计算后的样式                                      */
/* ------------------------------------------------------------------ */
function collectInPage(args) {
  const scopeSel = args && args.selector;
  const ignoreSel = ['[data-audit-ignore]', args && args.ignore].filter(Boolean).join(',');
  const root = (scopeSel && document.querySelector(scopeSel)) || document.body;
  const vw = window.innerWidth;
  const SKIP = new Set(['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'OPTION', 'OPTGROUP',
    'BR', 'WBR', 'HEAD', 'META', 'LINK', 'TITLE', 'SOURCE', 'TRACK']);

  // 任何颜色写法（rgb / oklch / color()）都交给 canvas 解析成 RGBA
  const cv = document.createElement('canvas');
  cv.width = cv.height = 1;
  const ctx = cv.getContext('2d', { willReadFrequently: true });
  const colorCache = new Map();
  function rgba(str) {
    if (colorCache.has(str)) return colorCache.get(str);
    let out = [0, 0, 0, 0];
    const m = /^rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)(?:,\s*([\d.]+))?\)$/.exec(str);
    if (m) out = [+m[1], +m[2], +m[3], m[4] === undefined ? 1 : +m[4]];
    else {
      ctx.clearRect(0, 0, 1, 1);
      ctx.fillStyle = '#000';
      ctx.fillStyle = str;
      ctx.fillRect(0, 0, 1, 1);
      const d = ctx.getImageData(0, 0, 1, 1).data;
      out = [d[0], d[1], d[2], d[3] / 255];
    }
    colorCache.set(str, out);
    return out;
  }
  const hex = (c) => '#' + c.slice(0, 3).map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');
  const over = (top, bottom) => {
    const a = top[3];
    return [0, 1, 2].map((i) => top[i] * a + bottom[i] * (1 - a)).concat(1);
  };
  const lum = (c) => {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
  };
  const contrast = (a, b) => {
    const l1 = lum(a), l2 = lum(b);
    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  };
  function hsl(c) {
    const r = c[0] / 255, g = c[1] / 255, b = c[2] / 255;
    const max = Math.max(r, g, b), min = Math.min(r, g, b), l = (max + min) / 2;
    if (max === min) return [0, 0, l];
    const d = max - min;
    const s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
    let h = max === r ? (g - b) / d + (g < b ? 6 : 0) : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
    return [h * 60, s, l];
  }

  const darkCanvas = matchMedia('(prefers-color-scheme: dark)').matches &&
    /dark/.test(getComputedStyle(document.documentElement).colorScheme || '');
  const pageBase = darkCanvas ? [18, 18, 18, 1] : [255, 255, 255, 1];

  // 元素背后真正的底色：一路往上叠半透明层，碰到图片 / 渐变就放弃（没法算）
  function backdrop(el) {
    const layers = [];
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.backgroundImage !== 'none') return null;
      if (n !== el && cs.backdropFilter && cs.backdropFilter !== 'none') return null;
      const c = rgba(cs.backgroundColor);
      if (c[3] > 0) { layers.push(c); if (c[3] >= 0.999) break; }
    }
    let base = pageBase;
    for (let i = layers.length - 1; i >= 0; i--) base = over(layers[i], base);
    return base;
  }
  function cumOpacity(el) {
    let o = 1;
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) o *= parseFloat(getComputedStyle(n).opacity || '1');
    return o;
  }
  function label(el) {
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#' + el.id;
    else if (typeof el.className === 'string' && el.className.trim()) {
      s += '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.');
    }
    const t = (el.innerText || el.getAttribute('aria-label') || el.getAttribute('placeholder') || '').trim().replace(/\s+/g, ' ');
    if (t) s += ' “' + (t.length > 22 ? t.slice(0, 22) + '…' : t) + '”';
    return s;
  }
  const px = (v) => { const n = parseFloat(v); return isNaN(n) ? 0 : n; };
  const bump = (map, key, el) => {
    let e = map.get(key);
    if (!e) { e = { n: 0, eg: [] }; map.set(key, e); }
    e.n++;
    if (el && e.eg.length < 2) e.eg.push(label(el));
  };
  const dump = (map) => [...map.entries()].map(([k, v]) => ({ v: k, n: v.n, eg: v.eg }));

  const fontSizes = new Map(), fontWeights = new Map(), families = new Map();
  const spacing = new Map(), radii = new Map(), shadows = new Map();
  const textColors = new Map(), bgColors = new Map(), borderColors = new Map();
  const durations = new Map();
  const lowContrast = [], smallTargets = [], spacedTargets = [], touchTargets = [], tightLeading = [], longLines = [];
  const targets = [];
  const leftEdges = new Map();
  const btnHeights = new Map(), inputHeights = new Map();
  let contrastChecked = 0, contrastSkipped = 0, transitionAll = 0, ignoredCount = 0, maxFont = 0;

  const els = [root, ...root.querySelectorAll('*')];
  for (const el of els) {
    if (SKIP.has(el.tagName)) continue;
    if (el.closest(ignoreSel)) { ignoredCount++; continue; }
    const inSvg = el.namespaceURI === 'http://www.w3.org/2000/svg';
    if (inSvg && el.tagName.toLowerCase() !== 'svg') continue;
    if (el.checkVisibility && !el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true })) continue;
    const r = el.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) continue;
    const cs = getComputedStyle(el);

    // ---- 间距 ----
    if (!inSvg) {
      const sides = [
        ['padding-top', cs.paddingTop], ['padding-right', cs.paddingRight],
        ['padding-bottom', cs.paddingBottom], ['padding-left', cs.paddingLeft],
        ['margin-top', cs.marginTop], ['margin-bottom', cs.marginBottom],
      ];
      // 水平 margin 常常是 auto 居中算出来的大数 / 小数，只收小的整数
      for (const [name, v] of [['margin-left', cs.marginLeft], ['margin-right', cs.marginRight]]) {
        const n = px(v);
        if (n > 0 && n <= 96 && Number.isInteger(n)) sides.push([name, v]);
      }
      if (/flex|grid/.test(cs.display)) {
        if (cs.rowGap !== 'normal') sides.push(['row-gap', cs.rowGap]);
        if (cs.columnGap !== 'normal') sides.push(['column-gap', cs.columnGap]);
      }
      for (const [name, v] of sides) {
        const n = Math.round(px(v) * 100) / 100;
        if (n > 0) {
          let e = spacing.get(n);
          if (!e) { e = { n: 0, eg: [] }; spacing.set(n, e); }
          e.n++;
          if (e.eg.length < 2) e.eg.push(name + ' @ ' + label(el));
        }
      }
    }

    // ---- 圆角 / 阴影 / 边框色 / 背景色 ----
    const bg = rgba(cs.backgroundColor);
    const hasBorder = px(cs.borderTopWidth) > 0 && cs.borderTopStyle !== 'none';
    const hasShadow = cs.boxShadow && cs.boxShadow !== 'none';
    if (bg[3] > 0.02) bump(bgColors, hex(over(bg, backdrop(el.parentElement || el) || pageBase)), el);
    if (hasBorder) {
      const bc = rgba(cs.borderTopColor);
      if (bc[3] > 0.02) bump(borderColors, hex(over(bc, backdrop(el) || pageBase)), el);
    }
    if (hasShadow) bump(shadows, cs.boxShadow, el);
    if (bg[3] > 0.02 || hasBorder || hasShadow || cs.overflow !== 'visible') {
      const raw = cs.borderTopLeftRadius;
      const rad = raw.includes('%') ? (parseFloat(raw) >= 50 ? Infinity : px(raw) / 100 * Math.min(r.width, r.height)) : px(raw);
      if (rad > 0) {
        const key = rad >= Math.min(r.width, r.height) / 2 - 0.5 ? 'pill' : String(Math.round(rad * 10) / 10);
        bump(radii, key, el);
      }
    }

    // ---- 动效 ----
    if (cs.transitionDuration && cs.transitionDuration !== '0s') {
      for (const d of cs.transitionDuration.split(',')) {
        const ms = d.trim().endsWith('ms') ? parseFloat(d) : parseFloat(d) * 1000;
        if (ms > 0) bump(durations, Math.round(ms), el);
      }
      if (/(^|,\s*)all(\s|,|$)/.test(cs.transitionProperty)) transitionAll++;
    }

    // ---- 控件高度 ----
    const tag = el.tagName;
    const role = el.getAttribute('role');
    const type = (el.getAttribute('type') || '').toLowerCase();
    const isButton = tag === 'BUTTON' || role === 'button' || (tag === 'INPUT' && /^(button|submit|reset)$/.test(type));
    const isField = (tag === 'INPUT' && !/^(hidden|checkbox|radio|range|file|color|button|submit|reset|image)$/.test(type)) || tag === 'SELECT';
    if (isButton && r.height >= 16) bump(btnHeights, Math.round(r.height * 10) / 10, el);
    if (isField) bump(inputHeights, Math.round(r.height * 10) / 10, el);

    // ---- 点击区域 ----
    const interactive = el.matches('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=link],[role=tab],[role=menuitem],[role=checkbox],[role=switch],[role=radio],[tabindex]:not([tabindex="-1"])');
    if (interactive && !el.closest(':disabled,[aria-disabled="true"]')) {
      let box = r;
      if (tag === 'INPUT' && /^(checkbox|radio)$/.test(type)) {
        const lab = el.closest('label') || (el.id && document.querySelector('label[for="' + CSS.escape(el.id) + '"]'));
        if (lab) box = lab.getBoundingClientRect();
      }
      const inlineLink = tag === 'A' && cs.display === 'inline' && el.parentElement &&
        (el.parentElement.innerText || '').trim().length > (el.innerText || '').trim().length + 8;
      const hasInteractiveParent = el.parentElement && el.parentElement.closest('a[href],button,[role=button]');
      if (!inlineLink && !hasInteractiveParent) {
        targets.push({ el: label(el), node: el, l: box.left, t: box.top, r: box.right, b: box.bottom });
      }
    }

    // ---- 文字 ----
    if (inSvg) continue;
    let direct = '';
    for (const n of el.childNodes) if (n.nodeType === 3) direct += n.nodeValue;
    direct = direct.replace(/\s+/g, ' ').trim();
    const isControlText = (tag === 'INPUT' || tag === 'TEXTAREA') && (el.value || el.placeholder);
    if (!direct && !isControlText) {
      if (tag === 'IMG' || el.tagName.toLowerCase() === 'svg') {
        if (r.left >= 0 && r.left < vw) bump(leftEdges, Math.round(r.left * 2) / 2, el);
      }
      continue;
    }
    const size = Math.round(px(cs.fontSize) * 100) / 100;
    const weight = parseInt(cs.fontWeight, 10) || 400;
    bump(fontSizes, size, el);
    if (size > maxFont) maxFont = size;
    bump(fontWeights, weight, el);
    bump(families, cs.fontFamily.split(',')[0].trim().replace(/^["']|["']$/g, ''), el);
    if (cs.display !== 'inline' && cs.textAlign !== 'center' && cs.textAlign !== 'right' && cs.textAlign !== 'end' && r.left >= 0 && r.left < vw) {
      bump(leftEdges, Math.round((r.left + px(cs.paddingLeft) + px(cs.borderLeftWidth)) * 2) / 2, el);
    }

    // 对比度
    if (!el.closest(':disabled,[aria-disabled="true"]')) {
      const back = backdrop(el);
      if (!back) contrastSkipped++;
      else {
        const fg0 = rgba(cs.color);
        const fg = over([fg0[0], fg0[1], fg0[2], fg0[3] * cumOpacity(el)], back);
        const ratio = contrast(fg, back);
        const large = size >= 24 || (size >= 18.66 && weight >= 700);
        const need = large ? 3 : 4.5;
        contrastChecked++;
        bump(textColors, hex(fg), el);
        if (ratio < need - 0.005) {
          lowContrast.push({ ratio: Math.round(ratio * 100) / 100, need, fg: hex(fg), bg: hex(back), size, el: label(el) });
        }
      }
    }

    // 行高 / 行长（只看成段的文字）
    if (direct.length >= 60) {
      const lhRaw = cs.lineHeight;
      const lh = lhRaw === 'normal' ? size * 1.2 : px(lhRaw);
      const lines = Math.max(1, Math.round((r.height - px(cs.paddingTop) - px(cs.paddingBottom)) / lh));
      if (lines >= 2) {
        const ratio = lh / size;
        if (size <= 20 && ratio < 1.4) tightLeading.push({ el: label(el), size, ratio: Math.round(ratio * 100) / 100, normal: lhRaw === 'normal' });
        const cjk = (direct.match(/[\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff]/g) || []).length / direct.length;
        const perLine = Math.round(direct.length / lines);
        const limit = cjk > 0.5 ? 45 : 90;
        if (lines >= 3 && perLine > limit) longLines.push({ el: label(el), perLine, limit, cjk: cjk > 0.5 });
      }
    }
  }

  // 点击区域。小于 24×24 时按 WCAG 2.5.8 的间距豁免再判一次：
  // 以它为中心补到 24×24 的范围内没有别的可点元素，就算过（但仍然偏小，提示一下）
  for (const t of targets) {
    const w = Math.round(t.r - t.l), h = Math.round(t.b - t.t);
    if (w >= 24 && h >= 24) {
      if (w < 44 || h < 44) touchTargets.push({ el: t.el, w, h });
      continue;
    }
    const cx = (t.l + t.r) / 2, cy = (t.t + t.b) / 2;
    const hw = Math.max(12, (t.r - t.l) / 2), hh = Math.max(12, (t.b - t.t) / 2);
    const crowded = targets.some((o) => o !== t && !o.node.contains(t.node) && !t.node.contains(o.node) &&
      o.l < cx + hw && o.r > cx - hw && o.t < cy + hh && o.b > cy - hh);
    (crowded ? smallTargets : spacedTargets).push({ el: t.el, w, h });
  }

  // 「差一点对齐」：两条各有 ≥2 个元素的左边线，只差 0.5–3px
  const edges = [...leftEdges.entries()].filter(([, v]) => v.n >= 2).sort((a, b) => a[0] - b[0]);
  const nearMiss = [];
  for (let i = 1; i < edges.length; i++) {
    const d = edges[i][0] - edges[i - 1][0];
    if (d >= 0.5 && d <= 3) nearMiss.push({ a: edges[i - 1][0], b: edges[i][0], egA: edges[i - 1][1].eg[0], egB: edges[i][1].eg[0] });
  }

  // 横向溢出
  const docW = Math.max(document.documentElement.scrollWidth, document.body ? document.body.scrollWidth : 0);
  const overflow = [];
  if (docW > vw + 1) {
    for (const el of els) {
      const r = el.getBoundingClientRect();
      if (r.width > 0 && r.right > vw + 1 && r.left < vw) {
        overflow.push({ el: label(el), by: Math.round(r.right - vw) });
        if (overflow.length >= 40) break;
      }
    }
    overflow.sort((a, b) => b.by - a.by);
  }

  // 饱和色的色相家族（30° 一格）
  const hueFamilies = new Map();
  for (const [h] of [...textColors, ...bgColors, ...borderColors]) {
    const c = [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
    const [hue, s, l] = hsl(c);
    if (s > 0.35 && l > 0.15 && l < 0.9) {
      const k = Math.round(hue / 30) % 12 * 30;
      hueFamilies.set(k, (hueFamilies.get(k) || []).concat(h).slice(0, 3));
    }
  }

  return {
    vw, docW, ignoredCount, maxFont,
    fontSizes: dump(fontSizes), fontWeights: dump(fontWeights), families: dump(families),
    spacing: [...spacing.entries()].map(([k, v]) => ({ v: k, n: v.n, eg: v.eg })),
    radii: dump(radii), shadows: dump(shadows),
    textColors: dump(textColors), bgColors: dump(bgColors), borderColors: dump(borderColors),
    hueFamilies: [...hueFamilies.entries()].map(([k, v]) => ({ hue: k, eg: v })),
    durations: dump(durations), transitionAll,
    btnHeights: dump(btnHeights), inputHeights: dump(inputHeights),
    lowContrast, contrastChecked, contrastSkipped,
    smallTargets, spacedTargets, touchTargets, tightLeading, longLines, nearMiss, overflow,
  };
}

/* 焦点检查：记下未聚焦时的样子，按 Tab 后再比 */
function focusBaselineInPage() {
  const sel = 'a[href],button,input:not([type=hidden]),select,textarea,summary,[tabindex]:not([tabindex="-1"])';
  window.__uiAuditBase = new WeakMap();
  const snap = (el) => {
    const cs = getComputedStyle(el);
    return [cs.outlineStyle, cs.outlineWidth, cs.outlineColor, cs.boxShadow, cs.borderTopColor,
      cs.borderBottomColor, cs.backgroundColor, cs.textDecorationLine, cs.color].join('|');
  };
  window.__uiAuditSnap = snap;
  for (const el of document.querySelectorAll(sel)) window.__uiAuditBase.set(el, snap(el));
}
function focusProbeInPage() {
  const el = document.activeElement;
  if (!el || el === document.body || el === document.documentElement) return null;
  const base = window.__uiAuditBase.get(el);
  const cs = getComputedStyle(el);
  let s = el.tagName.toLowerCase();
  if (el.id) s += '#' + el.id;
  else if (typeof el.className === 'string' && el.className.trim()) s += '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.');
  const t = (el.innerText || el.getAttribute('aria-label') || el.getAttribute('placeholder') || '').trim().replace(/\s+/g, ' ');
  if (t) s += ' “' + t.slice(0, 22) + '”';
  if (!el.__uiAuditId) el.__uiAuditId = Math.random().toString(36).slice(2);
  return {
    id: el.__uiAuditId, el: s,
    changed: base === undefined ? null : base !== window.__uiAuditSnap(el),
    ua: cs.outlineStyle === 'auto',
  };
}

/* 减弱动效：在 prefers-reduced-motion: reduce 下还有多少元素在动 */
function motionProbeInPage() {
  const ms = (v) => Math.max(0, ...String(v).split(',').map((d) => (d.trim().endsWith('ms') ? parseFloat(d) : parseFloat(d) * 1000) || 0));
  let moving = 0; const eg = [];
  for (const el of document.querySelectorAll('body, body *')) {
    const cs = getComputedStyle(el);
    const t = ms(cs.transitionDuration);
    const a = cs.animationName && cs.animationName !== 'none' ? ms(cs.animationDuration) : 0;
    if (t > 50 || a > 50) {
      moving++;
      if (eg.length < 3) eg.push(el.tagName.toLowerCase() + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/)[0] : ''));
    }
  }
  return { moving, eg };
}

/* ------------------------------------------------------------------ */
/* 报告                                                                */
/* ------------------------------------------------------------------ */
const onGrid = (n) => Number.isInteger(n) && (n === 1 || (n <= 12 && n % 2 === 0) || n % 4 === 0);
const byCount = (a, b) => b.n - a.n;
const list = (arr, fmt, max = 8) => arr.slice(0, max).map(fmt).join('  ') + (arr.length > max ? `  …(+${arr.length - max})` : '');

function report(d, width, focus, motion) {
  const lines = [];
  let fails = 0, warns = 0;
  const fail = (tag, msg, detail = []) => { fails++; lines.push(`  ✗ ${tag.padEnd(6)} ${msg}`); detail.forEach((x) => lines.push('             ' + x)); };
  const warn = (tag, msg, detail = []) => { warns++; lines.push(`  ! ${tag.padEnd(6)} ${msg}`); detail.forEach((x) => lines.push('             ' + x)); };
  const ok = (tag, msg) => lines.push(`  ✓ ${tag.padEnd(6)} ${msg}`);

  // 溢出
  if (d.docW > d.vw + 1) {
    fail('溢出', `页面比视口宽 ${d.docW - d.vw}px，出现横向滚动`, d.overflow.slice(0, 4).map((o) => `${o.el} 超出 ${o.by}px`));
  } else ok('溢出', '没有横向滚动');

  // 对比度
  if (d.lowContrast.length) {
    const worst = [...d.lowContrast].sort((a, b) => a.ratio - b.ratio);
    fail('对比度', `${d.lowContrast.length} / ${d.contrastChecked} 处文字低于 WCAG AA`,
      worst.slice(0, 6).map((c) => `${c.ratio}:1（要 ${c.need}）${c.fg} / ${c.bg}  ${c.size}px  ${c.el}`));
  } else ok('对比度', `${d.contrastChecked} 处文字全部达到 AA` + (d.contrastSkipped ? `（另有 ${d.contrastSkipped} 处压在图片/渐变上，没法自动算，自己看截图）` : ''));
  if (d.lowContrast.length && d.contrastSkipped) lines.push(`             另有 ${d.contrastSkipped} 处压在图片/渐变上，没法自动算`);

  // 点击区域
  if (d.smallTargets.length) {
    fail('点击', `${d.smallTargets.length} 个可点元素小于 24×24，且紧挨着别的可点元素`, d.smallTargets.slice(0, 5).map((t) => `${t.w}×${t.h}  ${t.el}`));
  } else ok('点击', '没有挤在一起的过小可点元素');
  if (d.spacedTargets.length) {
    warn('点击', `${d.spacedTargets.length} 个可点元素小于 24×24，只是靠周围留白才不算违规；把热区撑大（padding / min-height）`,
      d.spacedTargets.slice(0, 4).map((t) => `${t.w}×${t.h}  ${t.el}`));
  }
  if (width <= 820 && d.touchTargets.length) {
    warn('触控', `手机宽度下 ${d.touchTargets.length} 个可点元素小于 44×44（iOS 44pt / Android 48dp）`,
      d.touchTargets.slice(0, 5).map((t) => `${t.w}×${t.h}  ${t.el}`));
  }

  // 焦点
  if (focus) {
    const missing = focus.filter((f) => f.changed === false);
    if (missing.length) fail('焦点', `Tab 到 ${missing.length} / ${focus.length} 个元素时看不出焦点在哪`, missing.slice(0, 5).map((f) => f.el));
    else if (focus.length) ok('焦点', `Tab 过的 ${focus.length} 个元素都有可见焦点样式` + (focus.some((f) => f.ua) ? '（部分是浏览器默认的，建议统一成自己的 focus ring）' : ''));
  }

  // 字号
  const sizes = [...d.fontSizes].sort((a, b) => a.v - b.v);
  const sizeStr = list(sizes, (s) => `${s.v}px×${s.n}`, 12);
  const tiny = sizes.filter((s) => s.v < 12);
  const frac = sizes.filter((s) => !Number.isInteger(s.v));
  if (tiny.length) fail('字号', `有小于 12px 的文字: ${tiny.map((s) => `${s.v}px×${s.n}`).join(' ')}`, tiny.flatMap((s) => s.eg).slice(0, 3));
  const expressive = d.maxFont >= 40;   // 有 40px 以上的大字，按展示页放宽
  const sizeCap = expressive ? 8 : 6;
  if (sizes.length > sizeCap) warn('字号', `用了 ${sizes.length} 种字号（${expressive ? '展示页 8 种以内' : '一屏 4–6 种足够'}）: ${sizeStr}`);
  else ok('字号', `${sizes.length} 种: ${sizeStr}`);
  if (frac.length) warn('字号', `有非整数字号（多半是 em 相乘出来的）: ${frac.map((s) => s.v + 'px').join(' ')}`);

  const weights = [...d.fontWeights].sort((a, b) => a.v - b.v);
  if (weights.length > (expressive ? 4 : 3)) warn('字重', `用了 ${weights.length} 种字重（2–3 种足够）: ${weights.map((w) => `${w.v}×${w.n}`).join(' ')}`);
  else ok('字重', weights.map((w) => `${w.v}×${w.n}`).join(' '));
  const light = weights.filter((w) => w.v < 400);
  if (light.length) warn('字重', `用了细体 ${light.map((w) => w.v).join('/')}，小字号下发虚，正文别低于 400`, light.flatMap((w) => w.eg).slice(0, 2));

  const fams = d.families.filter((f) => !/mono|code|courier|consolas|menlo/i.test(f.v));
  if (fams.length > 2) warn('字体', `用了 ${fams.length} 套字体: ${fams.map((f) => f.v).join(', ')}`);

  if (d.tightLeading.length) {
    warn('行高', `${d.tightLeading.length} 段多行正文行高 < 1.4`, d.tightLeading.slice(0, 3).map((t) => `${t.ratio}${t.normal ? '（line-height: normal）' : ''}  ${t.size}px  ${t.el}`));
  }
  if (d.longLines.length) {
    warn('行长', `${d.longLines.length} 段文字一行太长，读着累`, d.longLines.slice(0, 3).map((t) => `每行约 ${t.perLine} 字（${t.cjk ? '中文 ≤ 约 40' : '西文 45–75 最佳'}）  ${t.el}`));
  }

  // 间距
  const sp = [...d.spacing].sort((a, b) => a.v - b.v);
  const off = sp.filter((s) => !onGrid(s.v));
  const offUses = off.reduce((a, s) => a + s.n, 0);
  const allUses = sp.reduce((a, s) => a + s.n, 0) || 1;
  if (off.length) {
    warn('间距', `${off.length} 个值不在 4px 网格上（共 ${offUses} 处，占 ${Math.round(offUses / allUses * 100)}%）: ${list([...off].sort(byCount), (s) => `${s.v}px×${s.n}`)}`,
      [...off].sort(byCount).slice(0, 4).map((s) => `${s.v}px  ${s.eg[0]}`));
  }
  if (sp.length > 12) warn('间距', `用了 ${sp.length} 个不同的间距值，像是随手写的；收敛到一条刻度上: ${list(sp, (s) => s.v, 20)}`);
  else if (!off.length) ok('间距', `${sp.length} 个值，都在网格上: ${sp.map((s) => s.v).join(' ')}`);

  // 对齐
  if (d.nearMiss.length) {
    warn('对齐', `${d.nearMiss.length} 组左边线只差 1–3px（差一点对齐比完全不对齐更显乱）`,
      d.nearMiss.slice(0, 4).map((n) => `x=${n.a} ${n.egA}  ↔  x=${n.b} ${n.egB}`));
  }

  // 圆角
  const rad = d.radii.filter((r) => r.v !== 'pill').sort((a, b) => a.v - b.v);
  const radStr = d.radii.map((r) => `${r.v}${r.v === 'pill' ? '' : 'px'}×${r.n}`).join(' ');
  if (rad.length > 3) warn('圆角', `用了 ${rad.length} 种圆角（小/中/大 + 胶囊就够）: ${radStr}`);
  else if (d.radii.length) ok('圆角', radStr);

  // 阴影
  if (d.shadows.length > 4) warn('阴影', `用了 ${d.shadows.length} 种 box-shadow（层级 2–4 档就够）`, d.shadows.slice(0, 3).map((s) => s.v.slice(0, 70)));
  else if (d.shadows.length) ok('阴影', `${d.shadows.length} 种`);

  // 控件高度
  const bh = [...d.btnHeights].sort(byCount), ih = [...d.inputHeights].sort(byCount);
  if (bh.length > 3) warn('控件', `按钮有 ${bh.length} 种高度: ${bh.map((b) => `${b.v}×${b.n}`).join(' ')}`);
  const oddH = [...bh, ...ih].filter((h) => h.v % 4 !== 0);
  if (oddH.length) warn('控件', `控件高度不在 4px 网格上: ${oddH.map((h) => `${h.v}px×${h.n}`).join(' ')}`, oddH.flatMap((h) => h.eg).slice(0, 3));
  if (bh.length && ih.length && bh[0].v !== ih[0].v && Math.abs(bh[0].v - ih[0].v) <= 6) {
    warn('控件', `最常用的按钮高 ${bh[0].v}px、输入框高 ${ih[0].v}px，并排时会参差；同一尺寸档用同一高度`);
  }

  // 颜色
  const tc = [...d.textColors].sort(byCount);
  if (tc.length > 7) warn('颜色', `文字用了 ${tc.length} 种颜色（主/次/弱/禁用 + 链接 + 状态色 就够）: ${list(tc, (c) => `${c.v}×${c.n}`)}`);
  else ok('颜色', `文字 ${tc.length} 色: ${tc.map((c) => `${c.v}×${c.n}`).join(' ')}`);
  if (d.hueFamilies.length > 4) {
    warn('颜色', `出现 ${d.hueFamilies.length} 个色相家族的饱和色，页面会花；品牌色 1 个 + 状态色按需`, [d.hueFamilies.map((h) => `${h.hue}°(${h.eg[0]})`).join('  ')]);
  }

  // 动效
  const dur = [...d.durations].sort((a, b) => a.v - b.v);
  if (dur.length) {
    const slow = dur.filter((x) => x.v > 500);
    if (slow.length) warn('动效', `有超过 500ms 的过渡: ${slow.map((x) => `${x.v}ms×${x.n}`).join(' ')}（界面反馈 100–300ms）`);
    if (dur.length > 4) warn('动效', `用了 ${dur.length} 种时长: ${dur.map((x) => x.v + 'ms').join(' ')}`);
    if (d.transitionAll > 3) warn('动效', `${d.transitionAll} 个元素用了 transition: all，写明要过渡的属性`);
    if (!slow.length && dur.length <= 4) ok('动效', `时长 ${dur.map((x) => x.v + 'ms').join(' ')}`);
  }
  if (motion && motion.moving) warn('动效', `开启「减弱动态效果」后仍有 ${motion.moving} 个元素带过渡 / 动画，补上 @media (prefers-reduced-motion: reduce)`, [motion.eg.join('  ')]);
  else if (motion && dur.length) ok('动效', '已照顾 prefers-reduced-motion');

  return { text: lines.join('\n'), fails, warns };
}

/* ------------------------------------------------------------------ */
async function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (opts.help || !opts.target) {
    console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0].replace(/^#!.*\n\/\*\n?/, '').replace(/^ \* ?/gm, ''));
    process.exit(opts.help ? 0 : 2);
  }
  const { chromium } = loadPlaywright();
  let url = opts.target;
  if (!/^[a-z][a-z0-9+.-]*:\/\//i.test(url)) {
    const abs = path.resolve(url);
    if (!fs.existsSync(abs)) { console.error('找不到文件: ' + abs); process.exit(2); }
    url = pathToFileURL(abs).href;
  }
  fs.mkdirSync(opts.out, { recursive: true });

  const launch = {};
  if (process.env.UI_AUDIT_CHROMIUM) launch.executablePath = process.env.UI_AUDIT_CHROMIUM;
  const browser = await chromium.launch(launch);
  const schemes = opts.dark ? ['light', 'dark'] : ['light'];
  const result = { target: opts.target, runs: [] };
  let totalFails = 0, totalWarns = 0;

  console.log(`UI 审查  ${opts.target}`);
  for (const scheme of schemes) {
    for (const width of opts.widths) {
      const ctx = await browser.newContext({
        viewport: { width, height: width <= 480 ? 812 : width <= 1024 ? 1024 : 900 },
        deviceScaleFactor: 1, colorScheme: scheme, reducedMotion: 'no-preference',
      });
      const page = await ctx.newPage();
      await page.goto(url, { waitUntil: 'load', timeout: 45000 });
      await page.waitForLoadState('networkidle', { timeout: 8000 }).catch(() => {});
      await page.evaluate(() => document.fonts && document.fonts.ready).catch(() => {});
      if (scheme === 'dark') {
        // 除了系统偏好，也照顾用 class / data-theme 切换主题的项目
        await page.evaluate(() => {
          const r = document.documentElement;
          r.classList.add('dark');
          const cur = r.getAttribute('data-theme');
          if (!cur || cur === 'light') r.setAttribute('data-theme', 'dark');
        });
      }
      if (opts.wait) await page.waitForTimeout(opts.wait);

      const shot = path.join(opts.out, `shot-${scheme === 'dark' ? 'dark-' : ''}${width}.png`);
      await page.screenshot({ path: shot, fullPage: true });

      const data = await page.evaluate(collectInPage, { selector: opts.selector, ignore: opts.ignore });

      let focus = null;
      if (opts.focus && width === Math.max(...opts.widths)) {
        focus = [];
        await page.evaluate(focusBaselineInPage);
        const seen = new Set();
        for (let i = 0; i < 14; i++) {
          await page.keyboard.press('Tab');
          await page.waitForTimeout(260);
          const f = await page.evaluate(focusProbeInPage);
          if (!f || seen.has(f.id)) break;
          seen.add(f.id);
          if (f.changed !== null) focus.push(f);
        }
      }

      let motion = null;
      if (width === Math.max(...opts.widths)) {
        await page.emulateMedia({ reducedMotion: 'reduce' });
        motion = await page.evaluate(motionProbeInPage);
        await page.emulateMedia({ reducedMotion: 'no-preference' });
      }

      const rep = report(data, width, focus, motion);
      totalFails += rep.fails; totalWarns += rep.warns;
      console.log(`\n── ${width}px${scheme === 'dark' ? ' · dark' : ''}  →  ${shot}${data.ignoredCount ? `   （跳过 ${data.ignoredCount} 个标记为插画 / 示意的元素）` : ''}`);
      console.log(rep.text);
      result.runs.push({ width, scheme, screenshot: shot, fails: rep.fails, warns: rep.warns, data, focus, motion });
      await ctx.close();
    }
  }
  await browser.close();

  const jsonPath = path.join(opts.out, 'audit.json');
  fs.writeFileSync(jsonPath, JSON.stringify(result, null, 2));
  console.log(`\n合计  ✗ ${totalFails}   ! ${totalWarns}    明细: ${jsonPath}`);
  console.log('✗ 要修。! 是提示不是考题：逐条判断，有理由就保留，别为了清零把页面削平。');
  console.log('下一步: 打开上面的截图亲眼看一遍 —— 脚本看不出层级、重心和性格。');
  if (opts.strict && totalFails) process.exit(1);
}

main().catch((e) => { console.error(e); process.exit(2); });
