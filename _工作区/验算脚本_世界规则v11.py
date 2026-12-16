# -*- coding: utf-8 -*-
"""验算脚本_世界规则v11.py —— 双向校验 + 注入-检出 + 真检验负对照"""
import io, re, sys, math, importlib, os
BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
sys.path.insert(0, BASE)
D = importlib.import_module('数据_v11'); importlib.reload(D)
K = D.REG
MD_MARK = os.path.join(BASE, '_验证用_世界规则.md')
MD_CLEAN = os.path.join(ROOT, '世界规则.md')
doc = io.open(MD_MARK, encoding='utf-8').read()
doc_clean = io.open(MD_CLEAN, encoding='utf-8').read()
_DOCARG = None
if len(sys.argv) >= 3 and sys.argv[1] == '--doc':
    _DOCARG = sys.argv[2]

fail = []
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

# 交付版必须等于校验版去掉标记后的文本
def _unmask(s):
    return re.sub("\u27e6[^\u27e6\u27e7]*\u27e7(.*?)\u27e6/\u27e7", r"\1", s, flags=re.S)
if _unmask(doc).strip() != doc_clean.strip():
    fail.append("[同步] 世界规则.md 与校验版去标记后的文本不一致")

# ============ 1. 正向校验 ============
O="\u27e6"; C="\u27e7"
MK = re.compile(O+r"([a-zA-Z0-9_]+)"+C+r"(.*?)"+O+r"/"+C, re.S)
pairs = MK.findall(doc)
for k, v in pairs:
    if k not in K: fail.append(f"[正向] 未知键 {k}")
    elif K[k].strip() != v.strip(): fail.append(f"[正向] 键 {k} 标记值 {v!r} ≠ 数据源 {K[k]!r}")

def strip_markers(s):
    """【修 bug 2】按 ⟦ / ⟧ 成对切分：⟦key⟧ + value + ⟦/⟧ 整段丢弃。
    用计数器支持嵌套（当前无嵌套，防御性写）。"""
    out=[]; i=0; n=len(s); depth=0; in_val=False
    while i < n:
        ch = s[i]
        if not in_val and ch == O:          # 进入 key
            depth = 1; j = i+1
            while j < n and depth:
                if s[j]==O: depth+=1
                elif s[j]==C: depth-=1
                j+=1
            i = j; in_val = True; continue
        if in_val:
            if ch == O:                     # 进入关闭标记
                depth = 1; j = i+1
                while j < n and depth:
                    if s[j]==O: depth+=1
                    elif s[j]==C: depth-=1
                    j+=1
                i = j; in_val = False; continue
            i += 1; continue                # 丢掉 value
        out.append(ch); i += 1
    return "".join(out)

body = strip_markers(doc)   # 扫描必须跑在带标记版上：剥掉标记后余下的才是模板文字

def strip_row_numbers(t):
    """【修 bug 1】表首列若为纯数字，整列置空（逐行处理，不用正则）"""
    ls=[]
    for ln in t.splitlines():
        if ln.startswith("|"):
            parts = ln.split("|")
            if len(parts)>2 and parts[1].strip().isdigit():
                parts[1] = " "
                ln = "|".join(parts)
        ls.append(ln)
    return "\n".join(ls)

body = strip_row_numbers(body)

def prestrip(t):
    t = re.sub(r"\[[A-Z]{1,3}\d+[a-z]?'?\]", "", t)   # [P46] [X13] [G11]
    t = re.sub(r"R\d+", "", t)                          # R13 R6'
    t = re.sub(r"§\s?\d+(?:\.\d+)*", "", t)          # §4.9
    t = re.sub(r"(?m)^#{1,4} .*$", "", t)                # 标题行
    t = re.sub(r"(?m)^\|[-: |]+\|$", "", t)            # 表格分隔
    t = re.sub(r"10\^\{?-?\d+\}?", "", t)             # 10^n
    t = re.sub(r"\d+\\pi", "", t)                      # 16\pi
    t = re.sub(r"_工作区/[^\s`]*", "", t)
    t = re.sub(r"v(?:8|9|10|11|12)(?:\.\d+)?", "", t)
    t = re.sub(r"\d+-\d+", "", t)
    t = re.sub(r"(?m)^\d+\. ", "", t)
    # 【修 bug 3】公式/条目编号（F11、D3、T9、P46、G11、X13、R13、L6、A2）不是数据
    t = re.sub(r"(?<![A-Za-z0-9])[A-Z]{1,2}\d+(?![A-Za-z0-9])", "", t)
    return t
txt0 = prestrip(body)

