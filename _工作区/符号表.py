# -*- coding: utf-8 -*-
"""符号表单一数据源：生成 §0 表 + 校验全文覆盖 + 22 术式人话说明注入。
所有 LaTeX 字符串一律 raw（本文件曾因非 raw 字符串把 \\t/\\a/\\r 变成控制字符，已修）。
用法：python _工作区/符号表.py  |  --check 只校验
"""
import io, re, sys

MD = '法术术式.md'
BEGIN = '<!-- SYMBOLS:BEGIN -->'
END = '<!-- SYMBOLS:END -->'

SYMBOLS = [
 # ---- 接口与输入/输出向量 ----
 (r'\mathcal{I}', r'术式输入向量（6 槽：$\Phi_g,M_c,C_a,S_b,G_t,\Psi_l$，未用槽填 0）', '—', '§1', '本轮新增'),
 (r'\mathcal{O}', r'术式输出向量（6 槽：$P,t,x,A_w,\mathcal{E},\varepsilon$）', '—', '§1', '本轮新增'),
 (r'\mathcal{E}', r'**释放形式枚举** A1 热 / A2 逆向搬热 / A3 光 / A4 力 / A5 电磁 / A6 化质 / A7 溶剂 / A8 法则；输出向量第 5 槽', '—', '§1', '本轮新增'),
 (r'\Phi', r'元素气能量流（canon 主符号，法术层沿用）', 'W', '§0', 'canon'),
 (r'\Phi_g', r'经 T01 提取的可引气能量流（**能量**，W）。§1 输入槽用通气量 $V$ 表示，换算 $\Phi_g=\eta_{\rm ext}V\times6.17$ W', 'W', '§1', '本轮新增'),
 (r'\Phi_{\rm coh}', r'经 T02 定相与赋性后的相干束（第二级能量流）', 'W', '§1', '本轮新增'),
 # ---- 效率族 ----
 (r'\eta', r'效率族总称（具体见各 $\eta_{*}$）', '—', '§1', '本轮新增'),
 (r'\eta_1', r'canon 的世界总效率（元素力→可用功率），本文不重定义', '—', '—', 'canon'),
 (r'\eta_{\rm ext}', r'T01 提取率：进气元素气被转化为 $\Phi_g$ 的比例', '—', '§3 T01', '本轮新增'),
 (r'\eta_{\rm ph}', r'T02 定相效率：定相与赋性的能量保持率', '—', '§3 T02', '本轮新增'),
 (r'\eta_{\rm attr}', r'赋性转换效率：请求通道 ↔ 目标/介质通道不同时的损耗（0.80）', '—', '§3 T02', 'canon 常量（G9）'),
 (r'\eta_{\rm out}', r'释放级输出效率（T04–T08 各自标定）', '—', '§3 T04', '本轮新增'),
 (r'\eta_e', r'**T07 电效率**：$\Phi_{\rm coh}$ 转成电功率的比例，$\in[0.3,0.7]$', '—', '§3 T07', '本轮新增'),
 (r'\eta_m', r'T06 机械推进效率（$F=2\eta_mP/v_e$ 中的 $\eta_m$）', '—', '§3 T06', '本轮新增'),
 (r'\eta_{\rm conv}', r'**荧光下转换量子效率**（出射可见光子数 / 入射紫外光子数）：普通档 $0.6$–$0.8$；量子切割档见 $\eta_{\rm conv}^{\rm QC}$', '—', '§3 T05', '本轮新增'),
 (r'\eta_E', r'**单光子能量比** $\lambda_{\rm vis}/\lambda_{\rm UV}\approx0.053$；能量效率 $=\eta_{\rm conv}\eta_E$', '—', '§3 T05', '本轮新增'),
 (r'\lambda_{\rm vis}', r'荧光下转换后的可见光波长，$\in[400,700]$ nm（模式 B）', 'nm', '§3 T05', '本轮新增'),
 # ---- 输入槽 ----
 (r'M_c', r'晶体质量（第二输入槽；蓄放/过载用）', 'g', '§1', '本轮新增'),
 (r'C_a', r'赋性通道选择（G9 四通道之一，或留空＝无赋性态）', '—', '§1', '本轮新增'),
 (r'S_b', r'承载型签名（六型 A0/A1/A2/B/C/D/E 的组合）', '—', '§1', '本轮新增'),
 (r'G_t', r'目标位置/身份（目标锁定用）', 'm', '§1', '本轮新增'),
 (r'\Psi_l', r'**语言编码参数向量**（息律语/谐振语/晶纹语各自的一套参数），§1 第 6 输入槽', '—', '§1', '本轮新增'),
 # ---- 主物理量 ----
 (r'V', r'通气量（T01 输入）；亦作体积', 'L/s 或 L', '§3 T01', '本轮新增'),
 (r'n_e', r'元素气数密度（39 ppm 基准 ⇒ $10^{21}$ m⁻³）', 'm⁻³', '§3 T01', '本轮新增'),
 (r'n_{e0}', r'基准数密度 $10^{21}$ m⁻³', 'm⁻³', '§3 T01', 'canon'),
 (r'x', r'长度尺度：束斑直径或作用距离', 'm', '§3 T03', '本轮新增'),
 (r'A_w', r'面积尺度：面状/罩状输出的覆盖面积', 'm²', '§3 T03', '本轮新增'),
 (r'P', r'功率（热/光/力/电/冷各释放形式的主量）', 'W', '§3 T04', '本轮新增'),
 (r'P_i', r'阵联第 $i$ 路单元的输出功率', 'W', '§3 T16', '本轮新增'),
 (r'P_{\rm cmd,max}', r'F14 指令峰值功率上限（$=p_{\max}A_{\rm face}$）', 'W', '§3 T04', 'canon'),
 (r'P_{\rm thermal}', r'散热允许的连续功率（静风/强制风/水冷三档）', 'W', '§3 T04', 'canon'),
 (r'P_{\rm body}', r'施法者自身代谢可支撑的功率（canon 无公式，「待裁定」）', 'W', '§3 T04', '待裁定'),
 (r'p_{\max}', r'单位面积最大可释放功率 $5.1\times10^{7}$', 'W/m²', '§3 T04', 'canon'),
 (r'p_{\rm crit}', r'**反噬阈值** $1.02\times10^{7}$（$=0.2p_{\max}$）：$P/x^2\ge p_{\rm crit}$ 且持续 ≥10 ms 即反噬', 'W/m²', '§3 T04', '本轮新增'),
 (r'p', r'压力（流体/容器内压）', 'Pa', '§4.1', '本轮新增'),
 (r'T', r'温度', 'K', '§3 T04', '本轮新增'),
 (r'E', r'能量；亦见 $E/V$（能量密度）', 'J', '§3 T04', '本轮新增'),
 (r'E_n', r'**晶体储能**（第 $n$ 阶晶体的可释放能量，canon 表）', 'J', '§3 T17', 'canon'),
 (r'\dot m_m', r'**T09 材料质量流量**', 'kg/s', '§3 T09', '本轮新增'),
 (r'F', r'力（T06 输出）', 'N', '§3 T06', '本轮新增'),
 (r'F_{\max}', r'单台装置的最大持续推力', 'N', '§3 T06', '本轮新增'),
 (r'v_e', r'T06 排气速度（100 m/s）', 'm/s', '§3 T06', '本轮新增'),
 (r'U', r'电压（T07 上限 $10^{4}$ V）', 'V', '§3 T07', '本轮新增'),
 (r'I', r'电流', 'A', '§3 T07', '本轮新增'),
 (r'k', r'过载倍数（$P/P_{\rm thermal}$，上限 $k_{\max}=403.8$）', '—', '§1.1', '本轮新增'),
 (r'k_{\max}', r'过载倍数上限 403.8', '—', '§1.1', 'canon'),
 (r'k_d', r'决策链长：换掉它会改变输出形式/空间/目标的环节数', '—', '§1.1', '本轮新增'),
 (r'N_{\rm mech}', r'**机制数（术式总数）**：v8 为 22。表示"多少种术式"，与 §3 T16 的阵联单元数 $N$ 不是一回事', '—', '§11', '本轮新增'),
 (r'N', r'阵联单元数（仅 §3 T16 语境；$N\in[2,64]$）。canon 的 N（粒子数）不在此列', '—', '§3 T16', '本轮新增'),
 (r'\lambda', r'波长（29.038 nm 相干群）', 'm', '§3 T03', 'canon'),
 (r'\lambda_{\rm rel}', r'相对论修正波长 $2.9038\times10^{-8}$', 'm', '§3 T03', 'canon'),
 (r'\Delta', r'差值/增量（如 $\Delta p$、$\Delta T$）', '视语境', '§4.1', '本轮新增'),
 (r'\Delta p', r'压差', 'Pa', '§4.1', '本轮新增'),
 (r'\varphi_{\rm ref}', r'参考相位（T02 锁相基准）', 'rad', '§3 T02', '本轮新增'),
 (r'\theta', r'角度；亦作"参数向量"泛指', 'rad', '§3 T03', '本轮新增'),
 (r'\tau', r'时间常数（如引信 $\tau$）', 's', '§3 T04', '本轮新增'),
 (r'\tau_g', r'基态寿命 915 年（canon）', 'y', '§3 T04', 'canon'),
 (r'\sigma', r'**T10 准入签名** $\sigma\in\{0,1\}$（0=不匹配，1=匹配）。**此符号在本文件只有这一义**；不做面密度/应力用', '—', '§3 T10', '本轮新增'),
 (r'\gamma', r'比热比（气体）', '—', '§4.1', '本轮新增'),
 (r'\pi', r'圆周率', '—', '§3 T03', '本轮新增'),
 (r'\varepsilon', r'**相对公差**（§1 输出容差，单位 %）。**注**：canon `世界规则.md` §0.3 的 $\varepsilon$ 是**表面发射率**，本文档不用该义', '%', '§1', '本轮新增'),
 (r'COP', r'制冷性能系数（冷量/输入功）', '—', '§3 T08', '本轮新增'),
 (r'f', r'函数记法 $f:\mathcal{I}\to\mathcal{O}$', '—', '§0', '本轮新增'),
 (r'\mathbf r', r'空间位置矢量', 'm', '§11', '本轮新增'),
 (r'\mathbf F', r'力场（矢量）', 'N', '§11', '本轮新增'),
 (r'i', r'索引（$T_{i_1}$、$P_i$）', '—', '§0', '本轮新增'),
 (r'a', r'加速度', 'm/s²', '§3 T06', '本轮新增'),
 (r'b', r'下标：承载型 $S_b$', '—', '§1', '本轮新增'),
 (r'c', r'**光速** $2.998\times10^{8}$（G13 用）；亦作下标 $M_c$（晶体）；$\mathfrak{c}$ 为连续统基数（§11）', 'm/s', '§3 T23', 'canon'),
 (r'd', r'下标 $k_d$（决策链长）', '—', '§1.1', '本轮新增'),
 (r'e', r'下标 $n_e$/$v_e$/$\eta_e$', '—', '§3 T01', '本轮新增'),
 (r'g', r'下标 $\Phi_g$（气态）', '—', '§1', '本轮新增'),
 (r'l', r'下标 $\Psi_l$（语言）', '—', '§1', '本轮新增'),
 (r'm', r'**质量**（G13 $E=mc^2$）；亦作下标 $\eta_m$/$\dot m_m$', 'kg', '§3 T06', '本轮新增'),
 (r't', r'时间；亦为输出向量第 2 槽（持续时间）', 's', '§3 T06', '本轮新增'),
 (r'v', r'速度（见 $v_e$）', 'm/s', '§3 T06', '本轮新增'),
 (r'w', r'下标 $A_w$（面积宽度）', '—', '§3 T03', '本轮新增'),
 # ---- 复合下标 ----
 (r'_{\rm attr}', r'下标：赋性（attribution）', '—', '§3 T02', '本轮新增'),
 (r'_{\rm body}', r'下标：施法者身体', '—', '§3 T04', '本轮新增'),
 (r'_{\rm cmd}', r'下标：指令（command）', '—', '§3 T04', '本轮新增'),
 (r'_{\rm coh}', r'下标：相干（coherent）', '—', '§1', '本轮新增'),
 (r'_{\rm cool}', r'下标：制冷（cooling）', '—', '§3 T08', '本轮新增'),
 (r'_{\rm crit}', r'下标：临界（critical）', '—', '§3 T04', '本轮新增'),
 (r'_{\rm elec}', r'下标：电（electric）', '—', '§3 T07', '本轮新增'),
 (r'_{\rm ext}', r'下标：提取（extraction）', '—', '§3 T01', '本轮新增'),
 (r'_{\rm in}', r'下标：输入（input）', '—', '§1', '本轮新增'),
 (r'_{\rm max}', r'下标：上限', '—', '§3 T04', '本轮新增'),
 (r'_{\rm min}', r'下标：下限', '—', '§3 T04', '本轮新增'),
 (r'_{\rm out}', r'下标：输出（output）', '—', '§3 T04', '本轮新增'),
 (r'_{\rm ph}', r'下标：相位（phase）', '—', '§3 T02', '本轮新增'),
 (r'_{\rm ref}', r'下标：参考（reference）', '—', '§3 T02', '本轮新增'),
 (r'_{\rm rel}', r'下标：相对论（relativistic）', '—', '§3 T03', '本轮新增'),
 (r'_{\rm thermal}', r'下标：散热（thermal）', '—', '§3 T04', '本轮新增'),
 (r'_{\rm total}', r'下标：总量（total）', '—', '§5', '本轮新增'),
 (r'_{\rm useful}', r'下标：有用（useful）', '—', '§11', '本轮新增'),
 (r'_{\rm face}', r'下标：面（face），见 $A_{\rm face}$', '—', '§3 T04', 'canon'),
 (r'A_{\rm face}', r'F14 中法器/晶体可用的受控面面积', 'm²', '§3 T04', 'canon'),
 (r'_{\rm hc}', r'下标：热传导（heat conduction）', '—', '§3 T04', '本轮新增'),
 (r'_{\rm kP}', r'下标：过载×功率组合', '—', '§3 T18', '本轮新增'),
 (r'_{\rm mP}', r'下标：质量×功率组合', '—', '§3 T18', '本轮新增'),
 (r'_{\rm UV}', r'下标：紫外（$\lambda_{\rm UV}=29.038$ nm）', '—', '§3 T05', 'canon'),
 (r'_{\rm uv}', r'下标：紫外（同 $_{\rm UV}$，正文小写用法）', '—', '§3 T05', 'canon'),
 (r'_{\rm QC}', r'上标：量子切割（quantum cutting），$\eta_{\rm conv}^{\rm QC}\in[1.6,2.0]$', '—', '§3 T05', '本轮新增'),
 (r'\eta_cP', r'**质量转换项**（T23 造物）：$\eta_c$ 为质量转换效率（$\approx0.5$），$\dot m=\eta_cP/c^2$', '—', '§3 T23', '本轮新增'),
 (r'\dot m', r'**质量生成速率**（T23 造物输出，与 T09 的 $\dot m_m$ 材料流量区分）', 'kg/s', '§3 T23', '本轮新增'),
 (r'P_{\rm mass}', r'canon 全球质量生成功率 $2.48\times10^{16}$ W（$=0.276\ \mathrm{kg/s}\times c^2$）', 'W', '§3 T23', 'canon'),
 (r'mc^2', r'质能项：单位质量对应的能量（G13 $E=mc^2$，$=8.99\times10^{16}$ J/kg）', 'J/kg', '§3 T23', 'canon'),
 (r'\eta_{\rm rec}', r'**T24 回能效率**：光 0.3–0.6（29 nm 共振）/ 电 0.6–0.9 / 磁 0.5–0.8；**不受 Carnot 限制**（输入是有序能）', '—', '§3 T24', '本轮新增'),
 (r'T_0', r'环境温度（Carnot 上限 $1-T_0/T$ 中的冷端，取 288 K）', 'K', '§3 T24', '本轮新增'),
 (r'T_0', r'环境温度（Carnot 上限 $1-T_0/T$ 中的冷端，取 288 K）', 'K', '§3 T24', '本轮新增'),
 (r'P_d', r'canon 行星总释放功率 $4.93\times10^{16}$ W', 'W', '§11', 'canon'),
 (r'A_{\rm array}', r'**战阵阵面面积**（T25：$P=p\,A_{\rm array}$ 中的 $A$），$\in[0.1,10^{5}]$ m²', 'm²', '§3 T25', '本轮新增'),
 (r'E_{\rm TNT}', r'TNT 当量能量（1 kg = $4.184\times10^{6}$ J；1 t = $4.184\times10^{9}$ J；1 Mt = $4.184\times10^{15}$ J）', 'J', '§11', '本轮新增'),
 (r'E_{\rm TNT}', r'TNT 当量能量（1 kg = $4.184\times10^{6}$ J；1 t = $4.184\times10^{9}$ J；1 Mt = $4.184\times10^{15}$ J）', 'J', '§11', '本轮新增'),
 (r'\eta_{\rm chaos}', r'canon 的混沌能→元素力效率上限 $1.30319\times10^{-6}$（法师版本只会更低）', '—', '§3 混沌转换术', 'canon'),
 # ---- 运算符（合并为一行） ----
 (r'\text{（见下）}', r'**运算符与记法**：$\times$ 乘、$\cdot$ 点乘、$\le$/$\ge$ 量程开闭、$\approx$ 约等于、$\pm$ 容差、$\in$ 属于、$\to$ 映射、$\sum$ 求和、$\max$/$\min$ 取极值、$\langle\ \rangle$ 有序链、$\dot{}$ 时间导数、$\ne$ 不等、$\iff$ 当且仅当、$\mathfrak{c}$ 连续统基数', '—', '全文', '排版'),
 # ---- 单位 ----
 (r'\mathrm{eV}', r'电子伏特', 'eV', '§3 T05', '单位'),
 (r'\mathrm{bar}', r'巴（$10^{5}$ Pa）', 'bar', '§4.1', '单位'),
 (r'\frac{E}{V}', r'能量密度（判爆阈值 123 J/L 的左边量）', 'J/L', '§4.1', '本轮新增'),
]

