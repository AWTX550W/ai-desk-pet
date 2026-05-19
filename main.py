"""AI 程序员桌宠 - 主入口

启动方式：
    python main.py                         # 使用 config.py 中的配置
    set GITHUB_TOKEN=ghp_xxx               # 设置 GitHub Token
    set GITHUB_USERNAME=your_name          # 设置 GitHub 用户名
    python main.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from asset_generator import check_assets_exist
from config import GITHUB_TOKEN, GITHUB_USERNAME, CAMERA_ENABLED
from state_manager import StateManager
from github_monitor import GitHubMonitor
from reminder import ReminderManager
from pet_window import PetWindow


def main():
    print("=" * 50)
    print("  🤖 AI 程序员桌宠 v1.0")
    print("=" * 50)

    # 1. 检查/生成素材
    check_assets_exist()

    # 2. 打印配置信息
    print(f"\n[配置] GitHub 用户名: {GITHUB_USERNAME or '❌ 未设置'}")
    print(f"[配置] GitHub Token: {'✓ 已设置' if GITHUB_TOKEN else '❌ 未设置'}")
    print(f"[配置] 摄像头: {'✓ 已启用' if CAMERA_ENABLED else '❌ 已禁用'}")
    print(f"[配置] 提醒间隔: 60 分钟\n")

    if not GITHUB_USERNAME:
        print("⚠️  未检测到 GitHub 用户名！")
        print("   请设置环境变量后重新运行：")
        print("   set GITHUB_USERNAME=你的用户名")
        print("   或在 config.py 中直接填写\n")
        print("   当前将使用默认表情（普通）\n")

    # 3. 初始化各模块
    state_manager = StateManager()
    github_monitor = GitHubMonitor()
    reminder_manager = ReminderManager()

    # 4. 初始化摄像头（可选）
    camera_monitor = None
    if CAMERA_ENABLED:
        try:
            from camera_monitor import CameraMonitor
            camera_monitor = CameraMonitor()
            print("[摄像头] 模块已加载，启动后将自动监控\n")
        except ImportError as e:
            print(f"[摄像头] 依赖未安装: {e}")
            print("   运行: pip install opencv-python mediapipe\n")
        except Exception as e:
            print(f"[摄像头] 初始化失败: {e}\n")

    # 5. 创建窗口并启动
    app = PetWindow(state_manager, reminder_manager, github_monitor, camera_monitor)
    app.run()


if __name__ == "__main__":
    main()
