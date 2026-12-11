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
reg("Phi",sci(Phi)); reg("q",nu(q,4)); reg("A",sci(A_core)); reg("R",sci(R))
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
reg("diff936","936"); reg("n93","20"); reg("n10","13"); reg("n94","19")
reg("pump582","582")

reg("gyr45","4.5"); reg("n93b","20"); reg("pct100","100")

reg("ratio716","2.7\\times10^{7}")