def gen_table():
    L = [BEGIN, '', '| 符号 | 含义 | 单位 | 首次出现 | 来源 |', '|---|---|---|---|---|']
    for sym, mean, unit, sec, origin in SYMBOLS:
        L.append('| $%s$ | %s | %s | %s | %s |' % (sym, mean, unit, sec, origin))
    L += ['', END]
    return '\n'.join(L)

SECTION_HEAD = (
 '## 0　符号表（单一数据源生成，带覆盖校验）\n\n'
 '> **与 canon 的分工**：`世界规则.md` §0.3 已定义的符号（$\\Phi$、$\\eta_1$、$p_{\\max}$、$P_{\\rm thermal}$、$k_{\\max}$、'
 '$\\lambda_{\\rm rel}$、$n_{e0}$、$\\tau_g$、F14/F25 等）在此**只标"canon"并给出法术层用法**，定义以 canon 为准；'
 '本表只新增法术层符号（标「本轮新增」）。\n'
 '> **生成方式**：由 `_工作区/符号表.py` 的 `SYMBOLS` 数据结构生成（不手写）；同脚本带**覆盖校验**——'
 '正文出现表内没有的符号即非零退出。\n'
 '> **其他文件**：[`法术分类学.md`](法术分类学.md) 与 [`法术体系/`](法术体系/) 各条目**不另建符号表**，一律引用本表。\n\n')