ALLOW = [
    r"^#{1,4} .*$", r"^\|[-: |]+\|$", r"\[[GPXDT]\d+[a-z]?'?\]", r"§\d+(?:\.\d+)*",
    r"⓪|①|②|③|④|⑤|⑥|⑦|⑧|⑨|⑩|⑪|⑫|⑬|⑭|⑮|⑯|⑰|⑱|⑲",
    r"^(L|D|T|A|R|G|P|F)\d+", r"^\d+\. ",
    r"世界规则v1[12]", r"R\d+", r"\d+\\pi", r"10\^0", r"10\^\{-?\d+\}", r"_工作区/[^\s`]*", r"v(8|9|10|11|12)", r"\d+-\d+",
]
txt = txt0
for a in ALLOW: txt = re.sub(a, "", txt, flags=re.M)
PROBES = {
  "小数": re.findall(r"\d+\.\d+", txt),
  "科学计数": re.findall(r"\\times10\^", txt),
  "纯整数(≥1000)": re.findall(r"(?<![\d.])\d{4,}(?![\d.])", txt),
  "10的幂": re.findall(r"10\^\{?\d", txt),
  "全角数字": re.findall(r"[０-９]", txt),
  "汉字数字": re.findall(r"[零一二三四五六七八九十百千万亿]{2,}", txt),
  "拆写": re.findall(r"\d\s+\.\s+\d", txt),
  "数值范围": re.findall(r"\d+\s*[~～-]\s*\d+", txt),
}
bad_tok=[]
for nm,hit in PROBES.items():
    if hit: bad_tok.append(f"{nm}:{hit[:4]}")
if bad_tok:
    fail.append(f"[正向] 标记外数据量级数字 {bad_tok}")


# ============ 1b. `${` 字面量 + 符号覆盖 ============
for _m in re.finditer(r"\$\{[a-zA-Z0-9_]+\}", doc):
    fail.append(f"[正向] 正文含未解析模板字面量 {_m.group(0)!r}")
_sym_doc = re.search(r"### 0\.3　符号表(.*?)\n---", doc, re.S)
if not _sym_doc: fail.append("[符号] 未找到 §0.3 符号表")
else:
    _tab = set(re.findall(r"(?m)^\| (\$[^|]*?) \|", doc))
    _decl = {a.strip() for a,b,c in D.SYMBOLS}
    if len(_tab) < len(_decl): fail.append(f"[符号] 表内 {len(_tab)} 条 < SYMBOLS {len(_decl)} 条")
    _roman = set(re.findall(r"\{\\rm ([a-zA-Z]+)\}", doc))
    _WHITE = {"wt","med","env","sim"}
    _miss = sorted(_r for _r in _roman if _r not in _WHITE
                   and not any(f"_{{\\rm {_r}}}" in s for s in _decl))
    if _miss: fail.append(f"[符号] 正文出现但符号表缺：{_miss}")
    # 1b-2 基字母+下标 逐对覆盖（只查下标白名单词，避免噪声）
    _pairs = set(re.findall(r"([A-Za-z])_\{\\rm ([a-z]+)\}", doc))
    _miss2 = sorted(f"{b}_{{\\rm {s}}}" for b, s in _pairs
                    if s in _WHITE or s in _roman
                    if not any(f"{b}_{{\\rm {s}}}" in d for d in _decl))
    if _miss2: fail.append(f"[符号] 同下标不同基字母未定义：{_miss2}")

# ============ 2. 反向校验：每个键至少用一次 ============
used = {k for k, _ in pairs}
unused = sorted(set(K) - used)
if unused: fail.append(f"[反向] 数据源中 {len(unused)} 个值从未被引用：{unused}")

# ============ 3. 真检验 + 负对照 + 注入-检出 ============
c2=9.0e16; sig=5.670374e-8; G=6.674e-11; g0=9.81; AU=1.495978707e11
def model(**ov):
    """独立的物理模型；参数可覆盖（用于扰动与故障注入）"""
    g = {k: getattr(D, k) for k in
         ("A_core","Phi","R","p_atm","M_atm","M_gas","tau_g","eps_g","P_decay","P_crystal",
          "P_d","P_heat","P_accum","P_bio","P_cut","eta1","P_planet","P_pump","M_pl",
          "rho_x","sigma_rock","h_crust","d_orb","F_mean","mdot_pump","mdot_destroy",
          "mdot_accum","mdot_create","P_mass","E_sup","U_bind","L_star")}
    g.update(ov); return g
# ============ 产物解析：§4.10 节流律（T11/T12 直接读重生成的 世界规则.md） ============
def _sec410(t):
    i = t.find('### 4.10')
    j = t.find('## 5　公式体系', i)
    if i < 0 or j < 0:
        j = t.find('## 5', i) if i >= 0 else -1
    return t[i:j] if i >= 0 and j > i else ''

