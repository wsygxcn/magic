# -*- coding: utf-8 -*-
"""同步_文档计数.py v2（task-78 封闭版）
模式：
  --check   ①标记结构严格校验（未闭合/嵌套/跨行/未知键/缺必需标记）②跨源校验（stats ↔ 数据_法术.py）
            ③数值比对；任一失败 → 退出 1
  --write   前置门禁(--check) + 快照预览 + --yes 才写 + 写后自检
  --list    列出标记、清单要求、疑似未标记计数
  --init    按当前文档重建清单（仅首次/确需改结构时用）
清单：_工作区/_计数标记清单.json（结构清单：每文件必需 key 与最小次数，不含数值）
"""
import io, re, os, sys, json, glob, importlib.util
import os.path as osp
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = osp.dirname(osp.dirname(osp.abspath(__file__)))
STATS = osp.join(BASE, '_工作区', '法术统计.json')
MANIFEST = osp.join(BASE, '_工作区', '_计数标记清单.json')
GEN = osp.join(BASE, '_工作区', '生成_法术索引.py')

def load_stats():
    return json.load(io.open(STATS, encoding='utf-8'))

def mech_count():
    t = io.open(osp.join(BASE, '法术术式.md'), encoding='utf-8').read()
    return len(set(re.findall(r'\| (T\d{2}) \|', t)))

def keys():
    st = load_stats()
    return {
        'spells': st['total'], 'castable': st['active'], 'cclass': st['C'],
        'tuples': st['tuple_count'], 'groups': st['group_count'],
        'rank_a': st['A'], 'rank_b': st['B'], 'rank_c': st['C'],
        'mechs': mech_count(),
    }

def block_content(bid):
    st = load_stats()
    if bid == 'index_stats':
        return '\n'.join([
            '| 项 | 值 |', '|---|---|',
            '| 法术总数 | **%d**（可施放 %d + C 类 %d） |' % (st['total'], st['active'], st['C']),
            '| 四元组（通道,B,E,D 去重） | **%d** |' % st['tuple_count'],
            '| 同格组数 | **%d** |' % st['group_count'],
            '| A 类（真可组合） | **%d** |' % st['A'],
            '| B 类（需新术式） | **%d** |' % st['B'],
            '| C 类（本世界不能做到） | **%d** |' % st['C'],
            '| 未做 A/B/C 判定的既有法术 | **%d** |' % st['unclassified'],
        ])
    if bid == 'table_52':
        spec = importlib.util.spec_from_file_location('d76', osp.join(BASE, '_工作区', '数据_法术.py'))
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        ENAME = {'E1': '息阶', 'E2': '行阶', 'E3': '装置阶', 'E4': '装备阶', 'E5': '团阶', 'E6': '极限阶'}
        lines = ['| 法术 | A 赋性通道 | 释放形式 | B 用途 | C 等阶 | D 血脉 | 四元组 |',
                 '|---|---|---|---|---|---|---|']
        for x in m.SPELLS:
            if x['status'] == 'C-class':
                continue
            ch, B, E, D = x['tuple']
            a_rel = x['a_form'][len(ch):].strip() if x['a_form'].startswith(ch) else x['a_form']
            lines.append('| [%s](%s) | %s | %s | %s %s | %s %s | %s %s | (%s, %s, %s, %s) |'
                         % (x['name'], x['file'], ch, a_rel, B, x['b_label'], E, ENAME.get(E, ''),
                            D, x['d_label'], ch, B, E, D))
        return '\n'.join(lines)
    raise KeyError('未知块 id: %s' % bid)

def load_manifest():
    return json.load(io.open(MANIFEST, encoding='utf-8'))

def md_files():
    return sorted(p for p in glob.glob(osp.join(BASE, '**', '*.md'), recursive=True)
                  if '_工作区' not in p and osp.basename(p) != '分析报告.md')  # 分析报告.md 是只读审计报告（含标记示例），不是文档

