# run_with_figs.py — G0 实验通用小跑器
# 用法: MPLBACKEND=Agg ~/motorctl-venv/bin/python run_with_figs.py <例程.py> <输出前缀>
# 目的: 官方例程原文照跑(exec 不改一字, P3), 只在末尾把图存成 PNG——
#       不直接跑是因为工具会话里 plt.show() 会卡住终端; Agg 后端 + savefig 出文件,
#       你在 Windows 侧双击看图 (sim\)
# 出处: 包装器 = 本项目自造; 被包例程 = motulator-0.8.2 官方原文
import sys
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

src, prefix = sys.argv[1], sys.argv[2]
exec(compile(open(src, encoding="utf-8").read(), src, "exec"), {"__name__": "sim_main"})

n = 0
for num in plt.get_fignums():
    n += 1
    plt.figure(num).savefig(f"{prefix}_fig{n}.png", dpi=110)
print(f"[run_with_figs] {prefix}: 已存 {n} 张图 -> {prefix}_fig*.png")
