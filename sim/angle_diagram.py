# angle_diagram.py — 机械角 vs 电角度 教学图（2026-10-07 老板点名，feedback-headed-first）
# 有头: TQDM_DISABLE=1 ~/motorctl-venv/bin/python g0_headed.py angle_diagram.py 角度图
# 无头: TQDM_DISABLE=1 MPLBACKEND=Agg ~/motorctl-venv/bin/python run_with_figs.py angle_diagram.py 角度图
import matplotlib
from matplotlib import font_manager

for name in ("Noto Sans CJK JP", "Noto Serif CJK JP"):
    if any(f.name == name for f in font_manager.fontManager.ttflist):
        matplotlib.rcParams["font.family"] = [name]
        break

import numpy as np
import matplotlib.pyplot as plt

p = 3                                        # 极对数, 与官方例程同款
th_m = np.linspace(0, 720, 1441)             # 机械角 0~720°(转两圈)
th_e = p * th_m                              # ← 电角度 = p × 机械角, 就这一行公式

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.5, 8.0), height_ratios=[1, 1.2])

ax1.plot(th_m, np.sin(np.deg2rad(th_m)), lw=2.5,
         label="p=1 假想电机: 电波形与机械转同频")
ax1.plot(th_m, np.sin(np.deg2rad(th_e)), lw=2.5,
         label="p=3 官方例程: 电波形比机械快 3 倍")
for x in (120, 240, 360, 480, 600):
    ax1.axvline(x, color="gray", ls=":", lw=.8)
ax1.set_xlabel("机械角 θ_mech（度）—— 轴真正转过的角度, 编码器量的是它")
ax1.set_ylabel("电角度 θ_elec = p × θ_mech")
ax1.set_yticks([0, 0.5, 1])
ax1.set_title("机械转 120°(一对极) = 电角度走完 360° —— 虚线每根都是一次\"换极\"")
ax1.legend(loc="upper right", fontsize=9)
ax1.grid(alpha=.3)

ax2.axis("off"); ax2.set_aspect("equal")
ax2.set_xlim(-1.75, 1.75); ax2.set_ylim(-1.85, 1.75)
ax2.add_patch(plt.Circle((0, 0), 1.15, fill=False, lw=3))     # 定子外圈
ax2.add_patch(plt.Circle((0, 0), 0.70, fill=False, lw=2, ls="--"))  # 气隙
for k, ang in enumerate((90, 210, 330)):                       # 三相线圈, 互差120°
    a = np.deg2rad(ang)
    ax2.add_patch(plt.Circle((0.93*np.cos(a), 0.93*np.sin(a)), 0.10,
                             color="orange", ec="k", zorder=3))
    ax2.text(1.38*np.cos(a), 1.38*np.sin(a), f"{k+1}相", ha="center", va="center", fontsize=12)
for k in range(6):                                             # 转子 6 极 = 3 对, N/S 交替
    a = np.deg2rad(30 + k*60)
    x, y = 0.40*np.cos(a), 0.40*np.sin(a)
    ax2.add_patch(plt.Circle((x, y), 0.16, color=("tab:red" if k % 2 == 0 else "tab:blue"), zorder=3))
    ax2.text(x, y, ("N" if k % 2 == 0 else "S"), color="w",
             ha="center", va="center", fontsize=11, zorder=4)
ax2.text(0, 1.45, "电机截面: 外圈=定子(3相线圈), 内圈=转子(3对极)",
         ha="center", fontsize=11)
ax2.text(0, -1.55,
         "转子机械转 120° = 磁场恰好换过一对极 = 电角度走完 360°\n"
         "FOC 旋转坐标系跟的是电角度 → 编码器测到机械角后要 ×p, 且首次上电必须校零位",
         ha="center", fontsize=10)
