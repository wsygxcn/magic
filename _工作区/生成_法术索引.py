# -*- coding: utf-8 -*-
"""生成_法术索引.py（task-68 R3/R4）
模式：--check（10 项，无硬编码基线）/ --write（保留中文标签，先预览，--yes 才写）/ --stats
数据源：_工作区/数据_法术.py
"""
import io, re, os, sys, json, glob, collections, argparse
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, '_工作区'))
from 数据_法术 import SPELLS

D = os.path.join(BASE, '法术体系')
T_RANGE = set(re.findall(r'\| (T\d{2}) \|', io.open(os.path.join(BASE, '法术术式.md'), encoding='utf-8').read()))
CHANNELS = {'火', '水', '土', '风', '通道外'}
DCODE = re.compile(r'^D([0-5]|A1|B|C|D|E)$')
ENAME = {'E1': '息阶', 'E2': '行阶', 'E3': '装置阶', 'E4': '装备阶', 'E5': '团阶', 'E6': '极限阶'}
BAND = [('E1', 0.054), ('E2', 300.0), ('E3', 3e3), ('E4', 5e4), ('E5', 1e6), ('E6', float('inf'))]
MUL = {'W': 1.0, 'kW': 1e3, 'MW': 1e6}

def band_of(v):
    lo = 0.0
    for lab, hi in BAND:
        if lo < v <= hi:
            return lab
        lo = hi
    return 'E1' if v <= 0.054 else 'E6'

# ---------- §5 独立复算（校验项 ③）----------
RE_X10 = re.compile(r'([\d.]+)\s*\\times\s*10\^\{?\s*(-?\d+)\s*\}?\$?\s*(kW|MW|W)')
RE_P10 = re.compile(r'\$?10\^\{?\s*(-?\d+)\s*\}?\$?\s*(kW|MW|W)')
RE_PLAIN = re.compile(r'(?<![\d.])(\d+(?:\.\d+)?)\$?\s*(kW|MW|W)\b')
RE_PIN = re.compile(r'P_\{?\\rm in\}?\s*=\s*(\d+(?:\.\d+)?)\$?\s*(kW|MW|W)')
def first_num(txt):
    m = RE_PIN.search(txt)
    if m: return float(m.group(1)) * MUL[m.group(2)]
    m = RE_X10.search(txt)
    if m: return float(m.group(1)) * 10 ** int(m.group(2)) * MUL[m.group(3)]
    m = RE_P10.search(txt)
    if m: return 10.0 ** int(m.group(1)) * MUL[m.group(2)]
    m = RE_PLAIN.search(txt)
    if m: return float(m.group(1)) * MUL[m.group(2)]
    return None
def _cands(txt):
    out = []
    m = RE_PIN.search(txt)
    if m: out.append((m.start(), float(m.group(1)) * MUL[m.group(2)]))
    for m in RE_X10.finditer(txt):
        out.append((m.start(), float(m.group(1)) * 10 ** int(m.group(2)) * MUL[m.group(3)]))
    for m in RE_P10.finditer(txt):
        out.append((m.start(), 10.0 ** int(m.group(1)) * MUL[m.group(2)]))
    for m in RE_PLAIN.finditer(txt):
        out.append((m.start(), float(m.group(1)) * MUL[m.group(2)]))
    return sorted(out)

def first_num(txt):
    c = _cands(txt)
    return c[0][1] if c else None

def last_num(txt):
    c = _cands(txt)
    return c[-1][1] if c else None

def _pick(txt):
    """语义优先级：回收→取末（输出）；峰值→取首（连续值）；总/连续→取其前；⇒→取⇒前末值；否则取首"""
    if '回收' in txt:
        v = last_num(txt)
        if v is not None: return v
    if '峰值' in txt:
        v = first_num(txt)
        if v is not None: return v
    i = txt.find('总')
    if i >= 0:
        v = first_num(txt[i + 1:i + 80])
        if v is not None: return v
    i = txt.find('连续')
    if i >= 0:
        v = last_num(txt[max(0, i - 24):i]) or first_num(txt[i + 1:i + 80])
        if v is not None: return v
    i = txt.find('⇒')
    if i >= 0:
        v = last_num(txt[:i]) or first_num(txt[i + 1:i + 120])
        if v is not None: return v
    return first_num(txt)

def parse_std_power(seg):
    for key in ('标准工况', '标准：', '标准 ', '典型：', '典型工况'):
        for kw in re.finditer(re.escape(key), seg):
            v = _pick(seg[kw.end():kw.end() + 220])
            if v is not None:
                return v
    return _pick(seg)

