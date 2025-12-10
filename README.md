# KiCad-JLC 全流程效率工具集

本系列工具旨在打通从 KiCad 元件选型到 JLCPCB 生产下单的完整工作流，提供极致的效率和便利性。

这套工具集包含两个项目，分别对应硬件开发中的两个关键阶段：

### **阶段一：原理图设计 & 元件属性填充**

- **工具**：[**LCSC-KiCad-Helper**](https://github.com/wlianmin/LCSC-KiCad-Helper) (浏览器油猴脚本)
- **作用**：当你在立创商城进行元件选型时，此脚本可以一键抓取元件的**制造商型号(MPN)**、**嘉立创编号(LCN)**、**品牌**和**规格参数**，并将其格式化为可直接粘贴到 KiCad 符号属性中的格式。它解决了在设计阶段手动录入大量元件数据的痛点。

### **阶段二：生产文件导出**

- **工具**：**KiCad to JLC PCB Tools** (即本项目，Python 脚本)
- **作用**：当你完成 PCB 设计后，需要导出物料清单(BOM)和坐标文件给工厂。本项目中的脚本，可以将 KiCad 导出的原始 CSV 文件，一键转换为 JLCPCB 生产系统完全兼容的格式，并能自动处理 DNP 元件的过滤。

**推荐工作流**：
1. 在 KiCad 设计原理图时，使用 `LCSC-KiCad-Helper` 快速为元器件添加准确的 LCN、MPN 等信息。
2. 完成 PCB 设计后，从 KiCad 导出 BOM 和坐标文件。
3. 使用本项目的 `kbom2jlc.py` 和 `kpos2jlc.py` 脚本，将导出的文件转换为 JLC 格式，然后上传到 JLCPCB 网站即可。

---

## 关于本项目：KiCad to JLC PCB Tools

本项目（即阶段二的工具）专注于解决**生产阶段**的文件格式转换问题。我们追求的是极致的简洁与离线操作。

### 功能 | Features

- **BOM 转换**: 将 KiCad 标准的 BOM 文件转换为 JLCPCB 要求的格式，自动映射列并处理编码问题。
- **坐标文件转换**: 将 KiCad 的坐标文件 (Pick and Place) 转换为 JLCPCB 兼容的格式，包括层(Layer)和旋转(Rotation)的正确映射。
- **自动过滤**: 在 BOM 转换过程中，自动识别并排除标记为 "DNP" (Do Not Populate) 、"Exclude from Board" 或 "Exclude from BOM" 的元件。
- **命令行界面**: 简单易用，通过命令行直接调用脚本，方便集成到自动化流程中。
- **详细报告**: 每个脚本执行后都会在控制台打印详细的转换报告，让你清楚地知道哪些数据被处理和排除了。

### 文件说明 | File Descriptions

- `py/kbom2jlc.py`: 用于转换 **物料清单 (BOM)** 文件。
- `py/kpos2jlc.py`: 用于转换 **元件坐标 (Pick and Place)** 文件。

### 环境要求 | Prerequisites

- Python 3

### 如何使用 | Usage

无需安装，只需将 `py` 文件夹放置在您的项目中即可。通过以下命令使用脚本：

#### 1. 转换 BOM 文件

该脚本会读取您的 KiCad BOM，并生成一个名为 `<输入文件名>-JLC.csv` 的新文件。

```bash
python3 py/kbom2jlc.py [你的KiCad_BOM_文件.csv]
```

**BOM 列映射关系:**

| KiCad 列    | JLCPCB 列     | 备注                   |
| ----------- | ------------- | ---------------------- |
| `Value`     | `Comment`     | 元件值/型号 (必需)     |
| `Desc`      | `Description` | 元件主要描述 (可选)    |
| `Reference` | `Designator`  | 位号 (必需)            |
| `Footprint` | `Footprint`   | 封装 (必需)            |
| `Qty`       | `Quantity`    | 数量 (可选)            |
| `LCN`       | `嘉立创编号`  | 立创商城元件编号，如：C28233 (可选) |
| `MPN`       | `MPN`         | 制造商零件编号 (可选)  |
| `VDR`       | `VDR`         | 供应商 (可选)          |


#### 2. 转换坐标文件

该脚本会读取您的 KiCad 坐标文件，并生成一个名为 `<输入文件名>-JLC.csv` 的新文件。

```bash
python3 py/kpos2jlc.py [你的KiCad_坐标_文件.csv]
```

**坐标文件列映射关系:**

| KiCad 列  | JLCPCB 列    | 备注                          |
| --------- | ------------ | ----------------------------- |
| `Ref`     | `Designator` | 位号                          |
| `Package` | `Footprint`  | 封装                          |
| `PosX`    | `Mid X`      | X轴中心坐标 (单位: mm)        |
| `PosY`    | `Mid Y`      | Y轴中心坐标 (单位: mm)        |
| `Side`    | `Layer`      | `top` -> `T`, `bottom` -> `B` |
| `Rot`     | `Rotation`   | 旋转角度                      |
| `Val`     | `Comment`    | 元件值                        |

### 贡献 | Contributing

欢迎提交 Pull Request 或报告 Issues，以帮助改进这个工具。

### 许可证 | License

This project is licensed under the MIT License.
>>>>>>> master