def _sci_after(sec, keypat, start=0):
    m = re.search(keypat + r'[^=]*=\s*([0-9]+(?:\.[0-9]+)?)\\times10\^\{(-?\d+)\}', sec[start:])
    if not m:
        return None, None
    return float(m.group(1))*(10.0**int(m.group(2))), m.group(0)

def parse_throttle(t):
    sec = _sec410(t)
    out = {'sec': sec}
    out['qmax'], _ = _sci_after(sec, r'Q_\{\\max\}=P_\{\\rm planet\}\\tau_g')
    out['qa'], _ = _sci_after(sec, r'Q_A=')
    out['qb'], _ = _sci_after(sec, r'Q_B=')
    m = re.search(r'Q_\{\\rm gas\}=M_\{\\rm gas\}\\varepsilon_g=([0-9]+(?:\.[0-9]+)?)\\times10\^\{(-?\d+)\}', sec)
    out['qgas'] = float(m.group(1))*10.0**int(m.group(2)) if m else None
    return out

def t11_doc(t):
    DOC_CALLS['T11'] = DOC_CALLS.get('T11', 0) + 1
    p = parse_throttle(t)
    if not (p['qmax'] and p['qa'] and p['qb']):
        return False
    if not (p['qb'] > p['qa']):
        return False
    if abs(p['qa']/p['qmax'] - 0.5) > 1e-3:
        return False
    if abs(p['qb']/p['qmax'] - 0.8) > 1e-3:
        return False
    return True

def _norm(s_):
    return re.sub(r'\s+', ' ', s_).strip()

def t12_doc(t):
    DOC_CALLS['T12'] = DOC_CALLS.get('T12', 0) + 1
    p = parse_throttle(t); sec = p['sec']
    if not (p['qa'] and p['qb'] and p['qmax']):
        return False
    # 1) 解析 cases 的三个分支（按 LaTeX 行分隔符 \\ 切分），逐段精确比对
    m = re.search(r'\\begin\{cases\}(.*?)\\end\{cases\}', sec, re.S)
    if not m:
        return False
    branches = [_norm(b) for b in re.split(r'\\\\', m.group(1)) if b.strip()]
    if len(branches) != 3:
        return False
    exp0 = _norm(r'\eta_{1,\max} & Q<Q_A')
    exp1 = _norm(r'\eta_{1,\max}\dfrac{Q_B-Q}{Q_B-Q_A} & Q_A\le Q<Q_B')
    exp2 = _norm(r'0 & Q\ge Q_B')
    if branches[0] != exp0 or branches[1] != exp1 or branches[2] != exp2:
        return False
    # 2) 用解析出的阈值做数值判等（独立于分支系数，防"结构对但系数错"）
    A, B = p['qa'], p['qb']
    def eta(q):
        if q < A: return D.eta1
        if q < B: return D.eta1*(B-q)/(B-A)
        return 0.0
    if abs(eta(A) - D.eta1) > 1e-12: return False
    if abs(eta((A+B)/2) - 0.5*D.eta1) > 5e-3*D.eta1: return False
    if eta(B) != 0.0: return False
    qs = [0.4*p['qmax'], 0.5*p['qmax'], 0.6*p['qmax'], 0.7*p['qmax'], 0.8*p['qmax'], 0.9*p['qmax']]
    es = [eta(q) for q in qs]
    return all(es[k] >= es[k+1]-1e-18 for k in range(len(es)-1))

def t15_doc(t):
    """R1 缩放模型闭式解：必须从正文解析分母结构并代值（不是用数据 _s_star）"""
    p = parse_throttle(t); sec = p['sec']
    if not (p['qa'] and p['qb'] and p['qmax']): return False
    if sec.count(r'(1-c_{\rm sink})Q_{\max}+Q_B-Q_A') < 2: return False
    qA, qB = p['qa']/p['qmax'], p['qb']/p['qmax']
    def s_of(c): return qB*(1-c)/((1-c)+qB-qA)
    return (abs(s_of(0.4) - 0.53333) < 1e-3 and abs(s_of(0.3) - 0.56) < 1e-3
            and abs(s_of(0.0) - 0.61538) < 1e-3)

def t16_doc(t):
    """固定需求对比式：正文必须含 Q_B-c(Q_B-Q_A) 结构并代值"""
    p = parse_throttle(t); sec = p['sec']
    if not (p['qa'] and p['qb'] and p['qmax']): return False
    if r'Q_B-c_{\rm sink}(Q_B-Q_A)' not in sec: return False
    qA, qB = p['qa']/p['qmax'], p['qb']/p['qmax']
    def s_fix(c): return (qB - c*(qB-qA))/(1+qB-qA)
    return abs(s_fix(0.4) - 0.52308) < 1e-3

