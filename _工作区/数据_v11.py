# -*- coding: utf-8 -*-
"""数据_v11.py —— 唯一数据源（重建版）。每个数只定义一次，全部经 reg() 进 REG。
硬规则：不写自动登记/自动剪枝。新增数 = 在此手工加一行 reg()。
"""
import math

# ===== 物理常数（不是"数据"，不进 REG）=====
c=3.0e8; c2=9.0e16; sig=5.670374e-8; kB=1.380649e-23; NA=6.02214076e23
G=6.674e-11; g0=9.81; yr=3.15576e7; eTNT=4.184e6; AU=1.495978707e11; L_sun=3.828e26

# ===== 公理 G11/G12 =====
q=3000.0; A_core=1.26e19; Phi=q*A_core
R=math.sqrt(A_core/(4*math.pi)); V_pl=(4/3)*math.pi*R**3

# ===== 裁定 D：1 atm + 39 ppm =====
p_atm=1.013e5; M_atm=p_atm*A_core/g0
x_e=3.925e-5; M_e=0.040; M_air=0.02897
w_e=x_e*M_e/(x_e*M_e+(1-x_e)*M_air); M_gas=w_e*M_atm
eps_g=1.0e8; tau_g=915*yr; P_decay=M_gas*eps_g/tau_g; mdot_pump=M_gas/tau_g
n_air=p_atm/(kB*288.0); n_e0=x_e*n_air; rho_e0=n_e0*M_e/NA; u_e0=rho_e0*eps_g

# ===== 产量（不动：七阶 1195 t/y）=====
g7_t=1.195e3; g7_kg_y=g7_t*1e3; per_grade=g7_kg_y*c2/yr; P_crystal=7*per_grade
P_bio=(2.0e-2)*0; P_d=(P_decay+P_crystal)/0.98; P_bio=0.02*P_d
P_accum=3*per_grade; P_cut=4*per_grade; P_heat=P_decay+P_bio+P_cut
eta1=P_d/Phi; P_planet=eta1*Phi; P_pump=mdot_pump*eps_g
mdot_destroy=(P_cut+P_bio)/c2; mdot_accum=P_accum/c2; mdot_create=mdot_destroy+mdot_accum
P_mass=mdot_create*c2
eta1_min=P_decay/Phi; t_build=M_gas*c2/P_planet/yr; eta1_min_build=M_gas*c2/(Phi*4.5e9*yr)

# ===== 产量/基质 =====
cry_tot_kg_s=sum(per_grade/(10.0**(n-7)*c2) for n in range(1,8))
cry_tot_t_y=cry_tot_kg_s*yr/1000
m_elem_y=P_crystal/c2*yr; m_matrix_y=cry_tot_kg_s*yr-m_elem_y
global_Mt=P_crystal*yr/eTNT/1e9
g7_kt=9e13/(eTNT*1e6); g7_Mt_y=g7_kg_y*g7_kt; arsenal_year=global_Mt/1e4
per_cap_mg=g7_kg_y*1e6/7.9e9; gold_mg=3300e3*1e6/7.9e9; rare=gold_mg/per_cap_mg
eta_end=P_crystal/P_planet; gas_thru=P_crystal/eps_g
ratio98=gas_thru/mdot_pump
M_crust_earth=2.6e22; mine_rate=1e13
mat_57=sum(per_grade/(10.0**(n-7)*c2) for n in (5,6,7))*4.5e9*yr
mat_stock=mat_57+sum(per_grade/(10.0**(n-7)*c2) for n in range(1,5))*1e4*yr
ratio_mine=m_matrix_y/mine_rate; ratio_stock=mat_stock/M_crust_earth

# ===== 行星/壳/场 =====
M_pl=g0*R**2/G; rho_bar=M_pl/V_pl
P_cent=3*G*M_pl**2/(8*math.pi*R**4)
U_bind=0.503*G*M_pl**2/R; E_sup=7.14e38; M_sup=E_sup/c2
sigma_rock=1.0e9; rho_x=3.2e3
h_max=sigma_rock/(rho_x*g0); h_crust=2.0e4; sig_crust=rho_x*g0*h_crust
M_crust=4*math.pi*R**2*h_crust*rho_x; M_inner=M_pl-M_crust

# ===== 恒星（面均口径）=====
T_surf=288.0; F_mean=sig*T_surf**4; d_orb=2*AU
L_star=16*math.pi*d_orb**2*F_mean
F_local=L_star/(4*math.pi*d_orb**2)

# ===== 热/熵 =====
P_radio=4.7e13; F_magic=P_heat/A_core; F_radio=P_radio/A_core; S_tot=P_heat/T_surf

