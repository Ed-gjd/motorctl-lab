# g3_电流环带宽.py — G3 第 5 讲实弹化:同一台例题电机,电流环带宽三档对比(2026-10-08)
# 目的: 0→1A 阶跃下看 500Hz/1kHz/2kHz 三档 α_c 的 iq 响应——带宽买速度,采样延迟收税
# 有头: TQDM_DISABLE=1 ~/motorctl-venv/bin/python g0_headed.py g3_电流环带宽.py g3_电流环带宽
# 无头: TQDM_DISABLE=1 MPLBACKEND=Agg ~/motorctl-venv/bin/python run_with_figs.py g3_电流环带宽.py g3_电流环带宽
# 出处: motulator 0.8.2(venv 实装版)API,2026-10-08 逐条对源码核实:
#       CurrentVectorControllerCfg(alpha_c, alpha_ref, T_s, sensorless) / _sm_current_vector.py
#       VectorControlSystem(vector_ctrl, speed_ctrl=None)=纯转矩模式   / drive/control/_base.py
#       结果取数 res.mdl.machine.i_s_dq(复数,转子系)                  / common/model/_base.py
import matplotlib
from matplotlib import font_manager

# 中文字体:G0 同款防豆腐块方案,按候选顺序找第一个在场的
for _n in ("Noto Sans CJK JP", "Noto Serif CJK JP"):
    if any(f.name == _n for f in font_manager.fontManager.ttflist):
        matplotlib.rcParams["font.family"] = [_n]
        break
# 图面风格:dataviz 浅色面 #fcfcfb,文字用墨色不用系列色,网格退让
matplotlib.rcParams.update({
    "axes.spines.top": False, "axes.spines.right": False,   # 去顶右框,退让
    "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.5,
    "lines.linewidth": 2,                                    # 2px 线宽
    "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb",
    "savefig.facecolor": "#fcfcfb",
    "text.color": "#0b0b0b", "axes.labelcolor": "#52514e",
    "axes.edgecolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e",
})

from math import pi
import numpy as np
import matplotlib.pyplot as plt

import motulator.drive.control.sm as control
from motulator.drive import model

# %%
# 例题电机(G3 讲义同款):R=3.6Ω, L=36mH——L_d=L_q 表贴化,对齐讲义"单 L"假设
# ψf 用官方 2.2kW 机真身 0.545Wb(讲义里 0.01 是教学占位,此处以实弹为准)
N_P, R_S, L_M, PSI_F = 3, 3.6, 0.036, 0.545
J_M, U_DC = 0.015, 540.0

# 电流目标:阶跃到 iq=1A(讲义原题),换算成转矩指令 τ=1.5·p·ψf·iq
IQ_STEP, T_STEP, T_STOP = 1.0, 0.05, 0.15
TAU_REF = 1.5 * N_P * PSI_F * IQ_STEP          # = 2.4525 Nm → 参考生成器反解回 1A

# 三档带宽:500/1000/2000 Hz——依次翻倍,看速度买到多少、延迟税交多少
TIERS = [500, 1000, 2000]
COLORS = {500: "#2a78d6", 1000: "#eb6834", 2000: "#1baf7a"}   # dataviz 槽1/2/3,已过验证器
STYLES = {500: "-", 1000: (0, (5, 2)), 2000: (0, (1.5, 1.4))}  # 线型=第二编码,CVD/打印双保险


