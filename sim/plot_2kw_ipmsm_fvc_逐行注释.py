# ⚠️ 教学注释版——motulator-0.8.2 官方例程 plot_2kw_ipmsm_fvc.py 的逐行中文注释
# 原文在同目录 plot_2kw_ipmsm_fvc.py（与 sdist diff 校验一字不差）；跑请跑原文
# 注释规则: `# ←` 行尾注, `# ═══` 分段; 代码本身一字未改（2026-10-07, feedback-code-walkthrough-style）

# ═══ 第 1 段: 铭牌（L1-8）═══
"""
2.2-kW IPMSM, FVC
=================

This example simulates sensorless flux-vector control (FVC) of a 2.2-kW interior
permanent-magnet synchronous machine (IPMSM) drive.
"""
# ← 这台虚拟电机的铭牌: 2.2kW, IPMSM=内嵌式永磁同步电机
# ← "内嵌式"=磁铁嵌在转子硅钢片里(区别于表贴) → L_q≠L_d → 有磁阻转矩
# ← 基线图里 id<0 就是在偷用这个免费转矩(第4段 L_d/L_q 不等就是伏笔)
# ← FVC=Flux-Vector Control 磁链矢量控制; sensorless=无感(不装编码器)

# %%
from math import pi

import motulator.drive.control.sm as control
# ← sm = synchronous machine; 控制器零件库(全是离散算法)
from motulator.drive import model, utils
# ← model: 被控对象零件库(全是连续物理); utils: 基准值换算+画图

# ═══ 第 3 段: 基准值——per-unit 的来历（L19-20）═══
nom = utils.NominalValues(U=370, I=4.3, f=75, P=2.2e3, tau=14)
# ← 铭牌六个数: 线电压370V / 相电流4.3A / 额定电频率75Hz / 功率2.2kW / 转矩14N·m
base = utils.BaseValues.from_nominal(nom, n_p=3)
# ← 由铭牌+极对数推一组"基准值"(基准转速/转矩/电流/电压)
# ← per-unit(标幺值): 图上每个量 = 真实值 ÷ 基准值
#    所以五张面板纵轴 1.0=恰好额定, 2.0=两倍额定——没有 rpm 也没有牛顿
# ← 官方注释"just for figures": 这组换算只服务画图, 不碰物理

# ═══ 第 4 段: 被控对象——连续物理半场（L25-29）═══
par = model.SynchronousMachinePars(n_p=3, R_s=3.6, L_d=0.036, L_q=0.051, psi_f=0.545)
# ← n_p=3   极对数: 电角度=3×机械角度; 同样电流转矩×3(实验③拆的就是它)
# ← R_s=3.6Ω 定子每相电阻: 铜损 I²R 的来源
# ← L_d/L_q 两个方向的电感(d=顺着磁铁, q=出力方向, L3 正课)
#    0.036≠0.051 → 凸极性 → 磁阻转矩存在 → id<0 有得偷
# ← psi_f=0.545Wb 磁铁磁链: 转子"扫"出的磁通; 感应电压=psi_f×ω
machine = model.SynchronousMachine(par)
mechanics = model.MechanicalSystem(J=0.015)
# ← J=0.015 kg·m² 转动惯量: 多难加速(α=τ/J)
converter = model.VoltageSourceConverter(u_dc=540)
# ← 母线电压540V = 弹药库; 输出电压天花板=u_dc/√3(图④红虚线)
mdl = model.Drive(machine, mechanics, converter)
# ← 组装成"被控对象"——到这里没有任何控制代码

# ═══ 第 5 段: 控制器——离散算法半场（L34-38）═══
est_par = par  # Assume accurate model parameter estimates
# ← 控制器"以为的"电机参数; 照抄par=假设模型准; 真实会漂→L5辨识
cfg = control.FluxVectorControllerCfg(i_s_max=1.5 * base.i, sensorless=True)
# ← i_s_max: 电流红线(1.5倍额定); sensorless: 靠电压电流"猜"角度(L5招式)
vector_ctrl = control.FluxVectorController(est_par, cfg)
# ← 内环: 电流+磁链控制——9步循环住在这里(L3开箱)
speed_ctrl = control.SpeedController(J=0.015, alpha_s=2 * pi * 4)
# ← 外环速度PI; alpha_s≈25 rad/s 带宽(实验①拉的就是它)
ctrl = control.VectorControlSystem(vector_ctrl, speed_ctrl)
# ← 级联; 没有位置环——本例只到速度环

# ═══ 第 6 段: 两条剧本（L43-44）═══
ctrl.set_speed_ref(lambda t: (t > 0.2) * 2 * base.w_M)
# ← t>0.2s 后转速给定=2倍基准 → 图①的跳变
mdl.mechanics.set_external_load_torque(lambda t: (t > 0.8) * 0.7 * nom.tau)
# ← t>0.8s 突加9.8N·m → 图①凹陷+图②台阶; 改这两行图立刻变

# ═══ 第 7 段: 闭环点火（L49-51）═══
sim = model.Simulation(mdl, ctrl)
res = sim.simulate(t_stop=1.6)
# ← 控制器每采样周期叫一次吐d_abc; 物理由ODE求解器推进
# ← "对象连续时间、控制离散时间"=这个双世界结构; 刷屏进度条=tqdm
utils.plot(res, base)
# ← 结果÷基准值 → 五面板