# ===== 终审 9 条修正量 =====
ars_stock=(M_gas*eps_g/4.184e15)/1e4          # 大气总储量（武库）
ars_year=(P_decay*yr/4.184e15)/1e4            # 年退激量（武库/年）
per_day=ars_year/365.25
Pwaste=sig*350**4*A_core                      # 允许废热上限
Pp716=(1-Pwaste/Phi)*Phi                      # η1≥0.716 时的 P_planet

# ===== 格式化 =====
def sci(x,d=3):
    if x==0: return "0"
    e=int(math.floor(math.log10(abs(x)))); m=x/10**e
    if abs(m)>=9.9995: m/=10; e+=1
    return f"{m:.{d}g}\\times10^{{{e}}}"
def nu(x,d=4): return f"{x:.{d}g}"
def pc(x,d=3): return f"{x*100:.{d}g}\\%"

REG={}
def reg(k,v): REG[k]=v

# ---- 手工登记（198 项，一处一行，绝不自动生成）----
reg("Phi",sci(Phi)); reg("q",nu(q,4)); reg("A",sci(A_core)); reg("R",sci(R,5))
reg("Rkm","1.0013\\times10^{6}"); reg("V",sci(V_pl))
reg("patm",sci(p_atm)); reg("Matm",sci(M_atm)); reg("we",nu(w_e)); reg("Mgas",sci(M_gas))
reg("ne0",sci(n_e0)); reg("rhoe0",sci(rho_e0)); reg("ue0",nu(u_e0)); reg("taug","915")
reg("mdotpump",sci(mdot_pump)); reg("Pdecay",sci(P_decay)); reg("tbuild",sci(t_build))
reg("Pplanet",sci(P_planet)); reg("Pd",sci(P_d)); reg("eta1","1.30319\\times10^{-6}")
reg("Pmass",sci(P_mass)); reg("Ppump",sci(P_pump)); reg("fmass",pc(P_mass/P_d,3)); reg("fpump",pc(P_pump/P_d,3))
reg("Pheat",sci(P_heat)); reg("Paccum",sci(P_accum)); reg("Pcry",sci(P_crystal)); reg("Pbio",sci(P_bio))
reg("pc_heat",pc(P_heat/P_d,3)); reg("pc_acc",pc(P_accum/P_d,3))
reg("eta1min",sci(eta1_min)); reg("eta1minbuild",sci(eta1_min_build))
reg("mcreate",nu(mdot_create)); reg("mdestroy",nu(mdot_destroy)); reg("maccum",nu(mdot_accum))
reg("pergrade",sci(per_grade)); reg("g7",nu(g7_t)); reg("crytot",sci(cry_tot_t_y))
reg("cry_tot_kg",nu(cry_tot_kg_s,4))
reg("globalMt",sci(global_Mt)); reg("arsyear",sci(ars_year,4)); reg("arsstock",sci(ars_stock,4))
reg("perday",nu(per_day,3)); reg("g7Mt",sci(g7_Mt_y)); reg("arsenal",sci(arsenal_year))
reg("percap",nu(per_cap_mg,3)); reg("gold",nu(gold_mg,3)); reg("rare",nu(rare,3)); reg("etaend",pc(eta_end,3))
reg("melem",sci(m_elem_y)); reg("mmatrix",sci(m_matrix_y))
reg("ratmine",pc(ratio_mine,3)); reg("ratstock",sci(ratio_stock)); reg("ratio98","0.98")
reg("gasthru",sci(gas_thru)); reg("mat57",sci(mat_57/1e12))
reg("Mpl",sci(M_pl)); reg("MJ",nu(M_pl/1.898e27,4)); reg("Msun",nu(M_pl/1.989e30,4)); reg("rhobar",nu(rho_bar))
reg("Pcent",sci(P_cent)); reg("Ubind",sci(U_bind)); reg("Esup",sci(E_sup)); reg("Msup",sci(M_sup))
reg("Msupfrac",sci(M_sup/M_pl))
reg("hmax",sci(h_max)); reg("hcrust",sci(h_crust)); reg("sigcrust",sci(sig_crust))
reg("sigrock",sci(sigma_rock)); reg("Mcrust",sci(M_crust)); reg("Mcrustf",pc(M_crust/M_pl,2))
reg("Minner",sci(M_inner)); reg("Minnerf",pc(M_inner/M_pl,2))
reg("Fmean",nu(F_mean,4)); reg("dorb",sci(d_orb)); reg("Lstar",sci(L_star,4)); reg("Lsun",nu(L_star/L_sun,4))
reg("Flocal",nu(F_local,4)); reg("Fmagic",sci(F_magic)); reg("Fradio",sci(F_radio)); reg("Pradio",sci(P_radio))
reg("Stot",sci(S_tot))
reg("Pwaste",sci(Pwaste)); reg("Pp716",sci(Pp716))
for n in range(1,7):
    reg(f"p{n}", sci(per_grade/(10.0**(n-7)*c2)*yr/1000))