def sec5(t):
    m = re.search(r'^## \d+　法术等阶\s*\n(.*?)(?=^## )', t, re.S | re.M)
    return m.group(1) if m else ''

def parse_header(t):
    line = next((ln for ln in t.split('\n') if '四元组**：' in ln and '术式链' in ln), '')
    if not line: return None
    m = re.search(r'四元组\*\*：\(([^)]*)\)', line)
    b = m.group(1) if m else ''
    ch = re.match(r'\s*([^\s,]+)', b).group(1) if b else '?'
    B = (re.search(r'(B\d)', b) or [None, '?'])[1]
    E = (re.search(r'(E\d)', b) or [None, '?'])[1]
    Dd = (re.search(r'(D[A-Z0-9]+)', b) or [None, '?'])[1]
    mc = re.search(r'术式链\*\*：([^\s｜]+)', line)
    chain = re.findall(r'T\d{2}', mc.group(1)) if mc else []
    k = re.search(r'\$k\$=(\d+)', line); kd = re.search(r'\$k_d\$=(\d+)', line)
    df = re.search(r'\*\*难度\*\*\s*(D[0-9A-Z]+)', line)
    return dict(ch=ch, B=B, E=E, D=Dd, chain=chain,
                k=int(k.group(1)) if k else None, kd=int(kd.group(1)) if kd else None,
                diff=df.group(1) if df else '?', raw=line)

def files_on_disk():
    return {os.path.basename(f)[:-3] for f in glob.glob(os.path.join(D, '*.md'))
            if not os.path.basename(f).startswith('_')}

def table_rank():
    tot = io.open(os.path.join(D, '_可归约性总表.md'), encoding='utf-8').read()
    return {m.group(1).strip(): m.group(2) for m in
            re.finditer(r'^\| \d+ \| ([^|]+?) \| \*\*([ABC])\*\* \|', tot, re.M)}
ALIAS = {'反制术': '反制法术'}


# ---------- 独立 §5 数值核验（不复用 parse_std_power，避免同源自证）----------
_UMUL = {'W': 1.0, 'kW': 1e3, 'MW': 1e6, 'J': 1.0}
_RE_X = re.compile(r'([\d.]+)\s*\\times\s*10\^\{?\s*(-?\d+)\s*\}?\$?\s*(kW|MW|W|J)')
_RE_P = re.compile(r'\$?10\^\{?\s*(-?\d+)\s*\}?\$?\s*(kW|MW|W|J)')
_RE_N = re.compile(r'(?<![\d.])(\d+(?:\.\d+)?)\$?\s*(kW|MW|W|J)\b')

def unit_values(txt, unit):
    out = []
    for m in _RE_X.finditer(txt):
        if ('J' if m.group(3) == 'J' else 'W') == unit:
            out.append(float(m.group(1)) * 10 ** int(m.group(2)) * _UMUL[m.group(3)])
    for m in _RE_P.finditer(txt):
        if ('J' if m.group(2) == 'J' else 'W') == unit:
            out.append(10.0 ** int(m.group(1)) * _UMUL[m.group(2)])
    for m in _RE_N.finditer(txt):
        if ('J' if m.group(2) == 'J' else 'W') == unit:
            out.append(float(m.group(1)) * _UMUL[m.group(2)])
    return out

def first_inventor(txt):
    m1 = re.search(r'^## 1(?:\.\d)?　发明者[^\n]*\n(.*?)(?=^## )', txt, re.S | re.M)
    if not m1:
        return ''
    mi = re.search(r'-\s*\*\*(.+?)\*\*', m1.group(1))
    return mi.group(1) if mi else ''

# ---------- 统计 ----------
def compute_stats():
    active = [s for s in SPELLS if s['status'] != 'C-class']
    cells = collections.Counter(tuple(s['tuple']) for s in active)
    groups = {k: [s['name'] for s in active if tuple(s['tuple']) == k] for k, v in cells.items() if v > 1}
    rank = collections.Counter(s['rank'] for s in SPELLS)
    return dict(baseline=20, total=len(SPELLS), active=len(active),
                C=sum(1 for s in SPELLS if s['status'] == 'C-class'),
                tuple_count=len(cells), group_count=len(groups), groups=groups,
                A=rank['A'], B=rank['B'], unclassified=rank['—'])

