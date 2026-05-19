"""桌宠 GUI 窗口 - 无标题栏置顶窗口，支持拖动和表情切换，整合摄像头模块"""

import os
import time
import random
import tkinter as tk

from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_ALPHA,
    ALWAYS_ON_TOP, ASSETS_DIR, PET_STATES, CAMERA_ENABLED,
    BUBBLE_MESSAGES, BUBBLE_DISPLAY_SECONDS, BUBBLE_COOLDOWN_SECONDS
)
from state_manager import PetState


class PetWindow:
    """桌宠窗口管理器

    特性：
    - 无标题栏、置顶、半透明背景
    - 支持鼠标拖动
    - 表情切换动画
    - 右键菜单（含摄像头开关）
    - 定时 GitHub 刷新
    - 摄像头状态联动
    """

    def __init__(self, state_manager, reminder_manager, github_monitor, camera_monitor=None):
        self.state_manager = state_manager
        self.reminder_manager = reminder_manager
        self.github_monitor = github_monitor
        self.camera_monitor = camera_monitor

        # 拖动状态
        self._drag_x = 0
        self._drag_y = 0

        # 气泡冷却
        self._last_bubble_time = {}    # {category: last_timestamp}
        self._bubble_window = None
        self._bubble_hide_id = None

        # 构建 GUI
        self._create_window()
        self._create_pet_label()
        self._create_context_menu()
        self._create_reminder_popup()

        # 设置回调
        self.state_manager.set_on_state_change(self._on_state_change)

        # 加载初始表情
        self._load_state_image(self.state_manager.current_state)

        # 首次获取 GitHub 数据
        self._refresh_github()

        # 启动定时 GitHub 刷新
        self._start_github_polling()

        # 启动休息提醒
        self.reminder_manager.set_callbacks(
            on_remind=self._on_remind,
            on_rest_end=self._on_rest_end
        )
        self.reminder_manager.start()

        # 启动摄像头监控
        if self.camera_monitor is not None:
            self.camera_monitor.set_on_state_change(self._on_camera_state_change)
            self.camera_monitor.start()

    # ==================== GUI 构建 ====================

    def _create_window(self):
        """创建主窗口"""
        self.root = tk.Tk()
        self.root.title("AI 程序员桌宠")
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")

        # 无标题栏
        self.root.overrideredirect(True)

        # 置顶
        if ALWAYS_ON_TOP:
            self.root.attributes("-topmost", True)

        # 透明背景（Windows）
        self.root.attributes("-alpha", WINDOW_ALPHA)
        try:
            self.root.wm_attributes("-transparentcolor", "white")
        except Exception:
            pass

        # 背景色设为白色
        self.root.configure(bg="white")

        # 初始位置：屏幕右下角
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = screen_w - WINDOW_WIDTH - 50
        y = screen_h - WINDOW_HEIGHT - 80
        self.root.geometry(f"+{x}+{y}")

        # 鼠标事件绑定
        self.root.bind("<ButtonPress-1>", self._on_press)
        self.root.bind("<B1-Motion>", self._on_drag)
        self.root.bind("<ButtonPress-3>", self._show_context_menu)

    def _create_pet_label(self):
        """创建显示宠物表情的 Label"""
        self.pet_label = tk.Label(
            self.root,
            bg="white",
            borderwidth=0,
            highlightthickness=0
        )
        self.pet_label.pack(fill=tk.BOTH, expand=True)
        self.pet_label.bind("<ButtonPress-1>", self._on_press)
        self.pet_label.bind("<B1-Motion>", self._on_drag)
        self.pet_label.bind("<ButtonPress-3>", self._show_context_menu)

    def _create_context_menu(self):
        """创建右键菜单"""
        self.context_menu = tk.Menu(self.root, tearoff=0)

        self.context_menu.add_command(
            label="🔄 刷新 GitHub",
            command=self._refresh_github
        )
        self.context_menu.add_separator()

        # 手动表情切换
        self.context_menu.add_command(
            label="🥳 狂喜",
            command=lambda: self.state_manager.force_state(PetState.CELEBRATING)
        )
        self.context_menu.add_command(
            label="😊 开心",
            command=lambda: self.state_manager.force_state(PetState.HAPPY)
        )
        self.context_menu.add_command(
            label="😐 普通",
            command=lambda: self.state_manager.force_state(PetState.NORMAL)
        )
        self.context_menu.add_command(
            label="🥱 无聊",
            command=lambda: self.state_manager.force_state(PetState.BORED)
        )
        self.context_menu.add_command(
            label="😢 难过",
            command=lambda: self.state_manager.force_state(PetState.SAD)
        )
        self.context_menu.add_command(
            label="😡 生气",
            command=lambda: self.state_manager.force_state(PetState.ANGRY)
        )
        self.context_menu.add_command(
            label="😱 震惊",
            command=lambda: self.state_manager.force_state(PetState.SHOCKED)
        )
        self.context_menu.add_command(
            label="🥺 孤单",
            command=lambda: self.state_manager.force_state(PetState.LONELY)
        )
        self.context_menu.add_command(
            label="🫣 偷看",
            command=lambda: self.state_manager.force_state(PetState.PEEKING)
        )
        self.context_menu.add_command(
            label="🤔 思考",
            command=lambda: self.state_manager.force_state(PetState.THINKING)
        )
        self.context_menu.add_command(
            label="😴 睡觉",
            command=lambda: self.state_manager.force_state(PetState.SLEEPING)
        )
        self.context_menu.add_command(
            label="😉 眨眼",
            command=lambda: self.state_manager.force_state(PetState.WINK)
        )
        self.context_menu.add_command(
            label="❤️ 爱心",
            command=lambda: self.state_manager.force_state(PetState.LOVE)
        )
        self.context_menu.add_command(
            label="😎 耍酷",
            command=lambda: self.state_manager.force_state(PetState.COOL)
        )
        self.context_menu.add_command(
            label="🍚 饿了",
            command=lambda: self.state_manager.force_state(PetState.HUNGRY)
        )
        self.context_menu.add_command(
            label="💃 跳舞",
            command=lambda: self.state_manager.force_state(PetState.DANCING)
        )
        self.context_menu.add_command(
            label="😰 紧张",
            command=lambda: self.state_manager.force_state(PetState.SWEAT)
        )
        self.context_menu.add_separator()

        # 摄像头开关
        if self.camera_monitor is not None:
            self.camera_var = tk.BooleanVar(value=self.camera_monitor._enabled)
            self.context_menu.add_checkbutton(
                label="📷 摄像头监控",
                variable=self.camera_var,
                command=self._toggle_camera
            )

        # 休息提醒开关
        self.reminder_var = tk.BooleanVar(value=True)
        self.context_menu.add_checkbutton(
            label="⏰ 休息提醒",
            variable=self.reminder_var,
            command=self._toggle_reminder
        )
        self.context_menu.add_separator()
        self.context_menu.add_command(
            label="❌ 退出",
            command=self._quit
        )

    def _create_reminder_popup(self):
        """创建提醒弹窗（隐藏状态）"""
        self.reminder_window = None

    # ==================== 事件处理 ====================

    def _on_press(self, event):
        """鼠标按下，记录拖动起始位置"""
        self._drag_x = event.x
        self._drag_y = event.y

    def _on_drag(self, event):
        """鼠标拖动，移动窗口"""
        x = self.root.winfo_x() + event.x - self._drag_x
        y = self.root.winfo_y() + event.y - self._drag_y
        self.root.geometry(f"+{x}+{y}")

    def _show_context_menu(self, event):
        """显示右键菜单"""
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        except Exception:
            pass  # 窗口已关闭时忽略
        finally:
            try:
                self.context_menu.grab_release()
            except Exception:
                pass

    def _toggle_reminder(self):
        """切换提醒开关"""
        self.reminder_manager.toggle()

    def _toggle_camera(self):
        """切换摄像头开关"""
        if self.camera_monitor is not None:
            self.camera_monitor.toggle()

    # ==================== 表情切换 ====================

    def _on_state_change(self, old_state, new_state):
        """状态变化回调 - 在主线程中切换表情图片 + 显示气泡"""
        self.root.after(0, self._load_state_image, new_state)
        self.root.after(0, self._show_bubble_for_state, old_state, new_state)

    def _on_camera_state_change(self, camera_state):
        """摄像头状态变化回调"""
        self.state_manager.update_from_camera(camera_state)

    # ==================== 气泡关心语 ====================

    def _show_bubble_for_state(self, old_state, new_state):
        """根据状态变化显示气泡关心语"""
        now = time.time()

        # 状态 → 气泡分类映射
        category = None
        extra = {}

        if new_state == PetState.CELEBRATING:
            category = "celebrating"
        elif new_state == PetState.HAPPY:
            category = "happy"
        elif new_state == PetState.NORMAL:
            return  # 普通状态不弹气泡
        elif new_state == PetState.BORED:
            category = "bored"
        elif new_state == PetState.SAD:
            category = "sad"
        elif new_state == PetState.REST:
            category = "yawning"
        elif new_state == PetState.SLEEPING:
            category = "sleeping"
        elif new_state == PetState.ANGRY:
            category = "distracted"
        elif new_state == PetState.SHOCKED:
            category = "shocked"
        elif new_state == PetState.LONELY:
            category = "away"
        elif new_state == PetState.PEEKING:
            category = "peeking"
        elif new_state == PetState.THINKING:
            category = "thinking"
        elif new_state == PetState.WINK:
            category = "wink"
        elif new_state == PetState.LOVE:
            category = "love"
        elif new_state == PetState.COOL:
            category = "cool"
        elif new_state == PetState.HUNGRY:
            category = "hungry"
        elif new_state == PetState.DANCING:
            category = "dancing"
        elif new_state == PetState.SWEAT:
            category = "sweat"

        # 从离开回到座位：特殊消息
        if old_state == PetState.LONELY and new_state != PetState.LONELY:
            category = "away_back"
            if self.camera_monitor and self.camera_monitor.away_duration > 0:
                dur = int(self.camera_monitor.away_duration)
                mins, secs = divmod(dur, 60)
                if mins > 0:
                    extra["time"] = f"{mins}分{secs}秒"
                else:
                    extra["time"] = f"{secs}秒"

        if category is None:
            return

        # 冷却检查
        last = self._last_bubble_time.get(category, 0)
        if now - last < BUBBLE_COOLDOWN_SECONDS:
            return
        self._last_bubble_time[category] = now

        # 随机选一条消息
        messages = BUBBLE_MESSAGES.get(category, [])
        if not messages:
            return
        msg = random.choice(messages)

        # 替换模板变量
        if "{time}" in msg and "time" in extra:
            msg = msg.format(time=extra["time"])
        elif "{time}" in msg:
            msg = msg.replace("{time}", "好久")

        self._show_bubble(msg)

    def _show_bubble(self, message):
        """在桌宠头上显示气泡消息"""
        # 取消之前的隐藏定时器
        if self._bubble_hide_id:
            try:
                self.root.after_cancel(self._bubble_hide_id)
            except Exception:
                pass

        # 销毁旧气泡
        if self._bubble_window:
            try:
                self._bubble_window.destroy()
            except Exception:
                pass

        self._bubble_window = tk.Toplevel(self.root)
        self._bubble_window.overrideredirect(True)
        self._bubble_window.attributes("-topmost", True)
        try:
            self._bubble_window.wm_attributes("-transparentcolor", "white")
        except Exception:
            pass

        # 位置：桌宠上方
        pet_x = self.root.winfo_x()
        pet_y = self.root.winfo_y()
        bubble_x = pet_x - 40
        bubble_y = pet_y - 55

        self._bubble_window.geometry(f"+{bubble_x}+{bubble_y}")
        self._bubble_window.configure(bg="white")

        # 气泡框架
        frame = tk.Frame(
            self._bubble_window,
            bg="#E3F2FD",
            highlightbackground="#90CAF9",
            highlightthickness=1,
            padx=8,
            pady=5,
        )
        frame.pack()

        label = tk.Label(
            frame,
            text=message,
            bg="#E3F2FD",
            fg="#1565C0",
            font=("微软雅黑", 9),
            wraplength=180,
            justify=tk.LEFT,
        )
        label.pack()

        # 点击关闭
        label.bind("<ButtonPress-1>", lambda e: self._hide_bubble())
        frame.bind("<ButtonPress-1>", lambda e: self._hide_bubble())
        self._bubble_window.bind("<ButtonPress-1>", lambda e: self._hide_bubble())

        # 定时自动消失
        self._bubble_hide_id = self.root.after(
            BUBBLE_DISPLAY_SECONDS * 1000,
            self._hide_bubble
        )

    def _hide_bubble(self):
        """隐藏气泡"""
        if self._bubble_window:
            try:
                self._bubble_window.destroy()
            except Exception:
                pass
            self._bubble_window = None

    def _load_state_image(self, state: PetState):
        """加载并显示对应状态的图片"""
        filename = PET_STATES.get(state.value, "pet_normal.png")
        filepath = os.path.join(ASSETS_DIR, filename)

        if not os.path.exists(filepath):
            print(f"[窗口] 素材文件不存在: {filepath}，使用默认")
            filepath = os.path.join(ASSETS_DIR, "pet_normal.png")

        try:
            from PIL import Image, ImageTk
            img = Image.open(filepath).resize(
                (WINDOW_WIDTH, WINDOW_HEIGHT),
                Image.Resampling.LANCZOS
            )
            self._current_photo = ImageTk.PhotoImage(img)
            self.pet_label.configure(image=self._current_photo)
        except ImportError:
            try:
                self._current_photo = tk.PhotoImage(file=filepath)
                self.pet_label.configure(image=self._current_photo)
            except Exception as e:
                print(f"[窗口] 加载图片失败: {e}")
        except Exception as e:
            print(f"[窗口] 加载图片失败: {e}")

    # ==================== GitHub 刷新 ====================

    def _refresh_github(self):
        """刷新 GitHub 提交数据"""
        ok, msg = self.github_monitor.check_config()
        if not ok:
            print(f"[GitHub] {msg}，使用默认表情")
            return

        if self.github_monitor.token:
            count = self.github_monitor.get_commit_count_graphql()
            if count == 0:
                count = self.github_monitor.get_commit_count_7d()
        else:
            count = self.github_monitor.get_commit_count_7d()

        self.state_manager.update_from_github(count)

    def _start_github_polling(self):
        """定时刷新 GitHub 数据"""
        from config import GITHUB_CHECK_INTERVAL_MINUTES
        self.root.after(
            GITHUB_CHECK_INTERVAL_MINUTES * 60 * 1000,
            self._github_polling_tick
        )

    def _github_polling_tick(self):
        """GitHub 定时刷新 tick"""
        self._refresh_github()
        self._start_github_polling()

    # ==================== 休息提醒 ====================

    def _on_remind(self, minutes_worked):
        """触发休息提醒"""
        from config import REMINDER_MESSAGE
        msg = REMINDER_MESSAGE.format(minutes=minutes_worked)
        self.root.after(0, self._show_reminder, msg)

    def _on_rest_end(self):
        """催休息结束"""
        self.state_manager.exit_rest_mode()
        self.root.after(0, self._hide_reminder)

    def _show_reminder(self, message):
        """显示提醒弹窗"""
        self.state_manager.enter_rest_mode()

        if self.reminder_window:
            try:
                self.reminder_window.destroy()
            except Exception:
                pass

        self.reminder_window = tk.Toplevel(self.root)
        self.reminder_window.overrideredirect(True)
        self.reminder_window.attributes("-topmost", True)

        x = self.root.winfo_x()
        y = self.root.winfo_y() - 60
        self.reminder_window.geometry(f"200x50+{x}+{y}")
        self.reminder_window.configure(bg="#FFF3E0")

        label = tk.Label(
            self.reminder_window,
            text=message,
            bg="#FFF3E0",
            fg="#E65100",
            font=("微软雅黑", 9),
            wraplength=180
        )
        label.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        label.bind("<ButtonPress-1>", lambda e: self._hide_reminder())
        self.reminder_window.bind("<ButtonPress-1>", lambda e: self._hide_reminder())

    def _hide_reminder(self):
        """隐藏提醒弹窗"""
        if self.reminder_window:
            try:
                self.reminder_window.destroy()
            except Exception:
                pass
            self.reminder_window = None

    # ==================== 生命周期 ====================

    def _quit(self):
        """退出程序"""
        self.reminder_manager.stop()
        if self.camera_monitor is not None:
            self.camera_monitor.stop()
        self._hide_bubble()
        self.root.destroy()

    def run(self):
        """启动主循环"""
        print("[桌宠] 启动！右键可打开菜单，拖动可移动位置")
        self.root.mainloop()