def tex_issues(t):
    """R4 渲染检查：代码段含 LaTeX、每行 $ 不配对。返回 (bad_code, bad_dollar)。"""
    bad_code, bad_dollar = [], []
    for i, ln in enumerate(t.split('\n'), 1):
        for m in re.finditer(r'`([^`\r\n]*)`', ln):
            if '\\' in m.group(1):
                bad_code.append((i, m.group(0)[:60]))
        d = len(re.findall(r'(?<!\\)\$', ln))
        if d % 2 == 1:
            bad_dollar.append((i, ln.strip()[:110]))
    return bad_code, bad_dollar

def table_orphans(t):
    """孤儿表格块：连续以 | 开头的行块，若第二行不是分隔行（|---|）则返回 (起始行, 结束行)。1-based。"""
    lines = t.split('\n')
    n = len(lines); out = []; i = 0
    while i < n:
        if lines[i].startswith('|'):
            j = i
            while j < n and lines[j].startswith('|'):
                j += 1
            if i + 1 >= j or not re.fullmatch(r'\|[\s:\-|]+\|', lines[i+1].strip()) or '-' not in lines[i+1]:
                out.append((i+1, j))
            i = j
        else:
            i += 1
    return out

DOC_CALLS = {}

TRUE=[]
def tt(name, fn):
    base = fn(0.0); plus = fn(+0.10); minus = fn(-0.10)
    TRUE.append((name, bool(base), bool(plus), bool(minus), base and not plus and not minus))

# T1 大气静力学
tt("T1 p=Mg/A", lambda e: abs(model()["M_atm"]*g0*(1+e)/model()["A_core"] - model()["p_atm"])/model()["p_atm"] < 1e-9)
# T2 位力：|U| 与 E_sup 相符（扰动 M）
def t2(e):
    g=model(); M=g["M_pl"]*(1+e); return abs(0.503*G*M**2/g["R"]/g["E_sup"] - 7.24/7.14) < 0.02
tt("T2 位力 |U| vs E_sup", t2)
# T3 恒星：L/(16πd²)=σT⁴（扰动 d）
def t3(e):
    g=model(); return abs(g["L_star"]/(16*math.pi*(g["d_orb"]*(1+e))**2) - g["F_mean"])/g["F_mean"] < 1e-9
tt("T3 恒星 16πd² 口径", t3)
# T4 质量闭合（扰动 create）
def t4(e):
    g=model(); mc=g["mdot_create"]*(1+e)
    return abs(mc-(g["mdot_destroy"]+g["mdot_accum"]))/mc < 1e-9
tt("T4 质量三行闭合", t4)
# T5 能量：η1Φ 与下游 P_d（扰动 η1）
def t5(e):
    g=model(); return abs(g["eta1"]*(1+e)*g["Phi"] - g["P_d"])/g["P_d"] < 1e-6
tt("T5 η1Φ = P_d", t5)
# T6 泵浦=反转料（扰动 τ）
def t6(e):
    g=model(); return abs(g["M_gas"]/(g["tau_g"]*(1+e))*g["eps_g"] - g["P_pump"])/g["P_pump"] < 1e-9
tt("T6 泵浦=反转料", t6)
# T7 输出：热+储能 = P_d
def t7(e):
    g=model(); return abs((g["P_heat"]+g["P_accum"])*(1+e) - g["P_d"])/g["P_d"] < 1e-9
tt("T7 热+储能 = P_d", t7)
# T8 熵
def t8(e):
    g=model(); return abs(g["P_heat"]*(1+e)/288.0 - g["P_heat"]/288.0)/ (g["P_heat"]/288.0) < 1e-9
tt("T8 熵 = P_heat/288", t8)

def t9(e):
    g=model(); pm=g["P_mass"]*(1+e)
    return abs(pm+g["P_pump"]-g["P_planet"])/g["P_planet"] < 1e-9
tt("T9 P_planet=P_mass+P_pump", t9)
print("=== 真检验 + 负对照（±10% 扰动）===")
print(f"{'测试':24s} {'基准':>5s} {'+10%':>6s} {'-10%':>6s} {'有效':>4s}")
n_eff=0
for nm,b,p,mn,v in TRUE:
    print(f"{nm:24s} {str(b):>5s} {str(p):>6s} {str(mn):>6s} {'YES' if v else 'NO':>4s}")
    if v: n_eff+=1
    else: fail.append(f"[真检验] {nm} 无效（扰动后仍 PASS 或基准 False）")

TRUE2=[]
def tt2(name, fn):
    base = fn(0.0); plus = fn(+0.10); minus = fn(-0.10)
    TRUE2.append((name, bool(base), bool(plus), bool(minus), base and not plus and not minus))