# ---- 整数型数据（手工列出，非自动）----
reg("Tsurf","288"); reg("Tdc","1200"); reg("Pfocus","300"); reg("Pbear","0.054"); reg("Proom","0.19")
reg("arsg7","2571"); reg("fuse","32.0"); reg("dtau","25.7"); reg("fusemin","0.08")
reg("ngrade","7"); reg("xp39","39"); reg("nlayer","13"); reg("chi0","0.30")
reg("pmax","5.1\\times10^{7}"); reg("Ith","1.0\\times10^{-2}"); reg("asub","5.41\\times10^{-6}")
reg("Pcmd","1.14\\times10^{4}"); reg("Pth","28.13"); reg("kmax","403.8"); reg("Pthf","46.4"); reg("kmaxf","245")
reg("Pthw","229.2"); reg("kmaxw","49.6"); reg("Aface","2.23\\times10^{-4}")
reg("Esg","38.5"); reg("Ese","4.2"); reg("Eeg","42.7"); reg("lamrel","2.9038\\times10^{-8}")
reg("kmin5","2\\times10^{15}"); reg("kmin6","5.38\\times10^{29}"); reg("kmin7","6.58\\times10^{60}")
reg("r1","2.41\\times10^{3}"); reg("r2","1.13\\times10^{4}"); reg("r3","3.13\\times10^{5}")
if __name__=="__main__":
    print("REG keys:", len(REG))

# ==== 恢复块（前次删行误伤：一行多 reg 被整行删除）====
reg("mgas_earth","2.53\\times10^{4}"); reg("weppm","54"); reg("g980","9.81")
reg("coef503","0.503"); reg("coef716","0.716"); reg("teff350","350"); reg("kmaxdiv","4")
reg("Pcut",sci(P_cut)); reg("fdecay",pc(P_decay/P_d,3)); 
reg("fbio",pc(P_bio/P_d,3)); reg("chieff","0.9903"); reg("etaattr","0.80"); reg("etashape","0.85")
reg("lamnm","29.038"); reg("sigpk","1.342\\times10^{-16}"); reg("rhox","3.2\\times10^{3}")
reg("r4","4.02\\times10^{8}"); reg("lamrel","2.9038\\times10^{-8}")

# ==== 终审第 9 条：模板残留字面量 → 键（手工，逐个）====
reg("Tinner4","4.5\\times10^{3}")
reg("pump582","582")

reg("gyr45","4.5"); reg("n93b","20"); reg("pct100","100")

reg("ratio716","2.7\\times10^{7}")

# ==== v11.2：符号表相关 key ====
reg("fluxhalf","852"); reg("fluxeta","3.0\\times10^{3}"); reg("diff915","915")

