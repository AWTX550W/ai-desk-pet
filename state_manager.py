"""状态管理模块 - 综合多数据源决定桌宠当前表情

数据源优先级（从高到低）：
1. 催休息模式（rest）— 定时提醒触发时最高优先级
2. 打哈欠（rest）— 摄像头检测到打哈欠
3. 摄像头实时状态（focus→celebrating/happy, distracted→shocked/angry, away→peeking/lonely）
4. GitHub 基础表情（celebrating/happy/normal/bored/sad）
"""

import threading
from enum import Enum

from config import (
    HAPPY_THRESHOLD, NORMAL_THRESHOLD, CELEBRATING_THRESHOLD,
    LONELY_THRESHOLD_SECONDS, BORED_THRESHOLD
)


class PetState(Enum):
    """桌宠表情状态枚举"""
    CELEBRATING = "celebrating"  # 狂喜：7天提交≥30次
    HAPPY = "happy"              # 开心：提交活跃 / 专注看屏幕
    NORMAL = "normal"            # 普通：正常节奏
    BORED = "bored"              # 无聊：7天提交1-2次
    SAD = "sad"                  # 难过：久未提交
    REST = "rest"                # 催休息：定时提醒 / 打哈欠
    SLEEPING = "sleeping"        # 睡觉：深夜/长时间无操作
    ANGRY = "angry"              # 生气：摸鱼被发现了
    SHOCKED = "shocked"          # 震惊：从专注突然变摸鱼
    LONELY = "lonely"            # 孤单：主人离开很久
    PEEKING = "peeking"          # 偷看：离开后刚回来的瞬间
    THINKING = "thinking"        # 思考：低头+静止
    WINK = "wink"                # 眨眼：卖萌/调皮
    LOVE = "love"                # 爱心：看到主人/被关心
    COOL = "cool"                # 耍酷：墨镜+自信
    HUNGRY = "hungry"            # 饿了：肚子叫/饭点
    DANCING = "dancing"          # 跳舞：开心到飞起
    SWEAT = "sweat"              # 紧张：满头大汗/压力


class StateManager:
    """桌宠状态管理器

    多数据源融合逻辑：
    - GitHub 提交次数 → 基础表情（celebrating/happy/normal/bored/sad）
    - 摄像头实时状态 → 覆盖基础表情
    - 定时提醒 / 打哈欠 → 最高优先级覆盖为 rest
    """

    def __init__(self):
        self._current_state = PetState.NORMAL
        self._base_state = PetState.NORMAL       # GitHub 决定的基础表情
        self._camera_state = None                # 摄像头状态缓存
        self._prev_camera_state = None           # 上一帧摄像头状态（检测突变）
        self._rest_active = False                # 是否正在催休息
        self._lock = threading.Lock()
        self._on_state_change = None             # 状态变化回调

    @property
    def current_state(self):
        with self._lock:
            return self._current_state

    @property
    def prev_camera_state(self):
        with self._lock:
            return self._prev_camera_state

    def set_on_state_change(self, callback):
        """设置状态变化回调函数 callback(old_state, new_state)"""
        self._on_state_change = callback

    def _update_state(self, new_state):
        """内部更新状态，触发回调"""
        with self._lock:
            old_state = self._current_state
            if old_state != new_state:
                self._current_state = new_state
                if self._on_state_change:
                    try:
                        self._on_state_change(old_state, new_state)
                    except Exception as e:
                        print(f"[状态管理] 回调异常: {e}")

    def _resolve_state(self):
        """根据所有数据源综合决定最终表情

        优先级：rest/sleeping > camera > github
        """
        # 1. 催休息模式最高
        if self._rest_active:
            return PetState.REST

        # 2. 摄像头状态覆盖
        if self._camera_state is not None:
            from camera_monitor import CameraState

            if self._camera_state == CameraState.AWAY:
                return PetState.LONELY
            elif self._camera_state == CameraState.DISTRACTED:
                # 从专注突然变摸鱼 → 震惊
                if self._prev_camera_state == CameraState.FOCUS:
                    return PetState.SHOCKED
                return PetState.ANGRY
            elif self._camera_state == CameraState.FOCUS:
                # 专注 + GitHub狂喜 → celebrating, 否则 → happy
                if self._base_state == PetState.CELEBRATING:
                    return PetState.CELEBRATING
                return PetState.THINKING if self._base_state == PetState.HAPPY else PetState.HAPPY
            elif self._camera_state == CameraState.YAWNING:
                return PetState.REST
            elif self._camera_state == CameraState.PRESENT:
                # 刚从离开回来 → peeking
                if self._prev_camera_state == CameraState.AWAY:
                    return PetState.PEEKING
                return self._base_state

        # 3. 无摄像头数据时用 GitHub 基础表情
        return self._base_state

    # ==================== GitHub 状态更新 ====================

    def update_from_github(self, commit_count_7d):
        """根据 GitHub 7天提交次数更新基础表情"""
        if commit_count_7d >= CELEBRATING_THRESHOLD:
            new_base = PetState.CELEBRATING
        elif commit_count_7d >= HAPPY_THRESHOLD:
            new_base = PetState.HAPPY
        elif commit_count_7d >= NORMAL_THRESHOLD:
            new_base = PetState.NORMAL
        elif commit_count_7d >= BORED_THRESHOLD:
            new_base = PetState.BORED
        else:
            new_base = PetState.SAD

        self._base_state = new_base
        print(f"[状态管理] GitHub 7天提交: {commit_count_7d}次 → 基础表情: {new_base.value}")
        self._update_state(self._resolve_state())

    # ==================== 摄像头状态更新 ====================

    def update_from_camera(self, camera_state):
        """根据摄像头状态更新表情"""
        self._prev_camera_state = self._camera_state
        self._camera_state = camera_state
        from camera_monitor import CameraState

        if camera_state == CameraState.FOCUS:
            print(f"[状态管理] 摄像头: 专注看屏幕")
        elif camera_state == CameraState.DISTRACTED:
            if self._prev_camera_state == CameraState.FOCUS:
                print(f"[状态管理] 摄像头: 专注→摸鱼突变 → 震惊！")
            else:
                print(f"[状态管理] 摄像头: 摸鱼中 → 生气")
        elif camera_state == CameraState.AWAY:
            print(f"[状态管理] 摄像头: 离开座位 → 孤单")
        elif camera_state == CameraState.YAWNING:
            print(f"[状态管理] 摄像头: 打哈欠 → 催休息")
        elif camera_state == CameraState.PRESENT:
            if self._prev_camera_state == CameraState.AWAY:
                print(f"[状态管理] 摄像头: 离开→回来 → 偷看")
            else:
                print(f"[状态管理] 摄像头: 在座位")

        self._update_state(self._resolve_state())

    def clear_camera_state(self):
        """清除摄像头状态（关闭摄像头后恢复 GitHub 驱动）"""
        self._camera_state = None
        self._prev_camera_state = None
        print("[状态管理] 摄像头状态已清除，恢复 GitHub 驱动")
        self._update_state(self._resolve_state())

    # ==================== 休息提醒 ====================

    def enter_rest_mode(self):
        """进入催休息模式"""
        self._rest_active = True
        self._update_state(PetState.REST)
        print("[状态管理] 进入催休息模式")

    def exit_rest_mode(self):
        """退出催休息模式，恢复综合表情"""
        self._rest_active = False
        self._update_state(self._resolve_state())
        print("[状态管理] 退出催休息模式")

    # ==================== 手动切换 ====================

    def force_state(self, state: PetState):
        """强制设置状态（用于手动切换等）"""
        self._update_state(state)