def run_tier(f_c):
    """跑一个带宽档,返回 (t, id, iq, w_M, success)。"""
    # 模型三件套:电机+机械+电压源型逆变器(G0 同款)
    par = model.SynchronousMachinePars(n_p=N_P, R_s=R_S, L_d=L_M, L_q=L_M, psi_f=PSI_F)
    mdl = model.Drive(
        model.SynchronousMachine(par),
        model.MechanicalSystem(J=J_M),
        model.VoltageSourceConverter(u_dc=U_DC),
    )
    # 控制器:有感电流矢量控制;alpha_ref 手动抬高——
    # 源码默认 2π×100 的参考通道会把阶跃磨圆,盖住 1~2kHz 环的真响应(暗坑)。
    # 但它有数值稳定域:_sm_reference_gen.py 用前向欧拉 i_s_ref += T_s·α·(x−y),
    # k=α·T_s≤1 才单调收敛 → α 上限 1/T_s=8000 rad/s≈2π×1273Hz。
    # 首跑取 2π×5000(k=3.93,极点−2.93)参考发散全场崩——已拆,取 2π×1250(k=0.982,一拍到位)
    cfg = control.CurrentVectorControllerCfg(
        i_s_max=6.45,                    # 1.5×额定 4.3A,1A 阶跃远不触及限幅
        alpha_c=2 * pi * f_c,            # 本实验唯一自变量:电流环设计带宽
        alpha_ref=2 * pi * 1250,         # 参考通道≈一拍延迟,不遮挡被测环
        sensorless=False,                # 有感:编码器给速度,对齐讲义"有感+PI"世界
    )
    vector_ctrl = control.CurrentVectorController(par, cfg)
    ctrl = control.VectorControlSystem(vector_ctrl)      # 不给速度环=纯转矩模式
    ctrl.set_torque_ref(lambda t: (t > T_STEP) * TAU_REF)  # 50ms 时刻转矩阶跃
    res = model.Simulation(mdl, ctrl).simulate(t_stop=T_STOP)
    m = res.mdl.machine                                   # 电机侧时间序列
    return res.mdl.t, m.i_s_dq.real, m.i_s_dq.imag, res.mdl.mechanics.w_M, res.success


data, stats = {}, {}
print("=== G3 电流环带宽三档对比 — 原始数据 ===")
print(f"电机 R={R_S}Ω L={L_M*1e3:.0f}mH ψf={PSI_F} p={N_P} | U_dc={U_DC:.0f}V "
      f"| T_s=125μs(f_sw=8kHz) | 阶跃 0→{IQ_STEP:.0f}A @ {T_STEP*1e3:.0f}ms")
hdr = f"{'档位':>6} {'Kp=α·L (V/A)':>12} {'理论τ':>8} {'实测rise10-90':>13} " \
      f"{'超调%':>7} {'±2%稳定':>9} {'|id|max':>8} {'success':>8}"
print(hdr)
for f_c in TIERS:
    t, i_d, i_q, w_m, ok = run_tier(f_c)
    data[f_c] = (t, i_d, i_q, w_m)
    on = t >= T_STEP                       # 阶跃后切片
    tq, iq = t[on], i_q[on]
    # 10-90% 上升时间;若振荡翻车没爬到 90%,护栏兜住记 nan
    hit10, hit90 = iq >= 0.1 * IQ_STEP, iq >= 0.9 * IQ_STEP
    rise = ((tq[np.argmax(hit90)] - tq[np.argmax(hit10)]) * 1e6
            if hit90.any() and hit10.any() else float("nan"))
    over = (iq.max() - IQ_STEP) / IQ_STEP * 100
    bad = np.abs(iq - IQ_STEP) > 0.02 * IQ_STEP
    settle = (tq[bad][-1] - T_STEP) * 1e6 if bad.any() else 0.0
    stats[f_c] = (rise, over, settle)          # 留给图内指标小表格(对比度救济)
    theo_tau = 1 / (2 * pi * f_c)
    print(f"{f_c:>5}Hz {2*pi*f_c*L_M:>12.0f} {theo_tau*1e6:>7.0f}μ {rise:>12.0f}μ "
          f"{over:>7.1f} {settle:>8.0f}μ {np.abs(i_d[on]).max():>8.3f} {str(ok):>>8}")
print(f"窗口末转速 w_M = {data[TIERS[0]][3][-1]:.2f} rad/s(机械)——几乎没动=纯小信号条件")

