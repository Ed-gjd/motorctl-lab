# motorctl-lab · FOC 电机控制学习实验台

从零到专家的 FOC（磁场定向控制）学习实验：总路书、G0–G5 分级讲义、motulator 仿真实验与硬件分析记录。

## 目录

- `FOC学习总路书-2026-10.md` — 总纲、信息纪律与信源栈
- `G0-讲义.md` … `G5-附-拖动法测磁链.md` — 分级讲义
- `sim/` — motulator 仿真实验：Kp 对比、速度环带宽、母线电压、极对数、重惯量
- `打卡本.md` — 门禁进度
- `src/motulator-0.9.0/` — 仿真依赖（MIT，见其 LICENSE）

## 运行

```bash
python3 -m venv ~/motorctl-venv
source ~/motorctl-venv/bin/activate
pip install -e src/motulator-0.9.0
cd sim
python run_with_figs.py <例程.py> <输出前缀>
```

## 状态

- G0 理论/仿真：5 组仿真实验图已完成，证据在 `sim/`
- G1 起：实机与电流环等尚未完成

## 第三方与许可

- motulator：MIT License（Aalto Electric Drives），LICENSE 随源码保留
- DengFOC 参考原理图：GPL-2.0，不随本仓库分发，见上游 `ToanTech/DengFOC_Lib`
- 本项目许可证：暂未声明（默认保留所有权利）；如需引用或复用，请先联系作者
