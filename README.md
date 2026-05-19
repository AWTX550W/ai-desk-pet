# 🤖 AI 程序员桌宠

> 一个住在你桌面右下角的像素机器人，盯着你的 GitHub 提交和摄像头表情，实时切换 18 种心情 —— 你摸鱼它生气，你离开它孤单，你回来它偷看。

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)

---

## ✨ 它能做什么

| 能力 | 说明 |
|------|------|
| **GitHub 联动** | 读取 7 天提交次数 → 自动切换表情（狂喜/开心/普通/无聊/难过） |
| **摄像头感知** | MediaPipe 人脸 478 点检测 → 专注/摸鱼/离开/打哈欠，状态突变还会触发"震惊"和"偷看" |
| **气泡关心语** | 每次表情切换弹出一句关心话，带冷却防刷屏 |
| **定时催休息** | 每工作 60 分钟弹窗催你，打哈欠也会触发 |
| **18 种表情** | 像素风机器人，每种都有独特配色和装饰细节 |
| **桌面置顶** | 无标题栏窗口，拖动移动，右键菜单手动切表情 |
| **零配置可用** | 不填 GitHub、不开摄像头也能跑，默认显示"普通"表情 |

## 🎭 全部 18 种表情

| # | 表情 | 触发方式 | 特征 |
|---|------|---------|------|
| 1 | 🥳 狂喜 | 7 天提交 ≥ 30 次 + 专注 | 星星眼 + 彩带 + 金色身体 |
| 2 | 😊 开心 | 提交活跃 / 专注看屏幕 | 弯弯笑眼 + 腮红 |
| 3 | 😐 普通 | 正常提交节奏 | 圆眼 + 直线嘴 |
| 4 | 🥱 无聊 | 7 天提交仅 1-2 次 | 半闭眼 + 波浪嘴 + 灰色身体 |
| 5 | 😢 难过 | 7 天零提交 | 下垂眉 + 泪珠 + 倒弧嘴 |
| 6 | ☕ 催休息 | 定时提醒 / 打哈欠 | 闭眼 + Zzz + 咖啡杯 |
| 7 | 😴 睡觉 | 深夜 / 长时间无操作 | 闭眼 + Zzz + 深蓝身体 |
| 8 | 😡 生气 | 摸鱼被抓 | 怒眉 + 咬牙 + 怒气符号 + 红色身体 |
| 9 | 😱 震惊 | 从专注突然变摸鱼 | O 型眼 + O 型嘴 + 闪电 + 黄色身体 |
| 10 | 🥺 孤单 | 离开座位 > 5 分钟 | 偏瞳 + 泪珠 + 省略号 + 暗色身体 |
| 11 | 🫣 偷看 | 离开后刚回来 | 半闭眼 + 偷窥瞳 + 粉色身体 |
| 12 | 🤔 思考 | 低头 + 静止 | 向上看 + 歪嘴 + 问号 + 蓝色身体 |
| 13 | 😉 眨眼 | 手动 / 卖萌 | 一眼闭 + 吐舌头 + 粉色身体 |
| 14 | ❤️ 爱心 | 手动 / 被关心 | 爱心眼 + 红心飘出 + 玫红身体 |
| 15 | 😎 耍酷 | 手动 / 代码写完 | 墨镜 + 竖大拇指 + 深蓝身体 |
| 16 | 🍚 饿了 | 饭点 / 手动 | 大圆眼 + 张嘴 + 饭团图标 + 橙黄身体 |
| 17 | 💃 跳舞 | 手动 / 超级开心 | 笑眼 + 举手 + 音符 + 紫色身体 |
| 18 | 😰 紧张 | 手动 / 压力大 | 波浪嘴 + 汗珠 + 压力线 + 青色身体 |

## 🧠 状态决策逻辑

多数据源融合，优先级从高到低：

```
催休息模式（最高）
    ↓
摄像头实时状态
    ├── 离开 → 孤单
    ├── 专注→摸鱼 突变 → 震惊
    ├── 摸鱼 → 生气
    ├── 专注 → 开心/狂喜
    ├── 低头 → 思考
    ├── 打哈欠 → 催休息
    └── 离开→回来 突变 → 偷看
    ↓
GitHub 提交基础表情
    ├── ≥30 次 → 狂喜
    ├── ≥10 次 → 开心
    ├── ≥3 次 → 普通
    ├── ≥1 次 → 无聊
    └── 0 次 → 难过
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

> 不需要摄像头？只装基础依赖即可：`pip install Pillow requests schedule`

### 2. 配置 GitHub（可选）

**方式一：环境变量（推荐，不暴露 Token）**

```bash
# Windows CMD
set GITHUB_USERNAME=你的用户名
set GITHUB_TOKEN=ghp_xxxxxxxxxxxx