# %%
# 出图:三面板——①iq 阶跃放大 ②id(解耦/Id=0 落实) ③全程转速(证明工况干净)
Z0, Z1 = 0.048, 0.058                    # 放大窗:阶跃前后 10ms
fig, (ax1, ax2, ax3) = plt.subplots(
    3, 1, figsize=(9, 8.2), height_ratios=[3, 2, 2])

ax1.axhline(IQ_STEP, color="#52514e", lw=1, ls="--")     # 目标线:墨色,不占系列色
for f_c in TIERS:
    t, i_d, i_q, w_m = data[f_c]
    on = (t >= Z0) & (t <= Z1)
    ax1.plot(t[on] * 1e3, i_q[on], color=COLORS[f_c], ls=STYLES[f_c],
             label=f"{f_c} Hz(Kp={2*pi*f_c*L_M:.0f} V/A)")
# 线端直接标注只留 2000Hz(主角),500/1000 的身份由图例+指标表扛,避免右缘文字互撞
t, i_d, i_q, w_m = data[2000]
ax1.annotate("2000Hz", (Z1 * 1e3 + 0.15, i_q[t <= Z1][-1]), color="#52514e",
             fontsize=8.5, va="center")
ax1.annotate("目标 1A", (Z0 * 1e3 + 0.2, IQ_STEP), color="#52514e", fontsize=8.5,
             va="bottom")
# 图内指标小表格=对比度 WARN 的救济(表视图),也是本图的结论行
def _fmt(f_c):
    rise, over, settle = stats[f_c]
    r = "≤1拍" if rise == rise and rise <= 125 else (f"{rise:.0f}μs" if rise == rise else "未达90%")
    s = "不落定" if settle >= 1e5 else (f"{settle:.0f}μs" if settle > 0 else "—")
    return f"{f_c}Hz:  上升{r} / 超调{over:.0f}% / ±2%稳定{s}"
ax1.text(0.015, 0.985, "\n".join([_fmt(f) for f in TIERS] + ["(2000Hz 振荡削顶显示)"]),
         transform=ax1.transAxes, va="top", ha="left", fontsize=8, color="#0b0b0b",
         bbox=dict(fc="#fcfcfb", ec="#52514e", lw=0.6, alpha=0.9))
ax1.set_xlim(Z0 * 1e3, Z1 * 1e3 + 0.6)
ax1.set_ylim(-0.35, 2.1)
ax1.set_ylabel("i_q (A)")
ax1.set_title("电流环带宽三档对比 — 同一台例题电机,0→1A 阶跃\n"
              f"R=3.6Ω L=36mH ψf=0.545 p=3,U_dc=540V,采样 T_s=125μs(8kHz),有感控制",
              fontsize=11, color="#0b0b0b", loc="left")
ax1.legend(fontsize=8.5, frameon=False, loc="upper right")

for f_c in TIERS:
    t, i_d, i_q, w_m = data[f_c]
    on = (t >= Z0) & (t <= Z1)
    ax2.plot(t[on] * 1e3, i_d[on], color=COLORS[f_c], ls=STYLES[f_c])
ax2.axhline(0, color="#52514e", lw=0.8, ls="--")
ax2.set_ylabel("i_d (A)")
ax2.set_title("d 轴电流:500/1000Hz 贴零=解耦前馈+Id=0 在干活;2000Hz 的晃是 q 轴振荡经交叉项漏进 d 轴",
              fontsize=9.5, color="#0b0b0b", loc="left")

t, _, _, w_m = data[TIERS[0]]
ax3.plot(t * 1e3, w_m, color="#2a78d6")
ax3.set_ylabel("转速 (rad/s)")
ax3.set_xlabel("时间 (ms)")
ax3.set_title("机械转速(全程):转矩 2.45N·m 推 0.015kg·m²,100ms 才爬十几 rad/s"
              "——BEMF/交叉项可忽略,电流环在纯净小信号里裸测", fontsize=9.5,
              color="#0b0b0b", loc="left")

fig.align_ylabels()
fig.tight_layout()
# 不在此处 show:有头/无头跑器(g0_headed.py / run_with_figs.py)负责存图与弹窗
