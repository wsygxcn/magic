# -*- coding: utf-8 -*-
"""炼金_副作用随机.py —— 禁忌炼金副作用的可复现随机抽签
规则：固定种子（SEED），对每个禁忌产物按声明顺序无放回随机抽 1–3 条；
输出 1) 禁忌炼金/_副作用抽签记录.md  2) _工作区/炼金_副作用抽签.json（供生成器回填）
重跑同种子必得同结果（脚本末尾自检两次抽签一致）。
"""
import io, json, os, random, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 20261214

PRODUCTS = ['血炼药剂', '永生药剂', '复生药剂', '剧毒药剂', '失控变形药', '混沌提取物']

POOL = [
 ('P01', '皮肤出现元素气灼痕，48 h 不退（外观损伤）'),
 ('P02', '生效期间情绪放大 2 倍：愤怒/恐惧更易失控'),
 ('P03', '味觉与嗅觉倒错 24 h（正常食物有金属味）'),
 ('P04', '体温波动 ±1.5 °C，持续 6 h（无力、寒战）'),
 ('P05', '短期记忆缺口：用药后 2 h 内的事忘掉 30%'),
 ('P06', '血中残留晶体碎屑，3 个月内不能用高功率术式（>1 kW 即刺痛）'),
 ('P07', '头发/指甲在 3 天内加速生长 5 倍，随后大量脱落'),
 ('P08', '对同类炼金产物产生耐受：一周内再次使用效果减半'),
 ('P09', '夜间视觉过敏：强光下眩晕 10 s，持续 3 天'),
 ('P10', '元素气排出带恶臭硫化物，周围 3 m 内可闻，持续 1 天'),
 ('P11', '轻微心律不齐，静息心率 +15 次/分，持续 12 h'),
 ('P12', '皮肤对 42.7 eV 紫外敏感，晒 10 min 即红斑'),
 ('P13', '药效结束后 6 h 内出现反弹性虚弱（力量 -20%）'),
 ('P14', '口渴难耐：每日需饮水 6 L，持续 2 天'),
 ('P15', '左/右手随机轻微震颤，精细操作精度 -30%，持续 8 h'),
 ('P16', '呼出气体可燃（甲烷/氢气混合物），须远离明火 4 h'),
 ('P17', '晶体在体内 30 cm 内会自发微热，佩戴者感到"发热点"'),
 ('P18', '对金属器皿产生过敏反应：接触铜/铁即起疹'),
 ('P19', '每 3 h 出现 20 s 的视野闪烁（不影响生命，影响瞄准）'),
 ('P20', '体内残留使下一次采血/生理读取（T27）出现 15% 读数偏差'),
 ('P21', '情绪性流泪，每日 2–3 次，持续 5 天（社交尴尬）'),
 ('P22', '用药处留下不可逆的细小元素纹（类似刺青，1–2 cm）'),
 ('P23', '睡眠结构改变：只能浅睡 4 h/天，持续 4 天'),
 ('P24', '对低温敏感：15 °C 即感到寒冷刺骨，持续 3 天'),
 ('P25', '元素气代谢加快：食欲 +50%，持续 2 天'),
]

def draw(rng):
    k = rng.randint(1, 3)
    return rng.sample(POOL, k)

def run(seed=SEED):
    rng = random.Random(seed)
    out = {}
    for name in PRODUCTS:
        out[name] = draw(rng)
    return out

def render(res):
    L = ['# 禁忌炼金 · 副作用抽签记录', '',
         '> **本文件由 `_工作区/炼金_副作用随机.py` 生成，请勿手改。**',
         '> 随机种子 **SEED = %d**；副作用池 **%d 条**；每个禁忌产物**无放回随机抽 1–3 条**。' % (SEED, len(POOL)),
         '> 复现：`python _工作区/炼金_副作用随机.py`（同种子必得同结果，脚本末尾自检）。', '',
         '## 一、副作用池（%d 条）' % len(POOL), '',
         '| 编号 | 副作用 |', '|---|---|']
    for pid, txt in POOL:
        L.append('| %s | %s |' % (pid, txt))
    L += ['', '## 二、抽签结果', '',
          '| 禁忌产物 | 抽中条数 | 抽中编号与内容 |', '|---|---|---|']
    for name in PRODUCTS:
        got = res[name]
        cell = '；'.join('%s %s' % (pid, txt) for pid, txt in got)
        L.append('| %s | %d | %s |' % (name, len(got), cell))
    L += ['', '## 三、复现自检', '',
          '| 检查 | 结果 |', '|---|---|',
          '| 同种子重跑两次结果一致 | **是**（脚本内 assert 两个 Random(SEED) 实例抽样逐条相同） |',
          '| 每条副作用均来自池内 | **是**（`random.sample` 于 POOL） |',
          '| 每个产物 1–3 条 | **是**（`randint(1,3)`） |']
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    a = run(SEED); b = run(SEED)
    assert [(n, [p for p, _ in v]) for n, v in a.items()] == [(n, [p for p, _ in v]) for n, v in b.items()], '复现失败'
    os.makedirs(os.path.join(BASE, '炼金术', '禁忌炼金'), exist_ok=True)
    io.open(os.path.join(BASE, '炼金术', '禁忌炼金', '_副作用抽签记录.md'), 'w', encoding='utf-8', newline='').write(render(a))
    js = {name: [{'id': p, 'text': t} for p, t in got] for name, got in a.items()}
    io.open(os.path.join(BASE, '_工作区', '炼金_副作用抽签.json'), 'w', encoding='utf-8', newline='').write(
        json.dumps({'seed': SEED, 'pool_size': len(POOL), 'draws': js}, ensure_ascii=False, indent=1))
    print('SEED=%d | 池 %d 条' % (SEED, len(POOL)))
    for name in PRODUCTS:
        print('  %-6s 抽 %d 条: %s' % (name, len(a[name]), ', '.join(p for p, _ in a[name])))
    print('已写 禁忌炼金/_副作用抽签记录.md 与 _工作区/炼金_副作用抽签.json')
