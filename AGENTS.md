# AGENTS.md — motorctl-lab 岗位说明书

本目录 = FOC 学习实验室：路书 / 打卡 / 仿真脚本 / 板端草码 / DIY 设计稿都落这里。
总纲见 `FOC学习总路书-2026-10.md`（§0 信息纪律四原则是本目录最高条款）。

## 工具链

- 仿真：motulator v0.7.x（venv：`~/motorctl-venv`，`pip install motulator`；WSL 侧）
- 上板（待 G1）：Arduino CLI 或 PlatformIO + SimpleFOC（版本到时装时锁定，写回本文件）
- 硬件（待到货）：云台电机 2806 / AS5600 / DengFOC 或 SimpleFOC shield / 12V 电源
- 到货后调试：全局技能 `motor-bringup`（说"上电测试"载入）

## 编码规范

- 仿真脚本 Python，放 `sim/`；板端草码 Arduino C++，放 `fw/`；设计稿放 `hw/`
- 每个文件头注明：日期 + 对应路书关卡（如 `<!-- L3-G0 2026-10-xx -->`）
- 从网上抄的代码段：注释里写明出处 URL（P2/P4）

## 验证要求

- 信息纪律四原则（路书 §0）：P1 信息源核准 / P2 技巧网上找 / P3 代码与官方文档第一优先 / P4 链接清晰可核
- 可粘贴命令必须实测或核对 argparse 后才交付
- 价格一律淘宝实测，不用文章数字做预算
- 门禁归人盖章，AI 只备菜；打卡见 `打卡本.md`

## 硬件上下文

（待 G1 硬件到货后回填：主控引脚表 / 接线图 / 电源规格 / 编码器安装参数）