# ==== SYMBOLS：符号表唯一来源（符号, 含义, 单位）====
SYMBOLS = [
 ("$\\Phi$","混沌光圈（可抽取功率上限）","W"),
 ("$q_{\\rm chaos}$","混沌界面通量","W/m²"),
 ("$\\eta_1$","混沌能量转化利用率","—"),
 ("$P_{\\rm planet}$","注入世界的总功率 $=\\eta_1\\Phi$","W"),
 ("$P_{\\rm geo}$","地核废热功率（v11 起为 0，界面非热学）","W"),
 ("$P_d$","可动员魔法功率","W"),
 ("$P_{\\rm mass}$","造质量功率","W"),
 ("$P_{\\rm pump}$","泵浦（抬到反转态）功率","W"),
 ("$P_{\\rm decay}$","大气元素气自然退激功率","W"),
 ("$P_{\\rm crystal}$","晶体形成功率","W"),
 ("$P_{\\rm bio}$","生物摄取功率","W"),
 ("$P_{\\rm accum}$","5–7 阶晶体净储能功率","W"),
 ("$P_{\\rm heat}$","放热功率（退激+周转+生物）","W"),
 ("$P_{\\rm eff}$","法术有效输出功率","W"),
 ("$P_{\\rm single}$","单法师瞬时输出功率","W"),
 ("$P_{\\rm cmd}$","晶体的控制命令释放功率","W"),
 ("$P_{\\rm cmd,max}$","单颗晶体命令释放上限","W"),
 ("$P_{\\rm thermal}$","热耗散功率","W"),
 ("$p_{\\max}$","单位面积提取功率上限","W/m²"),
 ("$A_{\\rm core}$","混沌界面面积","m²"),
 ("$A_{\\rm face}$","晶体控制耦合面积","m²"),
 ("$r_{\\rm core}$","界面半径","m"),
 ("$R$","行星半径","m"),
 ("$V_{\\rm pl}$","行星体积 $=\\frac{4}{3}\\pi R^3$","m³"),
 ("$d$","行星轨道距离","m"),
 ("$L_\\star$","恒星光度","W"),
 ("$g$","表面重力加速度","m/s²"),
 ("$h$","壳厚 / 对流换热系数（按上下文）","m 或 W/(m²·K)"),
 ("$T_0$","环境温度","K"),
 ("$T_{\\rm dc}$","晶体过载失稳温度","K"),
 ("$T_{\\rm bb}$","黑体温度","K"),
 ("$M_{\\rm atm}$","大气总质量","kg"),
 ("$M_{\\rm gas}$","大气中元素气质量","kg"),
 ("$M_{\\rm res}$","地幔基质储库（v11 起作废）","kg"),
 ("$m$","晶体质量","kg"),
 ("$m_{\\rm par}$","元素力粒子质量","kg"),
 ("$\\dot m_{\\rm create}$","新物质创建率","kg/s"),
 ("$\\dot m_{\\rm destroy}$","物质销毁率","kg/s"),
 ("$\\dot m_{\\rm accum}$","物质净积累率","kg/s"),
 ("$\\dot m_{\\rm pump}$","泵浦循环质量流","kg/s"),
 ("$\\rho_x$","晶体密度","kg/m³"),
 ("$\\bar\\rho$","行星平均密度","kg/m³"),
 ("$n_{e0}$","元素气数密度","m⁻³"),
 ("$\\rho_{e0}$","元素气质量密度","kg/m³"),
 ("$x_e$","元素气数密度分数","—"),
 ("$\\gamma_n$","第 $n$ 阶纯度 $=E_n/mc^2$","—"),
 ("$E_n$","第 $n$ 阶晶体储能","J"),
 ("$E_{\\rm sup}$","元素力支撑能","J"),
 ("$|U|$","行星引力结合能","J"),
 ("$\\tau_g$","元素气暗态寿命","s 或 y"),
 ("$\\varepsilon_g$","元素气比能","J/kg"),
 ("$\\lambda_{\\rm cry}$","晶体暗态衰变率","s⁻¹"),
 ("$\\alpha_{\\rm sub}$","集体亚辐射压制系数","—"),
 ("$N$","参与暗态的粒子数","—"),
 ("$\\chi$","灵脉单程捕获率","—"),
 ("$\\chi_{\\rm eff}$","灵脉有效捕获率","—"),
 ("$k_{\\max}$","过载比上限","—"),
 ("$u_c$","过载临界控制场","W/m²"),
 ("$I_c$","控制场强度","W/m²"),
 ("$I_{\\rm sat}$","饱和控制场强度","W/m²"),
 ("$I_{\\rm th}$","释放阈值控制场强度","W/m²"),
 ("$p_{\\rm atm}$","行星表面大气压","Pa"),
 ("$L_{\\rm coh}$","相干长度","m"),
 ("$\\eta_{\\rm attr}$","属性匹配效率","—"),
 ("$\\eta_{\\rm shape}$","塑形效率","—"),
 ("$\\eta_{\\rm out}$","输出耦合效率","—"),
 ("$\\eta_{\\rm inh}$","继承效率","—"),
 ("$f_{\\rm phase}$","相位占空因子","—"),
 ("$c$","真空光速","m/s"),
 ("$G$","万有引力常数","m³/(kg·s²)"),
 ("$\\sigma$","斯特藩–玻尔兹曼常数","W/(m²·K⁴)"),
 ("$\\varepsilon$","表面发射率","—"),
 ("$k_B$","玻尔兹曼常数","J/K"),
]

# ==== v11.2 恢复被误删的键 ====

for _k,_v in [("n93","20"),("n93b","20"),("n10","13"),("n94","19"),("pump582","582"),
              ("gyr45","4.5"),("pct100","100"),("Tinner4","4.5\\times10^{3}")
]:
    if _k not in REG: reg(_k,_v)

SYMBOLS += [
 ("$P_{\\rm body}$","身体爆发安全上限功率","W"),
 ("$P_{\\rm effect}$","法术有效输出功率","W"),
 ("$P_{\\rm ley}$","灵脉热功率（v11 起为 0）","W"),
 ("$\\sigma_{\\rm peak}$","峰值作用截面","m²"),
 ("$A_{\\rm pl}$","行星表面积","m²"),
 ("$\\lambda_{\\rm rel}$","释放光子波长","m"),
 ("$\\sigma_{\\rm rock}$","岩石抗压强度","Pa"),
 ("$P_{\\rm th}$","热耗散功率（简写）","W"),
]