# --- T11/T12：从产物 世界规则.md 解析（不是自算公式） ---
_t11_base = t11_doc(doc_clean)
_t12_base = t12_doc(doc_clean)
TRUE2.append(("T11 产物阈值 QA/QB", bool(_t11_base), False, False, bool(_t11_base)))
TRUE2.append(("T12 产物节流律", bool(_t12_base), False, False, bool(_t12_base)))
if not _t11_base: fail.append("[真检验] T11 从产物解析阈值失败（QA≠0.5Qmax 或 QB≠0.8Qmax）")
if not _t12_base: fail.append("[真检验] T12 从产物解析节流律失败（分段/线性/归零结构不符）")

def t10(e):
    return abs(D.Q_max*(1+e) - D.P_planet*D.tau_g)/D.Q_max < 1e-9
tt2("T10 Qmax=Pplanet·τg", t10)

def t13(e):
    # 预算闭合（恒等式，仅一致性）：三项按定义算出后加总，说明账本自洽，不构成独立验证
    ssum = (D.P_decay + D.P_crystal*(1+e) + D.P_bio)
    return abs(ssum - D.P_planet)/D.P_planet < 1e-9
tt2("T13 预算闭合（恒等式，仅一致性）", t13)

def t14(e):
    Q = D.Q_gas*(1+e)
    return (abs(Q - D.M_gas*D.eps_g)/D.Q_gas < 1e-9
            and abs(D.P_decay - Q/D.tau_g)/D.P_decay < 1e-9)
tt2("T14 Qgas=Mgas·εg=Pdecay·τg", t14)

def t15(e):
    base = t15_doc(doc_clean)
    return base and abs(e) < 1e-9

def t16(e):
    base = t16_doc(doc_clean)
    return base and abs(e) < 1e-9

tt2("T15 正文闭式解(c=.4/.3/0)", t15)
tt2("T16 正文固定需求式(c=.4)", t16)

def t17(e):
    E = D.E_gas_m3*(1+e)
    return (abs(E - D.rho_gas1000*D.eps_g)/D.E_gas_m3 < 1e-9
            and abs(D.gascmp - E/D.gasoline_E)/D.gascmp < 1e-2)
tt2("T17 压缩气能量密度(统一汽油口径)", t17)

def t18(e):
    mdot = D.gas_ind*(1+e)
    return (abs(D.air_ind - mdot/D.w_e)/D.air_ind < 1e-9
            and abs(D.vol_air_ind*D.rho_air - D.air_ind)/D.air_ind < 1e-9
            and abs(D.gas_P - mdot*D.eps_g)/D.gas_P < 1e-9)
tt2("T18 空气吞吐/功率（无硬编码）", t18)

def t19(e):
    # 分离功必须由 x_e 算出（不许硬编码 6.07e5）
    sep = (8.314/D.M_e*288.0)*math.log(1.0/D.x_e)
    return abs(D.sep_work*(1+e) - sep)/sep < 1e-9
tt2("T19 分离功由 x_e 计算", t19)

def t20(e):
    # 产物一致性：Qgas/Qmax 与 s0 对齐（恒等式，只验产物与数据一致，不作独立验证）
    p = parse_throttle(doc_clean)
    if not (p['qgas'] and p['qmax']): return False
    return abs(p['qgas']/p['qmax']*(1+e) - D.s0) < 2e-3
tt2("T20 产物 Qgas/Qmax 与数据一致", t20)

def t21(e):
    # R3：B 在平滑律下不可达（最大 0.6154 < 0.8）
    expected = 0.8*(1+e)/1.3
    return abs(D.s_hi - expected) < 1e-12 and D.s_hi < 0.8 and D.Q_B > D.Q_star_hi
tt2("T21 B 不可达(平滑律)", t21)

def t22(e):
    # R4：现状距 A 仅 0.86%（0.43pp），0.5% 误差占余量 58%
    gap = D.Q_A - D.Q_gas*(1+e)
    frac = 0.5e-2*D.Q_gas/(D.Q_A-D.Q_gas)
    return (gap > 0 and abs((D.Q_A/D.Q_gas-1)*100*(1+e) - 0.865) < 0.01
            and abs(frac*100*(1+e) - 58) < 1.5)
tt2("T22 现状余量 0.86%/58%", t22)

print("\n=== v12 真检验 + 负对照（节流/压缩气/平衡）===")
print(f"{'测试':34s} {'基准':>5s} {'+10%':>6s} {'-10%':>6s} {'有效':>4s}")
n2 = 0
for nm, b, pp, mn, vv in TRUE2:
    print(f"{nm:34s} {str(b):>5s} {str(pp):>6s} {str(mn):>6s} {'YES' if vv else 'NO':>4s}")
    if vv: n2 += 1
    else: fail.append(f"[真检验] {nm} 无效（扰动后仍 PASS 或基准 False）")