TYPO = set(r'''left right big Big bigg Bigg , ; ! : quad qquad displaystyle text textrm mathrm mathbf mathcal mathfrak tfrac frac dfrac sqrt cdot cdots ldots dots vdots ddots hline mid parallel sim simeq propto rm approx ge le in to sum max min pm ne iff langle rangle times cdot dots qquad sim
'''.split())

def tokens_of(latex):
    b = re.sub(r'\\(text|mathrm|textrm|mathbf)\{[^{}]*\}', ' ', latex)
    out = set()
    for m in re.finditer(r'\\([a-zA-Z]+)', b):
        c = m.group(1)
        if c not in TYPO:
            out.add('\\' + c)
    b2 = re.sub(r'\\[a-zA-Z]+', ' ', b)
    for m in re.finditer(r'[A-Za-z]{2,}', b2):
        out.add(m.group(0))
    b3 = re.sub(r'[A-Za-z]{2,}', ' ', b2)
    for m in re.finditer(r'[A-Za-z]', b3):
        out.add(m.group(0))
    # \mathrm{...} 内的连续大写（如 eV 若写成 \mathrm{eV}）
    for m in re.finditer(r'\\mathrm\{([^{}]*)\}', latex):
        inner = m.group(1)
        if inner and re.fullmatch(r'[A-Za-z]{2,}', inner):
            out.add(inner)
    return out

