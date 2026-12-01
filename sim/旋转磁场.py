# 旋转磁场.py — "三个磁场矢量怎么加"三截面可视化（2026-10-07 老板点名）
# 有头: TQDM_DISABLE=1 ~/motorctl-venv/bin/python g0_headed.py 旋转磁场.py 磁场
# 无头: TQDM_DISABLE=1 MPLBACKEND=Agg ~/motorctl-venv/bin/python run_with_figs.py 旋转磁场.py 磁场
import matplotlib
from matplotlib import font_manager
for _n in ("Noto Sans CJK JP", "Noto Serif CJK JP"):
    if any(f.name == _n for f in font_manager.fontManager.ttflist):
        matplotlib.rcParams["font.family"] = [_n]
        break
import numpy as np
import matplotlib.pyplot as plt

w = 1.0                                   # 电角速度(标幺)
t = np.linspace(0, 2*2*np.pi/w, 1200)     # 两个电周期
TH = (0, 2*np.pi/3, 4*np.pi/3)            # 三相线圈的朝向, 互差120°
ia = np.cos(w*t)
ib = np.cos(w*t - 2*np.pi/3)
ic = np.cos(w*t - 4*np.pi/3)

fig, ax = plt.subplots(1, 3, figsize=(15.5, 4.8))

# 栏1 时间截面: 三相电流
ax[0].plot(t, ia, label="A相")
ax[0].plot(t, ib, label="B相")
ax[0].plot(t, ic, label="C相")
ax[0].set_title("① 时间截面\n三相电流互差120°(波形一样, 相位错开)")
ax[0].set_xlabel("时间 / 电弧度")
ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)

# 栏2 复平面: 空间矢量的真身 = 各相电流 × 各相朝向单位矢量, 三个一加
B = ia + ib*np.exp(1j*TH[1]) + ic*np.exp(1j*TH[2])
ax[1].plot(B.real, B.imag, lw=2.5)
ax[1].plot(B.real[::40], B.imag[::40], "o", ms=3, color="tab:red")
_th = np.linspace(0, 2*np.pi, 200)
ax[1].plot(1.5*np.cos(_th), 1.5*np.sin(_th), "k--", lw=.8)
for _a, _nm in zip(TH, ("A相朝向", "B相朝向", "C相朝向")):
    ax[1].annotate(_nm, (1.75*np.cos(_a), 1.75*np.sin(_a)), ha="center", fontsize=9)
ax[1].set_aspect("equal"); ax[1].set_xlim(-2, 2); ax[1].set_ylim(-2, 2)
ax[1].set_title("② 复平面截面\n每相: 电流大小×自己线圈朝向 → 三个相加\n端点走成正圆=恒幅旋转——\"空间矢量\"的真身(数学对象, 不是空间里一根箭头)")

# 栏3 空间截面: 气隙圆周磁密快照, 波在滑 = 旋转的全部含义
theta = np.linspace(0, 2*np.pi, 500)
for tk, c in ((0, "tab:blue"), (np.pi/6, "tab:orange"), (np.pi/3, "tab:green")):
    iks = (np.cos(w*tk), np.cos(w*tk - 2*np.pi/3), np.cos(w*tk - 4*np.pi/3))
    Bw = sum(ik*np.cos(theta - thk) for ik, thk in zip(iks, TH))
    ax[2].plot(theta, Bw, color=c, lw=2, label=f"t = {tk/np.pi:.2f}π")
ax[2].set_title("③ 空间截面(气隙圆周展开)\n同一时刻沿角度的磁密分布: 三个时刻=整条波向右滑\n\"磁场在旋转\"=这条行波在平移, 别无玄妙")
ax[2].set_xlabel("气隙圆周角度 θ")
ax[2].legend(fontsize=8); ax[2].grid(alpha=.3)

plt.tight_layout()
