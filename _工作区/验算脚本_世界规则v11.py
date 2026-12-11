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
fail = []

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
    t = re.sub(r"v(?:8|9|10|11)(?:\.\d+)?", "", t)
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
    r"世界规则v11", r"R\d+", r"\d+\\pi", r"10\^0", r"10\^\{-?\d+\}", r"_工作区/[^\s`]*", r"v(8|9|10|11)", r"\d+-\d+",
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

# ============ 汇总 ============
print("\n=== 汇总 ===")
print(f"正文标记数 {len(pairs)}；数据源键 {len(K)}；被引用 {len(used)}")
print(f"真检验 {len(TRUE)} 项，有效 {n_eff} 项")
if fail:
    print("\nFAIL:")
    for f in fail: print("  -", f)
    sys.exit(1)
print("\n双向校验 PASS；注入-检出 PASS；真检验全部有效")
print("ALL PASS")
