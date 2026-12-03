# ⚡ HyperPresenter Studio

<p align="center">
  <b>Human-AI Tech Video Pipeline: Design-Token Prototypes, HyperFrames GSAP Motion, OpenCV EMA Face-Tracking & JianYing/CapCut Draft Assembly.</b>
  <br />
  面向技术演示与开发者口播的 4 阶段人机协同视频流水线：从设计原型与代码动效，到人脸平滑追踪与剪映桌面端草稿自动注入。
</p>

<p align="center">
  <a href="https://github.com/Bruceqiu67/hyper-presenter-studio/actions/workflows/ci.yml">
    <img src="https://github.com/Bruceqiu67/hyper-presenter-studio/actions/workflows/ci.yml/badge.svg" alt="CI" />
  </a>
  <img src="https://img.shields.io/badge/Python-%E2%89%A53.10-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/OpenCV-EMA%20Face%20Tracking-5C3EE8?style=flat-square&logo=opencv&logoColor=white" alt="OpenCV" />
  <img src="https://img.shields.io/badge/Node.js-%E2%89%A520.0-339933?style=flat-square&logo=node.js&logoColor=white" alt="Node.js" />
  <img src="https://img.shields.io/badge/Dual_Aspect_Ratio-16%3A9%20%7C%209%3A16-blueviolet?style=flat-square" alt="Dual Ratio" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="License" />
</p>

---

## 💡 Why HyperPresenter Studio? (四权分立架构)

在制作 CLI / SaaS / AI 工具演示口播视频时，纯真人口播缺乏视觉冲击力，而纯代码视频（Remotion / HyperFrames）剪辑真实人像与音频又极其笨重。**HyperPresenter Studio** 将生产链路拆解为 4 个确定性阶段，原生支持 **横屏 16:9 与竖屏 9:16 双画幅**：

```mermaid
flowchart LR
    subgraph P1["Stage 1 · Prototype"]
        A1["OpenDesign Generator"] --> A2["HTML Prototypes + Design Tokens<br/>(16:9 & 9:16)"]
    end

    subgraph P2["Stage 2 · Code Motion"]
        A2 --> B1["HyperFrames / GSAP Engine"]
        B1 --> B2["1080P 60fps Motion B-Roll"]
    end

    subgraph P3["Stage 3 · Presenter A-Roll"]
        B2 --> C1["Teleprompter & Cue Generator"]
        C1 --> C2["Timed Talking-Head Recording"]
    end

    subgraph P4["Stage 4 · Automated Assembly"]
        B2 & C2 --> D1["OpenCV Haar + EMA Face Tracking"]
        D1 --> D2["FFmpeg Compositing (Bubble / Split / Dynamic)"]
        D2 --> D3["JianYing / CapCut Draft JSON Injection"]
    end
```

---

## 🌟 Core Technical Highlights (核心技术亮点)

1. **双画幅 Design Tokens 与自动化截屏走查 (`01_prototype_opendesign/` & `scripts/`)**
   - Python 生成多主题视觉原型（`ink-wash` / `prismatic-aurora` / `cyber-dark` / `matrix-neon` / `cyber-purple`）与标准 JSON Design Tokens。
   - 配套 Puppeteer 无头浏览器脚本 `scripts/capture_demo_shots.js`，一键捕获三幕 `1920×1080` 静态预览图，支持环境变量 `CHROME_EXECUTABLE_PATH` 与 `OUTPUT_DIR` 跨平台配置。
2. **HyperFrames / GSAP 确定性代码动效 (`02_motion_hyperframes/`)**
   - 基于单一暂停 GSAP 时间轴驱动终端演示与卡片动画，无头渲染 60fps 高保真演示 B-Roll。
3. **OpenCV EMA 平滑人脸追踪与自适应遮罩合成 (`04_assembly_capcut/core_utils.py`)**
   - 采用 **OpenCV Haar 级联检测 + YCrCb 肤色质心兜底 + 指数移动平均（EMA）轨迹滤波**，消除手持/晃动抖动并稳定锁定人眼黄金比例区域。
   - Pillow 程序化生成抗锯齿圆角窗口/发光圆环遮罩，支持 **Bubble / Split / Dynamic Cutaways** 三种剪辑构图及 16:9 / 9:16 自动重定帧。
