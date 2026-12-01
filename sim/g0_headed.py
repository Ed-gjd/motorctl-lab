# g0_headed.py — 有头安全网版跑法
# 用法: ~/motorctl-venv/bin/python g0_headed.py <官方例程.py> <输出前缀>
# 流程: exec 官方文件原文(一字不改) → plt.show() 弹真窗口(阻塞到你关窗)
#       → 关窗/断连异常一律捕获 → finally 补存 PNG(保底产物)
import sys
import matplotlib.pyplot as plt

src, prefix = sys.argv[1], sys.argv[2]
exec(compile(open(src, encoding="utf-8").read(), src, "exec"), {"__name__": "sim_main"})
# 关键顺序: 先存后弹——有头模式关窗会销毁图形对象, show 之后再 savefig 只会存到 0 张
n = 0
for num in plt.get_fignums():
    n += 1
    plt.figure(num).savefig(f"{prefix}_fig{n}.png", dpi=110)
print(f"[headed] {prefix}: 已先落 {n} 张 PNG -> {prefix}_fig*.png, 现在弹窗")
try:
    plt.show()
except Exception as e:
    print(f"[headed] 窗口关闭时连接被拆(WSLg怪癖,无害): {type(e).__name__}: {e}")