def collect(text):
    spans = []
    for m in re.finditer(r'\$\$(.+?)\$\$', text, re.S):
        spans.append(m.group(1))
    for m in re.finditer(r'(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)', text, re.S):
        spans.append(m.group(1))
    t = set()
    for sp in spans:
        t |= tokens_of(sp)
    return t

def check(text):
    allowed = set()
    for row in SYMBOLS:
        allowed |= tokens_of(row[0])
    allowed |= TYPO
    found = collect(text)
    return sorted(found - allowed), sorted(allowed - found - TYPO)

FUNC = {
 'T01': (r'把周围的元素气吸进来、变成可用的能量流', '供能', r'点火前的取气；法阵进气口；三档功率（0.054/300/0.19 W）都从这里出'),
 'T02': (r'给能量流定相位、选一条赋性通道（火/水/土/风）', '赋性', r'决定这条链走哪个通道；通道与第 4 环释放形式不匹配时赋性效率降到 0.80、输出偏 20%'),
 'T03': (r'把发散的气束压成指定的点、线、面或罩子——决定打出去是点、线、面还是罩', '成形', r'焊接的点束、切割的细线、护壁的面、火球的球'),
 'T04': (r'把束里的能量变成热——加热、熔融、点燃', '释放', r'熔接、热爆球、退火、地热钻井'),
 'T05': (r'模式 A 出 29 nm 深紫外（<1 mm 射程）；模式 B 经荧光剂下转换成 400–700 nm 可见光（普通档 3–4% 效率 / 量子切割档 9–11%）', '释放', r'模式 A：验质、光刻、短距激发；模式 B：照明、信号灯、夜间作业'),
 'T06': (r'把束里的能量变成推力——吹、推、压', '释放', r'推风、引射、气力输送、鼓风、卷扬（浮力另有其法，不靠本术）'),
 'T07': (r'把束里的能量变成电流与电压——通电、放电、加热导体', '释放', r'电脉冲、电阻探矿、解冻、电镀、电泳'),
 'T08': (r'把热从目标搬走，让它变冷甚至结冰——没有更热的热汇时输出为 0', '释放', r'冷存、冷凝球、冷库、冻干；**必须先有热汇（≥288 K）**'),
 'T09': (r'把砂、水、矿粉等实物送进法术里当工质或熔剂', '成形', r'熔接的熔剂、岩封的岩粉、湿幕的水、酸蚀的酸液、排渣'),
 'T10': (r'验明施法者的血脉类型，决定这法术他能不能用', '控制', r'血脉限制型法术的准入门槛；鉴别混血与纯血'),
 'T11': (r'把法术的相位对准指定目标或参考点，让多路束能对齐', '控制', r'阵联逐单元对齐；瞄准移动目标；目标锁相后再释放'),
 'T12': (r'把过载倍数压回安全区，让法术能持续更久', '控制', r'长时输出（降到 ≤1 倍热限额）、抑制反噬、稳定阵联'),
 'T13': (r'把法术参数写进晶体/载体，存起来给以后用', '载体', r'晶纹刻写、密本、法阵模板、师门秘本'),
 'T14': (r'从载体里把存好的法术参数读出来，交给执行端', '载体', r'法阵自动执行；非生命体施法；读取古籍'),
 'T15': (r'把施法者的意图翻成 40 维参数向量——法术的语言接口', '控制', r'口传即施法（息律语）；写即记录（晶纹语）'),
 'T16': (r'把多台装置的功率相加，放大总出力（不是一个宏观束斑）', '成形', r'阵联护壁；64 单元推风；人海协作上限（E4）'),
 'T17': (r'把能量先存进晶体，需要时再放出来（有损耗、有延迟）', '供能', r'蓄能法器；离网作业；无风/夜间供能'),
 'T18': (r'短时间超功率输出，用寿命换威力', '供能', r'攻坚、破门、应急超载；代价是晶体损毁'),
 'T19': (r'把法术作用到活体上——调体温、心率、腺体', '释放', r'热熨、续脉、稳溶、镇痛；血脉法术的生理落点'),
 'T20': (r'用凝体让 [X1]–[X4] 四条豁免之一在局部生效', '释放', r'禁术；全世界仅 2 件凝体、3 次触发额度'),
 'T21': (r'把废热收回来、变成可以再用的气能', '供能', r'锻炉余热回用、重工业节能、与 T17 的分工（储能 vs 转换）'),
 'T22': (r'读出某处 [X1]–[X4] 豁免被扭曲或触发的程度', '收尾', r'凝体监测；法则触媒触发前检查（全世界仅 2 件凝体可测）'),
}