# PowerShell
$env:GITHUB_USERNAME = "你的用户名"
$env:GITHUB_TOKEN = "ghp_xxxxxxxxxxxx"
```

**方式二：修改 config.py**

编辑 `config.py` 中的 `GITHUB_USERNAME` 和 `GITHUB_TOKEN` 默认值。

### 3. 运行

```bash
python main.py
```

桌宠会出现在屏幕右下角。

### 4. 桌面快捷启动（可选）

在桌面创建 `AI桌宠.bat`：

```bat
@echo off
cd /d "C:\你的路径\ai-desk-pet"
python main.py
```

## 📷 摄像头模块详解

### 识别能力

| 状态 | 检测方式 | 触发表情 |
|------|---------|---------|
| 专注 (focus) | 头部正对屏幕，yaw/pitch < 阈值 | 😊 开心 / 🥳 狂喜 |
| 摸鱼 (distracted) | 低头/偏头，yaw 或 pitch 超阈值 | 😡 生气 / 😱 震惊 |
| 离开 (away) | 连续帧未检测到人脸 | 🥺 孤单 |
| 打哈欠 (yawning) | 嘴巴张开比 > 阈值 | ☕ 催休息 |
| 在座 (present) | 回到座位但无特殊姿态 | 回到基础表情 |

### 技术细节

- 使用 MediaPipe FaceLandmarker（478 点模型），非旧版 `mp.solutions`
- 每 2 秒采样一帧，降至 320×240，CPU 占用极低
- 状态防抖：连续 3 次相同判断才切换，避免闪烁
- 右键菜单可随时开关摄像头

### 首次运行

摄像头模块需要 `face_landmarker.task` 模型文件（3.6MB）。首次启动时会自动下载到项目根目录。如果下载失败，手动下载：

```bash
curl -O https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
```

## 🔑 GitHub Token 申请

1. GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate new token，权限只需勾选 **public_repo**
3. 复制 `ghp_` 开头的 Token，设置到环境变量或 config.py

> ⚠️ Token 不要硬编码提交到 GitHub！建议用环境变量。

## 📂 项目结构

```
ai-desk-pet/
├── main.py                  # 主入口
├── config.py                # 全局配置（状态/阈值/气泡消息）
├── state_manager.py         # 表情状态管理（多数据源融合 + 优先级决策）
├── asset_generator.py       # 像素素材生成器（18 种表情）
├── camera_monitor.py        # 摄像头状态识别（MediaPipe FaceLandmarker）
├── github_monitor.py        # GitHub API 监控
├── reminder.py              # 定时休息提醒
├── pet_window.py            # GUI 窗口 + 气泡关心语
├── requirements.txt         # 依赖清单
├── .gitignore
├── README.md
└── assets/                  # 像素素材（自动生成，无需手动放）
    ├── pet_celebrating.png
    ├── pet_happy.png
    ├── pet_normal.png
    ├── pet_bored.png
    ├── pet_sad.png
    ├── pet_rest.png
    ├── pet_sleeping.png
    ├── pet_angry.png
    ├── pet_shocked.png
    ├── pet_lonely.png
    ├── pet_peeking.png
    ├── pet_thinking.png
    ├── pet_wink.png
    ├── pet_love.png
    ├── pet_cool.png
    ├── pet_hungry.png
    ├── pet_dancing.png
    └── pet_sweat.png
```

## 🎮 操作

| 操作 | 效果 |
|------|------|
| 左键拖动 | 移动桌宠 |
| 右键 | 功能菜单（手动切表情、摄像头/提醒开关、退出） |
| 点击气泡 | 关闭气泡 |
| 点击提醒弹窗 | 关闭提醒 |

## 📦 打包为 EXE

```bash
pip install pyinstaller

# 基础版（无摄像头，体积小）
pyinstaller --onefile --windowed --name "AI程序员桌宠" --add-data "assets;assets" main.py

# 完整版（含摄像头，体积大 ~150MB）
pyinstaller --onefile --windowed --name "AI程序员桌宠-完整版" \
    --add-data "assets;assets" \
    --add-data "face_landmarker.task;." \
    main.py
```

### Windows 开机自启

1. `Win + R` → 输入 `shell:startup` → 回车
2. 把 exe 的快捷方式放进去

## ⚠️ 常见问题

| 问题 | 解决 |
|------|------|
| `No module named 'PIL'` | `pip install Pillow` |
| `No module named 'cv2'` | `pip install opencv-python` |
| `No module named 'mediapipe'` | `pip install mediapipe` |
| 摄像头打不开 | 检查是否被其他程序占用 / Windows 隐私设置允许相机访问 |
| GitHub API 401 | Token 无效或过期，重新生成 |
| GitHub API 403 | 未设 Token 速率限制 60 次/时，设 Token 后 5000 次/时 |
| 窗口背景不透明 | `-transparentcolor` 仅 Windows 支持，macOS/Linux 会有白底 |
| exe 过大 | 正常现象，用 venv 只装必要依赖可减小体积 |
| exe 找不到 assets | 确认 `--add-data "assets;assets"` 参数正确 |
| exe 闪退 | CMD 里运行 exe 查看报错信息 |

## 🛠️ 技术栈

| 技术 | 用途 |
|------|------|
| Python 3.10+ | 主语言 |
| tkinter | GUI（零额外依赖） |
| Pillow | 像素素材程序化生成 |
| requests | GitHub REST/GraphQL API |
| schedule | 定时任务调度 |
| OpenCV | 摄像头帧读取 |
| MediaPipe 0.10+ | FaceLandmarker 人脸 478 点检测 |

## 📄 许可证

MIT License