RE_INLINE_OK = re.compile(r'<!--AUTO:([a-z_][a-z0-9_]*)-->([^<\n]*)<!--/AUTO-->')
RE_TOKEN = re.compile(r'<!--AUTO:(?:BLOCK id=([A-Za-z0-9_]+)|([a-z_][a-z0-9_]*))-->|<!--/AUTO(?::BLOCK)?-->')

def parse_file(path):
    """严格 tokenizer：返回 (regions, errors)。regions: list of dict(kind,key,start,end,body,line)"""
    txt = io.open(path, encoding='utf-8').read()
    rel = osp.relpath(path, BASE)
    regions, errs = [], []
    stack = []
    for m in RE_TOKEN.finditer(txt):
        line = txt[:m.start()].count('\n') + 1
        tok = m.group(0)
        if tok.startswith('<!--/AUTO'):
            if not stack:
                errs.append('%s:%d 多余的结束标记 %s' % (rel, line, tok)); continue
            kind, key, s0 = stack.pop()
            body = txt[s0:m.start()]
            want_close = '<!--/AUTO:BLOCK-->' if kind == 'block' else '<!--/AUTO-->'
            if tok != want_close:
                errs.append('%s:%d 结束标记类型不符：%s（应为 %s）' % (rel, line, tok, want_close)); continue
            if not stack:
                if kind == 'inline':
                    if '\n' in body:
                        errs.append('%s:%d 内联标记跨行（AUTO:%s）' % (rel, line, key))
                    elif '<' in body:
                        errs.append('%s:%d 内联标记含嵌套/非法字符（AUTO:%s）' % (rel, line, key))
                regions.append(dict(file=rel, kind=kind, key=key, start=s0, end=m.end(), body=body, line=line))
        else:
            kind = 'block' if m.group(1) else 'inline'
            key = m.group(1) or m.group(2)
            if stack:
                errs.append('%s:%d 嵌套标记（外层未闭合就出现 AUTO:%s）' % (rel, line, key))
            stack.append((kind, key, m.end()))
    for kind, key, s0 in stack:
        line = txt[:s0].count('\n') + 1
        errs.append('%s:%d 未闭合标记 AUTO:%s（缺 %s）' % (rel, line, key,
                    '<!--/AUTO:BLOCK-->' if kind == 'block' else '<!--/AUTO-->'))
    return regions, errs, txt

def cross_source():
    """R3：stats 必须与 数据_法术.py 实算一致"""
    errs = []
    st = load_stats()
    try:
        spec = importlib.util.spec_from_file_location('gen78', GEN)
        g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
        real = g.compute_stats()
    except Exception as e:
        return ['无法从 数据_法术.py 复算（%s）' % e]
    for k in ('total', 'active', 'C', 'tuple_count', 'group_count', 'A', 'B'):
        if st.get(k) != real[k]:
            errs.append('stats 与 数据_法术.py 不一致：%s json=%s 实算=%s（请先运行 生成_法术索引.py --stats）'
                        % (k, st.get(k), real[k]))
    return errs