def inject_funcs(text):
    lines = text.split('\n')
    out = []
    i = 0
    while i < len(lines):
        out.append(lines[i])
        m = re.match(r'^### (T\d{2})(?=[\s◆　])', lines[i])
        if m and m.group(1) in FUNC:
            tid = m.group(1)
            nxt = lines[i + 1] if i + 1 < len(lines) else ''
            if not nxt.startswith('- **一句话功能**'):
                f, pos, uses = FUNC[tid]
                out.append('- **一句话功能**：%s。' % f)
                out.append('- **在链中的位置**：**%s**。' % pos)
                out.append('- **典型用途**：%s。' % uses)
        i += 1
    return '\n'.join(out)

if __name__ == '__main__':
    text = io.open(MD, encoding='utf-8').read()
    if '--check' not in sys.argv:
        if BEGIN in text:
            pre, rest = text.split(BEGIN, 1)
            _, post = rest.split(END, 1)
            text = pre + gen_table() + post
        else:
            anchor = '## 0　名词语义复核（用户定义的落位）'
            assert text.count(anchor) == 1
            text = text.replace(anchor, SECTION_HEAD + gen_table() + '\n\n---\n\n## 0.1　名词语义复核（用户定义的落位）')
        text = inject_funcs(text)
        # T21/T22：§3B 表内条目，补三行说明（幂等）
        marker = '**元素力判据自检（brief §1）**'
        block = (
            '**T21 与 T22 的人话说明**：\n'
            '- **T21 热回收式** —— **一句话功能**：把废热收回来、变成可以再用的气能。'
            '**在链中的位置**：**供能**（T01 的上游）。**典型用途**：锻炉余热回用、重工业节能、与 T17 的分工（储能 vs 转换）。\n'
            '- **T22 法则探针式** —— **一句话功能**：读出某处自然定律被扭曲了多少。'
            '**在链中的位置**：**收尾**（读，不写）。**典型用途**：凝体监测、法则触媒触发前检查（全世界仅 2 件凝体可测）。\n\n')
        if 'T21 热回收式** —— **一句话功能**' not in text and marker in text:
            text = text.replace(marker, block + marker)
        io.open(MD, 'w', encoding='utf-8', newline='').write(text)
    text = io.open(MD, encoding='utf-8').read()
    missing, extra = check(text)
    n_canon = sum(1 for r in SYMBOLS if r[4] == 'canon')
    n_new = sum(1 for r in SYMBOLS if r[4] == '本轮新增')
    print('符号表条目 %d（canon %d / 本轮新增 %d / 其他 %d）' % (len(SYMBOLS), n_canon, n_new, len(SYMBOLS) - n_canon - n_new))
    print('缺表符号:', missing if missing else '无')
    print('空条目:', extra if extra else '无')
    if missing or extra:
        sys.exit(1)
    print('校验通过')