# ---------- 索引文本 ----------
def build_index_text():
    st = compute_stats()
    L = ['# 法术索引（机器生成，勿手改）', '',
         '> **本文件由 `_工作区/生成_法术索引.py --stats` 生成**；结构化事实来源是 `_工作区/数据_法术.py`。',
         '> 校验：`python _工作区/生成_法术索引.py --check`。', '',
         '## 统计', '', '<!--AUTO:BLOCK id=index_stats-->', '| 项 | 值 |', '|---|---|',
         '| 法术总数 | **%d**（可施放 %d + C 类 %d） |' % (st['total'], st['active'], st['C']),
         '| 四元组（通道,B,E,D 去重） | **%d** |' % st['tuple_count'],
         '| 同格组数 | **%d** |' % st['group_count'],
         '| A 类（真可组合） | **%d** |' % st['A'],
         '| B 类（需新术式） | **%d** |' % st['B'],
         '| C 类（本世界不能做到） | **%d** |' % st['C'],
         '| 未做 A/B/C 判定的既有法术 | **%d** |' % st['unclassified'],
         '',
         '<!--/AUTO:BLOCK-->', '',
         '## 总表（%d 条）' % st['total'], '',
         '| # | 法术 | 判定 | 四元组 | 术式链 | k | E | power | 执行体 | 来源 |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for i, s in enumerate(SPELLS, 1):
        tup = '—' if s['tuple'] is None else '(%s, %s, %s, %s)' % tuple(s['tuple'])
        chain = '—' if not s['chain'] else '→'.join(s['chain'])
        e = '—' if s['tuple'] is None else s['tuple'][2]
        k = '—' if s['status'] == 'C-class' else str(s['k'])
        pw = s['power']
        if pw['mode'] == 'standard':
            pv = '%.4g W' % pw['value_W']
        elif pw['mode'] in ('system',):
            pv = '%.4g W' % pw.get('value_W', 0)
        elif pw['mode'] == 'energy_J':
            pv = '%.4g J' % pw['value_J']
        elif pw['mode'] == 'law':
            pv = '法则级（额度）'
        else:
            pv = '—'
        L.append('| %d | %s | %s | %s | %s | %s | %s | %s | %s | [%s](%s) |'
                 % (i, s['name'], s['rank'], tup, chain, k, e, pv, s['executor'], s['file'].split('/')[-1], s['file']))
    L += ['', '## 同格组（%d 组）' % st['group_count'], '', '| # | 四元组 | 法术 |', '|---|---|---|']
    for i, (k2, names) in enumerate(sorted(st['groups'].items()), 1):
        L.append('| %d | (%s, %s, %s, %s) | %s |' % (i, k2[0], k2[1], k2[2], k2[3], ' / '.join(names)))
    L += ['', '## C 类（本世界不能做到）', '', '| # | 法术 | canon 依据（摘要） | 来源 |', '|---|---|---|---|']
    for i, s in enumerate([x for x in SPELLS if x['status'] == 'C-class'], 1):
        L.append('| %d | %s | 见条目 §3 | [%s](%s) |' % (i, s['name'], s['file'].split('/')[-1], s['file']))
    return '\n'.join(L) + '\n', st

# ---------- 校验 ----------
def run_check(verbose=True):
    errs = []
    disk = files_on_disk()
    names = [s['name'] for s in SPELLS]
    # 1 覆盖
    if len(set(names)) != len(names): errs.append('数据有重名')
    for x in sorted(disk - set(names)):
        errs.append('磁盘有而数据缺: %s（请运行 `python _工作区/_extract_法术.py` 重建数据）' % x)
    for x in sorted(set(names) - disk): errs.append('数据有而磁盘缺: %s' % x)
    ranks = table_rank()
    for s in SPELLS:
        n = s['name']
        # 9 C 类 tuple=None
        if s['status'] == 'C-class':
            if s['tuple'] is not None: errs.append('%s: C 类 tuple 应为 None' % n)
            continue
        t = s['tuple']
        # 2 四元组格式
        ch, B, E, Dd = t
        if ch not in CHANNELS: errs.append('%s: 通道非法 %s' % (n, ch))
        if not re.match(r'^B[1-9]$', B): errs.append('%s: B 码非法 %s' % (n, B))
        if not re.match(r'^E[1-6]$', E): errs.append('%s: E 码非法 %s' % (n, E))
        if not DCODE.match(Dd): errs.append('%s: D 码非法 %s' % (n, Dd))
        # 3 链
        for tid in s['chain']:
            if tid not in T_RANGE: errs.append('%s: 链含未知 %s' % (n, tid))
        if s['k'] != len(s['chain']): errs.append('%s: k=%s ≠ 链长 %d' % (n, s['k'], len(s['chain'])))
        # 4 E 档（由 power 判；system/energy_J/law 有各自规则）
        pw = s['power']
        if pw['mode'] in ('standard', 'system'):
            if pw.get('value_W') is None:
                errs.append('%s: power 缺' % n)
            else:
                b = band_of(pw['value_W'])
                if b != E: errs.append('%s: E=%s 但 power=%.3g ⇒ %s' % (n, E, pw['value_W'], b))
        elif pw['mode'] == 'energy_J':
            if 'value_J' not in pw: errs.append('%s: energy_J 缺 value_J' % n)
            if E != 'E6': errs.append('%s: energy_J 必须 E6（现 %s）' % (n, E))
        elif pw['mode'] == 'law':
            if E != 'E6': errs.append('%s: law 模式仅 E6（现 %s）' % (n, E))
        else:
            errs.append('%s: power.mode 非法 %s' % (n, pw['mode']))
        # 5 头部一致
        p = os.path.join(BASE, s['file'])
        if not os.path.exists(p):
            errs.append('%s: 文件不存在' % n); continue
        txt = io.open(p, encoding='utf-8').read()
        h = parse_header(txt)
        if h is None:
            errs.append('%s: 头部缺失' % n); continue
        if (h['ch'], h['B'], h['E'], h['D']) != (ch, B, E, Dd):
            errs.append('%s: 头部四元组 ≠ 数据' % n)
        if h['chain'] != s['chain']: errs.append('%s: 头部链 ≠ 数据' % n)
        if h['k'] != s['k']: errs.append('%s: 头部 k ≠ 数据' % n)
        if h['kd'] != s['k_d']: errs.append('%s: 头部 k_d ≠ 数据' % n)
        if h['diff'] != s['difficulty']: errs.append('%s: 头部难度 ≠ 数据' % n)
        # 6 rank 来源：条目 §7「判定 X」优先；否则必须与总表一致
        m7 = re.search(r'\*\*判定\s*([ABC])', txt)
        if m7:
            if s['rank'] != m7.group(1):
                errs.append('%s: rank=%s ≠ 条目 §7 判定 %s' % (n, s['rank'], m7.group(1)))
        else:
            want = ranks.get(n) or ranks.get(ALIAS.get(n, '')) or '—'
            if s['rank'] != want:
                errs.append('%s: rank=%s 与总表 %s 不符' % (n, s['rank'], want))
        # 7 power 与 §5 一致（独立以"同值出现"核验；不复用解析器）
        if pw['mode'] in ('standard', 'system'):
            vals = unit_values(sec5(txt), 'W')
            if not any(abs(v - pw['value_W']) <= 1e-9 * max(1.0, abs(v)) for v in vals):
                errs.append('%s: 数据 power=%g 在 §5 中无同值 W 数（疑似手填/失真）' % (n, pw['value_W']))
        elif pw['mode'] == 'energy_J':
            vals = unit_values(sec5(txt), 'J')
            if 'value_J' not in pw or not any(abs(v - pw['value_J']) <= 1e-9 * max(1.0, abs(v)) for v in vals):
                errs.append('%s: energy_J 值与 §5 的 J 数不符' % n)
        # 7b a_form / inventor 与文件一致
        if s['a_form'] and s['a_form'] not in h['raw']:
            errs.append('%s: a_form「%s」不在头部' % (n, s['a_form']))
        inv_file = first_inventor(txt)
        if inv_file and not s['inventor'].startswith(inv_file[:10]):
            errs.append('%s: inventor「%s」≠ 文件 §1「%s」' % (n, s['inventor'], inv_file))
        # 8 inventor/executor 非空
        if not s['inventor']: errs.append('%s: inventor 空' % n)
        if not s['executor']: errs.append('%s: executor 空' % n)
    # 10 索引与统计一致（重生成后逐字对比）
    idx = os.path.join(BASE, '法术索引.md')
    if not os.path.exists(idx):
        errs.append('法术索引.md 缺失')
    else:
        want_txt, st = build_index_text()
        have = io.open(idx, encoding='utf-8').read()
        if have != want_txt:
            wl, hl = want_txt.split('\n'), have.split('\n')
            for i in range(max(len(wl), len(hl))):
                a = wl[i] if i < len(wl) else '<缺行>'
                b = hl[i] if i < len(hl) else '<缺行>'
                if a != b:
                    errs.append('索引第 %d 行与数据不符: 期望「%s」实有「%s」' % (i + 1, a[:60], b[:60]))
                    break
    js = os.path.join(BASE, '_工作区', '法术统计.json')
    if not os.path.exists(js):
        errs.append('法术统计.json 缺失')
    else:
        j = json.load(io.open(js, encoding='utf-8'))
        st = compute_stats()
        for key in ('total', 'active', 'tuple_count', 'group_count', 'A', 'B', 'C'):
            if j.get(key) != st[key]:
                errs.append('统计 json %s=%s ≠ 数据 %s' % (key, j.get(key), st[key]))
    # 11 文档计数同步检查（task-76）
    sync = os.path.join(BASE, '_工作区', '同步_文档计数.py')
    if os.path.exists(sync):
        import subprocess
        r = subprocess.run([sys.executable, '-W', 'ignore::SyntaxWarning', sync, '--check'],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode != 0:
            for ln in r.stdout.split('\n'):
                if ln.strip().startswith('-'):
                    errs.append('文档计数: ' + ln.strip()[1:].strip())
            if not any('文档计数' in e for e in errs):
                errs.append('文档计数检查失败（见 同步_文档计数.py --list）')
    if verbose:
        st = compute_stats()
        print('覆盖: 磁盘 %d / 数据 %d' % (len(disk), len(SPELLS)))
        print('统计: %d 条（可施放 %d + C %d）| 四元组 %d | 同格组 %d | A%d B%d C%d'
              % (st['total'], st['active'], st['C'], st['tuple_count'], st['group_count'], st['A'], st['B'], st['C']))
        print('=' * 62)
        if errs:
            print('❌ 校验失败 %d 项：' % len(errs))
            for e in errs[:40]: print('  -', e)
        else:
            print('✅ 10 项校验全过（无硬编码基线，统计由数据实时计算）')
    return errs

# ---------- 反写 ----------
def build_header(s):
    t = s['tuple']
    b = '**%s%s**' % (t[1], (' ' + s['b_label']) if s['b_label'] else '')
    e = '**%s %s**' % (t[2], ENAME.get(t[2], ''))
    d = t[3] + ((' ' + s['d_label']) if s['d_label'] else '')
    return '> **四元组**：(%s, %s, %s, %s)　｜　**术式链**：%s　｜　$k$=%d ｜ $k_d$=%d　｜　**难度** %s' % (
        s['a_form'], b, e, d, '→'.join(s['chain']), s['k'], s['k_d'], s['difficulty'])

def run_write(apply=False):
    diffs = []
    for s in SPELLS:
        if s['status'] == 'C-class': continue
        p = os.path.join(BASE, s['file'])
        txt = io.open(p, encoding='utf-8').read()
        lines = txt.split('\n')
        idx = next((i for i, ln in enumerate(lines) if '四元组**：' in ln and '术式链' in ln), None)
        if idx is None: continue
        h = parse_header(txt)
        same = h and (h['ch'], h['B'], h['E'], h['D']) == tuple(s['tuple']) and \
            h['chain'] == s['chain'] and h['k'] == s['k'] and h['kd'] == s['k_d'] and h['diff'] == s['difficulty']
        if same: continue
        new = build_header(s)
        if lines[idx].strip() != new.strip():
            diffs.append((s['file'], lines[idx], new))
            if apply:
                lines[idx] = new
                io.open(p, 'w', encoding='utf-8', newline='').write('\n'.join(lines))
    print('--write %s：需反写 %d 个文件' % ('(已应用)' if apply else '(预览，未写)', len(diffs)))
    for f, old, new in diffs[:10]:
        print('\n---', f); print('-', old[:150]); print('+', new[:150])
    if diffs and not apply: print('\n（加 --yes 才写入；只改头部这一行）')
    return len(diffs)

# ---------- 生成 ----------
def run_stats():
    txt, st = build_index_text()
    io.open(os.path.join(BASE, '法术索引.md'), 'w', encoding='utf-8', newline='').write(txt)
    st_json = dict(st)
    st_json['groups'] = {'(%s)' % ','.join(k): v for k, v in st['groups'].items()}
    json.dump(st_json, io.open(os.path.join(BASE, '_工作区', '法术统计.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('已生成 法术索引.md 与 _工作区/法术统计.json')
    print('统计: %d 条 / %d 四元组 / %d 同格组 / A%d B%d C%d'
          % (st['total'], st['tuple_count'], st['group_count'], st['A'], st['B'], st['C']))
    return st

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true'); ap.add_argument('--write', action='store_true')
    ap.add_argument('--stats', action='store_true'); ap.add_argument('--yes', action='store_true')
    a = ap.parse_args()
    if a.check: sys.exit(1 if run_check() else 0)
    if a.write:
        errs = run_check(verbose=False)
        if errs:
            print('❌ 拒绝 --write：--check 未通过（%d 项），先修数据/索引' % len(errs))
            for e in errs[:10]: print('  -', e)
            sys.exit(1)
        run_write(apply=a.yes); sys.exit(0)
    if a.stats: run_stats(); sys.exit(0)
    ap.print_help()