def scan(verbose=False):
    kv = keys(); man = load_manifest(); errs = []; allregions = []
    # 1) 结构 + 清单
    per = {}
    for p in md_files():
        regions, ferrs, txt = parse_file(p)
        errs += ferrs
        allregions += regions
        for r in regions:
            per.setdefault(r['file'], []).append(r)
        # 值比对（仅结构正确时）
        for r in regions:
            if r['kind'] == 'inline':
                if r['key'] not in kv:
                    errs.append('%s:%d 未知键 AUTO:%s' % (r['file'], r['line'], r['key'])); continue
                if r['body'] != str(kv[r['key']]):
                    errs.append('%s:%d %s 期望 %s 实际 %s' % (r['file'], r['line'], r['key'], kv[r['key']], r['body']))
            else:
                try:
                    want = block_content(r['key'])
                except KeyError:
                    errs.append('%s:%d 未知块 id=%s' % (r['file'], r['line'], r['key'])); continue
                if r['body'].strip('\n') != want.strip('\n'):
                    errs.append('%s:%d BLOCK:%s 内容过期' % (r['file'], r['line'], r['key']))
    # 2) 清单：必需 key/次数/块
    for f, need in man.get('files', {}).items():
        if not osp.exists(osp.join(BASE, f)):
            errs.append('清单要求文件缺失：%s' % f); continue
        have = [r for r in allregions if r['file'] == f and r['kind'] == 'inline']
        cnt = {}
        for r in have:
            cnt[r['key']] = cnt.get(r['key'], 0) + 1
        for k, n in need.items():
            if cnt.get(k, 0) < n:
                errs.append('缺少必需标记 %s@%s（需 %d，实 %d）' % (k, f, n, cnt.get(k, 0)))
        for k in cnt:
            if k not in need:
                errs.append('清单外标记 %s@%s（未在清单登记）' % (k, f))
    for f, bids in man.get('blocks', {}).items():
        if not osp.exists(osp.join(BASE, f)):
            errs.append('清单要求文件缺失：%s' % f); continue
        got = {r['key'] for r in allregions if r['file'] == f and r['kind'] == 'block'}
        for bid in bids:
            if bid not in got:
                errs.append('缺少必需块 BLOCK id=%s@%s' % (bid, f))
    # 3) 跨源
    errs += cross_source()
    if verbose:
        print('标记 %d 处（内联 %d / 块 %d）| 清单文件 %d 个'
              % (len(allregions), sum(1 for r in allregions if r['kind'] == 'inline'),
                 sum(1 for r in allregions if r['kind'] == 'block'), len(man.get('files', {}))))
    return errs, allregions, kv

def do_check():
    errs, regions, kv = scan(verbose=True)
    if errs:
        print('❌ 文档计数检查失败 %d 项：' % len(errs))
        for e in errs[:60]:
            print('  -', e)
        if len(errs) > 60:
            print('  …（共 %d 项）' % len(errs))
        return 1
    print('✅ 文档计数 %d 处标记全部一致（结构/清单/跨源/数值 四项全过）' % len(regions))
    return 0

def do_write(yes):
    errs, regions, kv = scan(verbose=False)
    # 门禁：结构/清单/跨源/未知键 → 拒绝；仅"值过期"允许 --write 修复
    blocking = [e for e in errs if ('期望' not in e and '内容过期' not in e)]
    if blocking:
        print('❌ 拒绝 --write：存在结构/清单/跨源错误（%d 项，值过期不算）：' % len(blocking))
        for e in blocking[:10]:
            print('  -', e)
        return 1
    if errs:
        print('ℹ 有 %d 处值过期（结构完好），允许 --write 修复' % len(errs))
    changes = []
    for r in regions:
        if r['kind'] == 'inline':
            new = str(kv[r['key']])
        else:
            new = block_content(r['key'])
        if r['body'].strip('\n') != new.strip('\n'):
            changes.append((r, new))
    if not changes:
        print('✅ 无需修改（%d 处标记均最新）' % len(regions)); return 0
    maxc = max(len(n) for _, n in changes)
    print('将替换 %d 处标记区间（最大 %d 字符）：' % (len(changes), maxc))
    for r, new in changes[:20]:
        print('  %s:%d %s: %r → %r' % (r['file'], r['line'], r['key'], r['body'][:40], new[:40]))
    if not yes:
        print('\n（预览模式：未写入。确认请加 --yes）')
        return 0
    # 按文件从后往前替换，避免偏移
    byfile = {}
    for r, new in changes:
        byfile.setdefault(r['file'], []).append((r, new))
    for f, items in byfile.items():
        p = osp.join(BASE, f)
        txt = io.open(p, encoding='utf-8').read()
        for r, new in sorted(items, key=lambda x: -x[0]['start']):
            sep = '\n' if r['kind'] == 'block' else ''
            # task-105：块结束后保留一个空行（行 → 空行 → <!--/AUTO:BLOCK-->），避免表格吞掉收尾标记/后续段落
            endsep = '\n\n' if r['kind'] == 'block' else ''
            txt = txt[:r['start']] + sep + new + endsep + \
                ('<!--/AUTO:BLOCK-->' if r['kind'] == 'block' else '<!--/AUTO-->') + txt[r['end']:]
        io.open(p, 'w', encoding='utf-8', newline='').write(txt)
    print('已写入 %d 个文件' % len(byfile))
    errs2, _, _ = scan(verbose=False)
    if errs2:
        print('❌ 写后自检失败 %d 项：' % len(errs2))
        for e in errs2[:10]: print('  -', e)
        return 1
    print('✅ 写后自检通过')
    return 0

