"""定时休息提醒模块 - 每隔固定时间触发催休息"""

import threading
import time

from config import REMINDER_INTERVAL_MINUTES, REMINDER_MESSAGE


class ReminderManager:
    """休息提醒管理器

    工作方式：
    1. 启动后台线程，每隔 REMINDER_INTERVAL_MINUTES 分钟触发一次
    2. 触发时调用 on_remind 回调（进入催休息模式）
    3. 支持设置提醒持续时长，超时后自动恢复正常表情
    """

    def __init__(self, interval_minutes=None, rest_duration_seconds=30):
        self.interval_minutes = interval_minutes or REMINDER_INTERVAL_MINUTES
        self.rest_duration_seconds = rest_duration_seconds  # 催休息表情持续秒数
        self._running = False
        self._thread = None
        self._on_remind = None       # 触发提醒回调
        self._on_rest_end = None     # 提醒结束回调
        self._enabled = True         # 是否启用提醒

    def set_callbacks(self, on_remind=None, on_rest_end=None):
        """设置回调

        Args:
            on_remind: 触发提醒时调用 callback(minutes_worked)
            on_rest_end: 提醒结束时调用 callback()
        """
        self._on_remind = on_remind
        self._on_rest_end = on_rest_end

    def start(self):
        """启动提醒后台线程"""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        print(f"[提醒] 已启动，每 {self.interval_minutes} 分钟提醒一次")

    def stop(self):
        """停止提醒"""
        self._running = False
        print("[提醒] 已停止")

    def toggle(self):
        """开关切换"""
        self._enabled = not self._enabled
        status = "开启" if self._enabled else "关闭"
        print(f"[提醒] 已{status}")

    def _loop(self):
        """后台循环"""
        last_remind_time = time.time()

        while self._running:
            time.sleep(10)  # 每10秒检查一次

            if not self._enabled:
                continue

            elapsed = time.time() - last_remind_time
            if elapsed >= self.interval_minutes * 60:
                minutes_worked = int(elapsed // 60)
                last_remind_time = time.time()

                # 触发提醒
                if self._on_remind:
                    try:
                        self._on_remind(minutes_worked)
                    except Exception as e:
                        print(f"[提醒] on_remind 回调异常: {e}")

                # 启动定时器，rest_duration 后自动结束
                threading.Timer(
                    self.rest_duration_seconds,
                    self._end_rest
                ).start()

    def _end_rest(self):
        """催休息时长结束，恢复正常"""
        if self._on_rest_end:
            try:
                self._on_rest_end()
            except Exception as e:
                print(f"[提醒] on_rest_end 回调异常: {e}")