4. **剪映 / CapCut 桌面端草稿逆向注入 (`04_assembly_capcut/assemble_draft.py`)**
   - 跨平台自动嗅探本地剪映/CapCut 草稿目录（Windows / macOS），自动生成草稿工程并向 `root_meta_info.json` 置顶注册，零手动拖拽即可在桌面端继续精修。
5. **统一编排 CLI 与自动化测试 (`run_pipeline.py` & `tests/`)**
   - 单一入口控制 4 阶段流水线与资产健康检查，配套 GitHub Actions CI 自动化单元测试。

---

## 🚀 Quick Start (快速启动)

### 1. 环境准备

需要 **Python 3.10+**、**Node.js 20+** 与系统 PATH 中的 **FFmpeg**。

```bash
git clone https://github.com/Bruceqiu67/hyper-presenter-studio.git
cd hyper-presenter-studio

# 安装 Python 依赖 (OpenCV, Pillow, NumPy)
pip install -r requirements.txt

# (可选) 全局安装 HyperFrames 代码动效渲染引擎
npm install -g hyperframes
```

### 2. 统一流水线总控 CLI (`run_pipeline.py`)

```bash
# 查看全流程 4 阶段资产健康状态
python run_pipeline.py --status

# Stage 1: 生成 UI 原型与 Design Tokens
python run_pipeline.py --step 1 --theme ink-wash

# Stage 1.5: 捕获三幕 1080P 原型走查图（支持 CHROME_EXECUTABLE_PATH / OUTPUT_DIR 环境变量）
python run_pipeline.py --capture-demo

# Stage 2: 编译 HyperFrames 60FPS 代码动效 B-Roll
python run_pipeline.py --step 2

# Stage 3: 生成秒级分镜卡点与提词指南 (16:9 & 9:16)
python run_pipeline.py --step 3

# Stage 4: 将录制的 presenter.mp4 放入 03_presenter_aroll/ 后执行全自动追踪总装与剪映注入
python run_pipeline.py --step 4
```

### 3. 运行单元测试

```bash
pip install pytest
pytest tests/ -v
```

---

## 📂 Repository Layout (仓库目录)

```text
hyper-presenter-studio/
├── 01_prototype_opendesign/     # Stage 1: 多主题 UI 原型与 JSON Design Tokens 生成器
├── 02_motion_hyperframes/       # Stage 2: HyperFrames + GSAP 代码动效 B-Roll 工程
├── 03_presenter_aroll/          # Stage 3: 秒级口播提词卡与双画幅摄制蓝图生成器
├── 04_assembly_capcut/          # Stage 4: OpenCV EMA 人脸追踪、剪辑提案与剪映草稿注入引擎
│   ├── core_utils.py            #   资产发现、程序化遮罩、Haar+EMA 人脸追踪、草稿索引注册
│   ├── propose_edit_schemes.py  #   3 套剪辑提案抽帧预览生成器
│   ├── chatcut_auto_assembly.py #   Bubble / Split / Dynamic 自动合成出片引擎
│   └── assemble_draft.py        #   剪映 / CapCut 桌面端草稿目录嗅探与 JSON 注入
├── scripts/capture_demo_shots.js# Puppeteer 跨平台三幕高清原型截屏脚本
├── tests/test_core_pipeline.py  # 核心模块确定性单元测试
├── assets/                      # 基础通用视觉素材
├── run_pipeline.py              # 统一 4 阶段流水线总控 CLI
├── ARCHITECTURE.md              # 系统架构设计文档
├── WORKFLOW_SOP.md              # 导演级人机协同作业规约
├── SKILL.md                     # AI Agent Skill 规范
└── .github/workflows/ci.yml     # GitHub Actions 自动化 CI
```

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