def do_list():
    errs, regions, kv = scan(verbose=False)
    man = load_manifest()
    print('=== AUTO 标记（%d 处）===' % len(regions))
    for r in regions:
        print('  %-26s :%-4d %-22s = %s' % (r['file'], r['line'],
              ('BLOCK:' + r['key']) if r['kind'] == 'block' else r['key'],
              ('%d 行' % r['body'].count('\n')) if r['kind'] == 'block' else r['body']))
    print('\n=== 清单要求 ===')
    for f, need in man.get('files', {}).items():
        print('  %-26s %s' % (f, ', '.join('%s×%d' % (k, v) for k, v in need.items())))
    for f, bids in man.get('blocks', {}).items():
        print('  %-26s BLOCK: %s' % (f, ', '.join(bids)))
    sus = []
    RE_PAIR = re.compile(r'<!--AUTO:(?:BLOCK id=[A-Za-z0-9_]+|[a-z_][a-z0-9_]*)-->.*?<!--/AUTO(?::BLOCK)?-->', re.S)
    PAT = re.compile(r'\d+\s*(条法术|条已命名|条可施放|个不同四元组|组同格|术式)')
    for p in md_files():
        for i, ln in enumerate(io.open(p, encoding='utf-8').read().split('\n'), 1):
            if ln.strip().startswith('|') or ln.strip().startswith('> ') or ln.strip().startswith('#'):
                continue
            # 行内含 AUTO：先剥掉标记区间，再扫剩余文本（R6）
            rest = RE_PAIR.sub('', ln) if 'AUTO' in ln else ln
            if PAT.search(rest):
                tag = '[行内部分已标记] ' if 'AUTO' in ln else ''
                sus.append((osp.relpath(p, BASE), i, (tag + rest.strip())[:100]))
    print('\n=== 疑似计数但未加标记：%d 处 ===' % len(sus))
    for f, i, ln in sus:
        print('  %-26s :%-4d %s' % (f, i, ln))
    print('\n检查：%s' % ('✅ 全过' if not errs else '❌ %d 项失败' % len(errs)))
    return 1 if errs else 0

def do_init():
    regs = []
    for p in md_files():
        r, e, _ = parse_file(p)
        if e:
            print('⚠ 结构问题：', e)
        regs += r
    man = {'files': {}, 'blocks': {}}
    for r in regs:
        if r['kind'] == 'inline':
            man['files'].setdefault(r['file'], {})
            man['files'][r['file']][r['key']] = man['files'][r['file']].get(r['key'], 0) + 1
        else:
            man['blocks'].setdefault(r['file'], []).append(r['key'])
    io.open(MANIFEST, 'w', encoding='utf-8', newline='').write(json.dumps(man, ensure_ascii=False, indent=1))
    print('已写清单 %s' % osp.relpath(MANIFEST, BASE))
    return 0

if __name__ == '__main__':
    a = sys.argv[1] if len(sys.argv) > 1 else '--check'
    if a == '--check': sys.exit(do_check())
    if a == '--write': sys.exit(do_write('--yes' in sys.argv))
    if a == '--list': sys.exit(do_list())
    if a == '--init': sys.exit(do_init())
    print('用法: --check | --write [--yes] | --list | --init'); sys.exit(2)