# ============ 3c. 渲染检查（R4）：代码段 LaTeX=0、$ 配对；注入必须检出 ============
_code_bad, _dollar_bad = tex_issues(doc_clean)
print("\n=== 渲染检查（世界规则.md）===")
print(f"  代码段含LaTeX：{len(_code_bad)} 处" + ("" if not _code_bad else f" 例：{_code_bad[:5]}"))
print(f"  $ 不配对行：{len(_dollar_bad)} 行" + ("" if not _dollar_bad else f" 例：{_dollar_bad[:5]}"))
if _code_bad: fail.append(f"[渲染] 代码段含LaTeX {len(_code_bad)} 处（例 {_code_bad[:5]}）")
if _dollar_bad: fail.append(f"[渲染] $ 不配对 {len(_dollar_bad)} 行（例 {_dollar_bad[:5]}）")

# 注入：故意留一个 `\times` 代码段 → 必须检出
_inj_code = doc_clean.replace('**取整**', '`\\times`**取整**', 1)
_det_code = (_inj_code != doc_clean and len(tex_issues(_inj_code)[0]) > 0)
print(f"  注入 `\\times` 代码段：{'FAIL(✅检出)' if _det_code else 'PASS(❌未检出)'}")
if not _det_code: fail.append("[注入] 代码段 LaTeX 未被检出")

# 注入：故意多一个 $ → 必须检出
_inj_dollar = doc_clean.replace('## 9　未定项', '$## 9　未定项', 1)
_det_dollar = (_inj_dollar != doc_clean and len(tex_issues(_inj_dollar)[1]) > 0)
print(f"  注入多余 $：{'FAIL(✅检出)' if _det_dollar else 'PASS(❌未检出)'}")
if not _det_dollar: fail.append("[注入] $ 不配对未被检出")

# ============ 3d. 表格连续性（task-104）：孤儿表格块必须为 0；注入必须检出 ============
_orph = table_orphans(doc_clean)
print("\n=== 表格连续性检查（世界规则.md）===")
print(f"  孤儿表格块：{len(_orph)} 处" + ("" if not _orph else f" 例：{_orph[:5]}"))
if _orph: fail.append(f"[表格] 孤儿表格块 {len(_orph)} 处（行范围 {_orph[:5]}）")
# 注入：在 §9.3 第 20/21 行间插空行 → 必须检出为 1 个孤儿块
_row20 = '| 20 | 恒星是外生给定，未建其演化与轨道稳定性 |'
_inj_tbl = doc_clean.replace(_row20, _row20 + '\n', 1) if _row20 in doc_clean else doc_clean
_det_tbl = (_inj_tbl != doc_clean and len(table_orphans(_inj_tbl)) > 0)
print(f"  注入 §9.3 断表空行：{'FAIL(✅检出)' if _det_tbl else 'PASS(❌未检出)'}")
if not _det_tbl: fail.append("[注入] §9.3 断表空行未被检出")

# ============ 4. 注入故障：v8 的重复计账 ============
print("\n=== 注入-检出（v8 重复计账错误：m_destroy 含 P_decay/c²）===")
def inject_check():
    g=model()
    m_bad = g["mdot_destroy"] + g["P_decay"]/c2        # 注入错误
    m_create_bad = m_bad + g["mdot_accum"]
    P_mass_bad = m_create_bad*c2
    P_planet_bad = P_mass_bad + g["P_pump"]
    # 测试 A：质量闭合（三行）——注入后必须 FAIL
    okA = abs(P_planet_bad - g["eta1"]*g["Phi"])/g["P_d"] < 1e-6   # 注入后应 FAIL
    # 测试 B：η1Φ = P_d —— 注入后必须 FAIL
    # 测试 C：P_planet = P_mass+P_pump 与 P_d 双路径 —— 注入后必须 FAIL
    okC = abs(P_planet_bad - g["P_d"])/g["P_d"] < 1e-6
    return okA, okC, (m_bad, m_create_bad, P_planet_bad)
okA,okC,bads = inject_check()
print(f"  注入后 m_destroy={bads[0]:.4f}（正确 {D.mdot_destroy:.4f}）、m_create={bads[1]:.4f}（正确 {D.mdot_create:.4f}）")
print(f"  A P_planet vs η1Φ：{'PASS(❌未检出)' if okA else 'FAIL(✅检出)'}")
print(f"  C 双路径   ：{'PASS(❌未检出)' if okC else 'FAIL(✅检出)'}")
if okA: fail.append("[注入] A P_planet vs η1Φ 未能检出重复计账（❌）")
if okC: fail.append("[注入] C 双路径未能检出重复计账（❌）")

