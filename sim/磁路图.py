# 磁路图.py — 磁通闭合回路示意（2026-10-07"画磁路图"）
# 有头: ~/motorctl-venv/bin/python g0_headed.py <本文件绝对路径> 磁路图
import matplotlib
from matplotlib import font_manager
for _n in ("Noto Sans CJK JP", "Noto Serif CJK JP"):
    if any(f.name == _n for f in font_manager.fontManager.ttflist):
        matplotlib.rcParams["font.family"] = [_n]
        break
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Wedge, FancyArrowPatch

fig, ax = plt.subplots(figsize=(9, 9))
ax.set_aspect("equal"); ax.axis("off")
ax.set_xlim(-2.15, 2.15); ax.set_ylim(-2.25, 2.15)

ax.add_patch(Circle((0, 0), 1.70, fill=False, lw=3))                 # 定子外缘
ax.add_patch(Circle((0, 0), 1.00, fill=False, lw=2, ls=":"))         # 定子齿根
ax.add_patch(Circle((0, 0), 0.62, fill=False, lw=3))                 # 转子外缘
ax.add_patch(Circle((0, 0), 0.10, fill=False, lw=1))                 # 轴
ax.text(0, -0.02, "轴", ha="center", va="top", fontsize=9)

ax.add_patch(Wedge((0, 0), 0.62, 150, 210, width=0.20, fc="tab:red"))   # N 极(左)
ax.text(-0.73, 0, "N", color="w", ha="center", va="center", fontsize=13)
ax.add_patch(Wedge((0, 0), 0.62, -30, 30, width=0.20, fc="tab:blue"))   # S 极(右)
ax.text(0.73, 0, "S", color="w", ha="center", va="center", fontsize=13)

ax.add_patch(plt.Rectangle((-0.56, 1.04), 0.30, 0.26, fc="0.85", ec="k"))  # 齿1
ax.add_patch(plt.Rectangle((0.26, 1.04), 0.30, 0.26, fc="0.85", ec="k"))   # 齿2
ax.text(-0.41, 1.17, "齿1", ha="center", fontsize=10)
ax.text(0.41, 1.17, "齿2", ha="center", fontsize=10)

def arrow(p1, p2, rad=0.0, ls="-", color="tab:green"):
    ax.add_patch(FancyArrowPatch(p1, p2, connectionstyle=f"arc3,rad={rad}",
                                 arrowstyle="-|>", mutation_scale=22,
                                 lw=2.8, color=color, linestyle=ls, zorder=5))

# 主回路 ①→④ 全程走铁
arrow((-0.50, 0.28), (-0.41, 1.00), rad=0.25)                # ① N→气隙→齿1
arrow((-0.25, 1.55), (0.25, 1.55), rad=-0.45)                # ② 齿1→定子轭→齿2
arrow((0.41, 1.00), (0.50, 0.28), rad=-0.25)                 # ③ 齿2→气隙→S
arrow((0.52, -0.15), (-0.52, -0.15), rad=0.55, color="tab:purple")  # ④ S→转子轭→N
ax.text(-1.15, 0.75, "①", fontsize=15, color="tab:green")
ax.text(0.0, 1.80, "② 定子轭(横向回程)", ha="center", fontsize=10, color="tab:green")
ax.text(1.15, 0.75, "③", fontsize=15, color="tab:green")
ax.text(0.0, -0.85, "④ 转子轭(横向回程)", ha="center", fontsize=10, color="tab:purple")
ax.text(-0.80, 0.62, "气隙", fontsize=9)
ax.text(0.66, 0.62, "气隙", fontsize=9)

# 极间漏磁: 老板直觉命中的那 10~30%
arrow((-0.35, 0.50), (0.35, 0.50), rad=-0.45, ls="--", color="tab:red")
ax.text(0.0, 0.78, "极间漏磁(少数派, σ≈1.1~1.3待核)", ha="center", fontsize=9, color="tab:red")

ax.text(0, 2.02, "磁通闭合回路: 几何绕远路 = 磁学捷径(全程走铁, 空气才贵)",
        ha="center", fontsize=13)
ax.text(0, -2.12,
        "主回路①→④: N→气隙→齿1→定子轭→齿2→气隙→S→转子轭→回N   |   "
        "定子轭/转子轭=横向回程总线, 磁钢内侧S面=中转站非终点",
        ha="center", fontsize=9)
