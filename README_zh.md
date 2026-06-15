# Arduino Assistant（中文文档）

> **从意图到原型，从代码到电路，从面包板到产品。**  
> AI 驱动的全生命周期嵌入式开发工具包。Claude Code Skill。

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)

---

## 这是什么？

你描述想法，Arduino Assistant **设计硬件方案**、**生成代码**、**从代码逆向推断电路**、**智能分析串口数据**、**编译前预测错误**、**将原型演进为产品级设计**。

一切都在终端里完成——每个决策都有 AI 推理支撑。

```
你：  "我想做一个能检测土壤湿度并自动浇水的智能花盆"
AI：  → 推荐 ESP32 + 电容式土壤传感器 + DHT22 + 继电器
      → 规划管脚（零冲突，避开 ADC2/Boot 限制）
      → 生成完整代码（状态机 + MQTT 远程监控 + OLED 显示）
      → 输出接线图 + 物料清单（含价格和采购渠道）
      → 验证 8 种架构的内存预算
```

---

## 🎯 五大创新模块

### 🚀 模块一：意图→原型
**"我想做……" → 完整硬件设计 + 代码**

- 解析自然语言描述的项目需求
- 推荐最优硬件组合（含成本/功耗/精度对比表）
- 自动分配无冲突管脚（跨 AVR/ESP32/RP2040/nRF52 验证）
- 从 7 套实战项目模板生成完整 .ino 文件
- 输出 ASCII 接线图

### 🔍 模块二：代码→电路（逆向工程）
**给一段代码 → 还原物理电路**

- 通过静态分析提取库引用、管脚使用、通信协议
- 推断 I2C/SPI 总线拓扑和设备连接关系
- 检测电压不兼容（5V 传感器接 3.3V 板子）
- 生成含型号、价格、采购渠道的物料清单（BOM）

### 📊 模块三：智能串口监控
**原始串口字节 → 结构化数据 + 异常检测**

- 自动识别格式（JSON / CSV / key:value / NMEA GPS）
- 标记异常：SPIKE（突变 >3 倍）、STUCK（传感器冻结）、SILENCE（通信断开）
- 根据数据模式建议可视化方案

### 🧠 模块四：预测式知识图谱
**在你上传代码之前发现问题**

- 编译前冲突预警（DHT22+ESP32+DeepSleep 时序冲突、HC-SR04 5V→3.3V 等）
- 15 种编译错误 + 7 种上传错误的人类可读解释
- 架构感知的管脚验证（Boot 引脚、ADC2/WiFi 冲突、INPUT_ONLY 引脚）

### 🏭 模块五：原型→产品
**面包板 → 可交付 PCB 规格，分钟级**

- 审计"原型债务"：阻塞式 delay、缺少看门狗、无错误恢复
- 9 大架构家族、30+ 板卡的内存估算
- 架构适配的优化建议（AVR 用 PROGMEM、RP2040 用 PIO）
- 生成产品化检查清单 + PCB 交接规格文档

---

## ⚡ 快速开始

### 安装为 Claude Code Skill（推荐）

```bash
git clone https://github.com/YOUR_USERNAME/arduino-skills.git ~/.claude/skills/arduino-skills
```

重启 Claude Code 后，当你提到 Arduino/ESP32/嵌入式/IoT，Skill 自动激活。

### 安装 CLI 工具（独立使用）

```bash
pip install arduino-skills
# 或从源码安装：
git clone https://github.com/YOUR_USERNAME/arduino-skills.git
cd arduino-skills
pip install -e .
```

```bash
# 分析 Arduino 代码
arduino-skills analyze my_project.ino

# 生成物料清单
arduino-skills hardware bom my_project.ino

# 验证管脚分配
arduino-skills hardware check-pins esp32:esp32:esp32 '[{"pin":7,"function":"digital_output"}]'

# 解析编译错误
arduino-skills debug compile build.log

# 估算内存
arduino-skills optimize memory my_project.ino --arch esp32:esp32:esp32
```

---

## 🧪 验证正确性

AI 的每个推荐都可以用确定性工具独立验证：

```bash
# 1. 静态分析 —— 这段代码到底用了什么？
arduino-skills analyze sketch.ino

# 2. 管脚冲突 —— 这些管脚会烧板子吗？
arduino-skills hardware check-pins esp32:esp32:esp32 '[...]'

# 3. 内存预算 —— 能装进这块板子吗？
arduino-skills optimize memory sketch.ino --arch arduino:avr:uno

# 4. 电路推断 —— 这段代码假设了什么硬件连接？
arduino-skills hardware circuit sketch.ino

# 5. BOM 验证 —— 需要买哪些元件？
arduino-skills hardware bom sketch.ino

# 6. 终极裁决 —— 编译它
arduino-cli compile --fqbn esp32:esp32:esp32 sketch.ino
```

**信任，但要验证。** 确定性工具为每个 AI 推荐提供了硬证据。

---

## 📚 知识库

| 参考文件 | 覆盖范围 | 大小 |
|----------|----------|------|
| `board-database.md` | 30 种板卡（AVR/ARM/ESP32/RP2040/nRF52/Teensy） | ~15 KB |
| `sensor-actuator-db.md` | 50+ 传感器/执行器 + 接线 + 已知问题 | ~18 KB |
| `error-patterns.md` | 15 编译 + 7 上传 + 10 运行时错误模式 | ~10 KB |
| `pin-conflict-matrix.md` | 5 大架构的管脚规则 | ~12 KB |
| `library-compatibility.md` | 跨架构库冲突 | ~5 KB |
| `optimization-patterns.md` | 内存/功耗/性能优化 | ~5 KB |
| `production-checklist.md` | 40+ 项原型→产品审计清单 | ~3 KB |

**总计约 70 KB 的结构化嵌入式知识** —— 可审查、可验证、可持续改进。

---

## 🤝 贡献

欢迎贡献！方式包括：

- 添加新的板卡定义 → 编辑 `references/board-database.md`
- 添加新传感器 → 编辑 `references/sensor-actuator-db.md`
- 添加错误模式 → 编辑 `references/error-patterns.md`
- 添加库冲突 → 编辑 `references/library-compatibility.md`
- 添加项目模板 → 放到 `assets/templates/`
- 改进脚本 → PR 欢迎！

详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

---

## 📄 许可证

Apache 2.0 — 详见 [LICENSE](LICENSE)。

---

*为 Arduino 社区用心构建。从面包板到产品——一个工具，端到端。*