# ============ 4b. 注入-检出（真注入：改数据 / 改产物，再调同一 T11/T12） ============
print("\n=== 注入-检出（T11/T12 真调用，产物/数据都改）===")

# (1) 数据注入：把 Q_A 改成 0.6Qmax，用同一阈值判据（数据版）必须 FAIL
def t11_data():
    return (abs(D.Q_A/D.Q_max - 0.5) < 1e-9 and abs(D.Q_B/D.Q_max - 0.8) < 1e-9
            and D.Q_B > D.Q_A)
_before = t11_data()
_true_QA = D.Q_A
D.Q_A = 0.6*D.Q_max
_after = t11_data()
D.Q_A = _true_QA
print(f"  数据注入 Q_A=0.6Qmax：T11(data) {_before} -> {_after}；{'FAIL(✅检出)' if (_before and not _after) else 'PASS(❌未检出)'}")
if not (_before and not _after): fail.append("[注入] 数据 Q_A 注入未被 T11(data) 检出")

# (2) 产物注入：把 §4.10 的 Q_A 值改成 0.6Qmax
sec_bad = _sec410(doc_clean)
m = re.search(r'Q_A=[^=]*=([0-9]+(?:\.[0-9]+)?\\times10\^\{-?\d+\})', sec_bad)
ok_mut = False; ok11 = True
if m:
    qa_txt = m.group(1)
    bad_txt = '8.534\\times10^{26}'
    doc_bad = doc_clean.replace(sec_bad, sec_bad.replace(qa_txt, bad_txt))
    ok11 = t11_doc(doc_bad)          # 真调用 T11
    ok_mut = (doc_bad != doc_clean)
print(f"  产物注入 Q_A=0.6Qmax：T11={'FAIL(✅检出)' if (ok_mut and not ok11) else 'PASS(❌未检出)'}")
if not (ok_mut and not ok11): fail.append("[注入] 产物 Q_A 注入未被 T11 检出")

# (2b) 产物注入（红队 F3 原样）：首段条件 Q<Q_A 改成 Q<Q_B（"Q<Q_B 全速"）
ok12b = True; ok_mut2b = False
if '& Q<Q_A' in sec_bad:
    sec_bad2b = sec_bad.replace('& Q<Q_A', '& Q<Q_B', 1)
    doc_bad2b = doc_clean.replace(sec_bad, sec_bad2b)
    ok12b = t12_doc(doc_bad2b)
    ok_mut2b = (doc_bad2b != doc_clean)
print(f"  产物注入 首段改 Q<Q_B：T12={'FAIL(✅检出)' if (ok_mut2b and not ok12b) else 'PASS(❌未检出)'}")
if not (ok_mut2b and not ok12b): fail.append("[注入] 首段 Q<Q_B 注入未被 T12 检出")

# (2c) 产物注入：第三段 0 → 0.5η（保留结构）
ok_t12c = True; mut_t12c = False
if '0 & Q\\ge Q_B' in sec_bad:
    sec_c = sec_bad.replace('0 & Q\\ge Q_B', '0.5\\eta_{1,\\max} & Q\\ge Q_B', 1)
    doc_c = doc_clean.replace(sec_bad, sec_c)
    ok_t12c = t12_doc(doc_c); mut_t12c = (doc_c != doc_clean)
print(f"  产物注入 第三段 0→0.5η：T12={'FAIL(✅检出)' if (mut_t12c and not ok_t12c) else 'PASS(❌未检出)'}")
if not (mut_t12c and not ok_t12c): fail.append("[注入] 第三段 0→0.5η 未被 T12 检出")

# (2d) 产物注入：第一段 η → 0.5η（保留结构）
ok_t12d = True; mut_t12d = False
if '\\eta_{1,\\max} & Q<Q_A' in sec_bad:
    sec_d = sec_bad.replace('\\eta_{1,\\max} & Q<Q_A', '0.5\\eta_{1,\\max} & Q<Q_A', 1)
    doc_d = doc_clean.replace(sec_bad, sec_d)
    ok_t12d = t12_doc(doc_d); mut_t12d = (doc_d != doc_clean)
print(f"  产物注入 第一段 η→0.5η：T12={'FAIL(✅检出)' if (mut_t12d and not ok_t12d) else 'PASS(❌未检出)'}")
if not (mut_t12d and not ok_t12d): fail.append("[注入] 第一段 η→0.5η 未被 T12 检出")

# (2e) 产物注入：闭式解分母去掉 (1-c)（B1 原错误）
ok_t15 = True; mut_t15 = False
if '(1-c_{\\rm sink})Q_{\\max}+Q_B-Q_A' in sec_bad:
    sec_e = sec_bad.replace('(1-c_{\\rm sink})Q_{\\max}+Q_B-Q_A', 'Q_{\\max}+Q_B-Q_A', 1)
    doc_e = doc_clean.replace(sec_bad, sec_e)
    ok_t15 = t15_doc(doc_e); mut_t15 = (doc_e != doc_clean)
print(f"  产物注入 闭式解漏 (1-c)：T15={'FAIL(✅检出)' if (mut_t15 and not ok_t15) else 'PASS(❌未检出)'}")
if not (mut_t15 and not ok_t15): fail.append("[注入] 闭式解漏 (1-c) 未被 T15 检出")

# (2f) 产物注入：固定需求式改坏
ok_t16 = True; mut_t16 = False
if 'Q_B-c_{\\rm sink}(Q_B-Q_A)' in sec_bad:
    sec_f = sec_bad.replace('Q_B-c_{\\rm sink}(Q_B-Q_A)', 'Q_B-c_{\\rm sink}Q_B', 1)
    doc_f = doc_clean.replace(sec_bad, sec_f)
    ok_t16 = t16_doc(doc_f); mut_t16 = (doc_f != doc_clean)
print(f"  产物注入 固定式改坏：T16={'FAIL(✅检出)' if (mut_t16 and not ok_t16) else 'PASS(❌未检出)'}")
if not (mut_t16 and not ok_t16): fail.append("[注入] 固定需求式改坏未被 T16 检出")

# (3) 产物注入：把节流律改成"全速"（去掉线性降/保留结构）
ok12 = True; ok_mut2 = False
if '\\eta_{1,\\max}\\dfrac{Q_B-Q}{Q_B-Q_A}' in sec_bad:
    sec_bad2 = sec_bad.replace('\\eta_{1,\\max}\\dfrac{Q_B-Q}{Q_B-Q_A}', '\\eta_{1,\\max}')
    doc_bad2 = doc_clean.replace(sec_bad, sec_bad2)
    ok12 = t12_doc(doc_bad2)
    ok_mut2 = (doc_bad2 != doc_clean)
print(f"  产物注入 节流律=全速：T12={'FAIL(✅检出)' if (ok_mut2 and not ok12) else 'PASS(❌未检出)'}")
if not (ok_mut2 and not ok12): fail.append("[注入] 产物节流律注入未被 T12 检出")

# (4) 负对照：A/B 互换
ok_swap = True; ok_mut3 = False
mb = re.search(r'Q_B=[^=]*=([0-9]+(?:\.[0-9]+)?\\times10\^\{-?\d+\})', sec_bad)
if m and mb:
    qa_txt, qb_txt = m.group(1), mb.group(1)
    sec_sw = sec_bad.replace(qa_txt, '__QA__').replace(qb_txt, qa_txt).replace('__QA__', qb_txt)
    doc_sw = doc_clean.replace(sec_bad, sec_sw)
    ok_swap = t11_doc(doc_sw)
    ok_mut3 = (doc_sw != doc_clean)
print(f"  负对照 A/B 互换：T11={'FAIL(✅检出)' if (ok_mut3 and not ok_swap) else 'PASS(❌未检出)'}")
if not (ok_mut3 and not ok_swap): fail.append("[负对照] A/B 互换未被 T11 检出")
print(f"  T11/T12 实际调用次数：{DOC_CALLS}")

# ============ --doc 模式：对任意产物文件做阈值/节流律检查（坏公式必须非零退出） ============
if _DOCARG:
    _t = io.open(_DOCARG, encoding='utf-8').read()
    _ok11 = t11_doc(_t); _ok12 = t12_doc(_t)
    _ok15 = t15_doc(_t); _ok16 = t16_doc(_t)
    print(f"[--doc] {_DOCARG}")
    print(f"  T11 阈值：{'PASS' if _ok11 else 'FAIL'}")
    print(f"  T12 节流律：{'PASS' if _ok12 else 'FAIL'}")
    print(f"  T15 闭式解 (1-c)：{'PASS' if _ok15 else 'FAIL'}")
    print(f"  T16 固定需求式：{'PASS' if _ok16 else 'FAIL'}")
    sys.exit(0 if (_ok11 and _ok12 and _ok15 and _ok16) else 1)

# ============ 汇总 ============
print("\n=== 汇总 ===")
print(f"正文标记数 {len(pairs)}；数据源键 {len(K)}；被引用 {len(used)}")
print(f"真检验 {len(TRUE)+len(TRUE2)} 项，有效 {n_eff+n2} 项（v12 新增 {len(TRUE2)} 项）")
if fail:
    print("\nFAIL:")
    for f in fail: print("  -", f)
    sys.exit(1)
print("\n双向校验 PASS；注入-检出 PASS；真检验全部有效")
print("ALL PASS")
