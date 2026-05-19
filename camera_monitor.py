"""摄像头状态识别模块 - 人脸检测 + 头部姿态识别

阶段1：人脸检测 → present（在座位）/ away（离开座位）
阶段2：头部姿态 → focus（专注看屏幕）/ distracted（低头/转头摸鱼）
阶段3：打哈欠检测 → 触发休息提醒 / 离开时长统计 → 孤单表情

使用 MediaPipe Face Mesh 实现高精度人脸关键点检测，
同时覆盖人脸有无（阶段1）和头部姿态（阶段2），
单模型完成，无需额外加载 Haar Cascade。
"""

import os
import threading
import time
from enum import Enum
from collections import deque


class CameraState(Enum):
    """摄像头识别出的用户状态"""
    PRESENT = "present"       # 在座位（检测到人脸）
    AWAY = "away"             # 离开座位（未检测到人脸）
    FOCUS = "focus"           # 专注看屏幕（头部正对）
    DISTRACTED = "distracted" # 摸鱼（低头/转头）
    YAWNING = "yawning"       # 打哈欠


class CameraMonitor:
    """摄像头状态监控器

    工作流程：
    1. 后台线程持续读取摄像头帧
    2. 用 MediaPipe Face Mesh 检测人脸关键点
    3. 根据关键点判断：人脸有无 → 头部朝向 → 嘴巴张合
    4. 输出标准化 CameraState，由 StateManager 决定桌宠表情

    性能优化：
    - 每隔 capture_interval 秒才分析一帧（不做逐帧处理）
    - 纯检测时不渲染画面，零 GUI 开销
    - 状态防抖：连续 N 次相同判断才切换状态
    - 程序退出自动释放摄像头
    """

    def __init__(self, capture_interval=2.0, debounce_count=3):
        """
        Args:
            capture_interval: 每隔多少秒采样一帧（秒）
            debounce_count: 连续多少次相同判断才切换状态（防抖）
        """
        self.capture_interval = capture_interval
        self.debounce_count = debounce_count

        self._running = False
        self._enabled = True        # 摄像头开关
        self._thread = None
        self._cap = None            # OpenCV VideoCapture 对象
        self._mp_face_mesh = None   # MediaPipe Face Mesh 实例

        # 当前状态
        self._current_state = CameraState.PRESENT
        self._state_history = deque(maxlen=debounce_count)  # 防抖历史
        self._debounced_state = CameraState.PRESENT

        # 离开时长统计
        self._away_start_time = None
        self._away_duration_seconds = 0

        # 回调
        self._on_state_change = None  # callback(CameraState)

        # 头部姿态阈值（可自定义）
        self.head_yaw_threshold = 20.0     # 水平偏转角度阈值（度）
        self.head_pitch_threshold = 15.0   # 低头角度阈值（度）
        self.mouth_open_threshold = 0.06   # 嘴巴张开程度阈值（归一化值）

    # ==================== 生命周期 ====================

    def start(self):
        """启动摄像头监控后台线程"""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        print("[摄像头] 已启动")

    def stop(self):
        """停止监控并释放摄像头"""
        self._running = False
        self._release_camera()
        print("[摄像头] 已停止，摄像头已释放")

    def toggle(self):
        """开关切换"""
        self._enabled = not self._enabled
        status = "开启" if self._enabled else "关闭"
        print(f"[摄像头] 已{status}")

    @property
    def is_running(self):
        return self._running

    @property
    def current_state(self):
        return self._debounced_state

    @property
    def away_duration(self):
        """离开座位时长（秒）"""
        if self._away_start_time is not None:
            return time.time() - self._away_start_time
        return self._away_duration_seconds

    # ==================== 回调设置 ====================

    def set_on_state_change(self, callback):
        """设置状态变化回调 callback(CameraState)"""
        self._on_state_change = callback

    # ==================== 核心循环 ====================

    def _loop(self):
        """后台监控循环"""
        try:
            self._init_camera()
        except Exception as e:
            print(f"[摄像头] 初始化失败: {e}")
            self._running = False
            return

        while self._running:
            if not self._enabled:
                time.sleep(1)
                continue

            try:
                state = self._capture_and_analyze()
                self._update_state(state)
            except Exception as e:
                # 单帧分析失败不影响整体运行
                print(f"[摄像头] 帧分析异常: {e}")

            time.sleep(self.capture_interval)

        self._release_camera()

    def _init_camera(self):
        """初始化 OpenCV 摄像头和 MediaPipe FaceLandmarker"""
        import cv2
        import mediapipe as mp

        # mediapipe 0.10.x 新版 API 必须用点号访问，from import 会报错
        vision = mp.tasks.vision
        base = mp.tasks

        # 打开默认摄像头
        self._cap = cv2.VideoCapture(0)
        if not self._cap.isOpened():
            raise RuntimeError("无法打开摄像头，请检查设备连接和权限")

        # 降低分辨率以节省 CPU
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
        self._cap.set(cv2.CAP_PROP_FPS, 15)

        # 加载 FaceLandmarker 模型
        model_path = os.path.join(os.path.dirname(__file__), "face_landmarker.task")
        if not os.path.exists(model_path):
            raise RuntimeError(
                f"模型文件不存在: {model_path}\n"
                "请下载: https://storage.googleapis.com/mediapipe-models/"
                "face_landmarker/face_landmarker/float16/1/face_landmarker.task"
            )

        options = vision.FaceLandmarkerOptions(
            base_options=base.BaseOptions(model_asset_path=model_path),
            running_mode=vision.RunningMode.VIDEO,
            num_faces=1,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self._mp_face_mesh = vision.FaceLandmarker.create_from_options(options)
        self._mp = mp
        self._frame_timestamp_ms = 0

        print("[摄像头] 初始化完成（OpenCV + MediaPipe FaceLandmarker）")

    def _release_camera(self):
        """释放摄像头和 MediaPipe 资源"""
        if self._cap is not None:
            self._cap.release()
            self._cap = None
        if self._mp_face_mesh is not None:
            try:
                self._mp_face_mesh.close()
            except Exception:
                pass
            self._mp_face_mesh = None
        print("[摄像头] 资源已释放")

    # ==================== 帧分析 ====================

    def _capture_and_analyze(self):
        """捕获一帧并分析状态

        Returns:
            CameraState
        """
        import cv2

        ret, frame = self._cap.read()
        if not ret:
            return CameraState.AWAY

        # MediaPipe 需要 RGB 格式
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = self._mp.Image(
            image_format=self._mp.ImageFormat.SRGB,
            data=rgb_frame,
        )

        self._frame_timestamp_ms += int(self.capture_interval * 1000)
        results = self._mp_face_mesh.detect_for_video(
            mp_image, self._frame_timestamp_ms
        )

        if not results.face_landmarks:
            # 没有检测到人脸 → 离开座位
            return CameraState.AWAY

        lm = results.face_landmarks[0]

        # ---- 阶段2：头部姿态判断 ----
        head_state = self._analyze_head_pose(lm)
        if head_state == CameraState.DISTRACTED:
            return CameraState.DISTRACTED

        # ---- 阶段3：打哈欠检测 ----
        if self._detect_yawn(lm):
            return CameraState.YAWNING

        # 在座位且专注
        return CameraState.FOCUS if head_state == CameraState.FOCUS else CameraState.PRESENT

    def _analyze_head_pose(self, landmarks):
        """通过面部关键点估算头部朝向

        核心思路：
        - 用鼻尖、下巴、左右眼外角、左右耳的相对位置估算偏航角(yaw)和俯仰角(pitch)
        - 偏航角过大 → 转头（distracted）
        - 俯仰角过大 → 低头（distracted）
        - 否则 → 正对屏幕（focus）

        Returns:
            CameraState.FOCUS 或 CameraState.DISTRACTED
        """
        # 关键点索引（MediaPipe Face Mesh 468点模型）
        NOSE_TIP = 1
        CHIN = 152
        LEFT_EYE_OUTER = 33
        RIGHT_EYE_OUTER = 263
        LEFT_EAR = 234
        RIGHT_EAR = 454
        FOREHEAD = 10

        # 获取关键点坐标
        nose = landmarks[NOSE_TIP]
        chin = landmarks[CHIN]
        left_eye = landmarks[LEFT_EYE_OUTER]
        right_eye = landmarks[RIGHT_EYE_OUTER]
        left_ear = landmarks[LEFT_EAR]
        right_ear = landmarks[RIGHT_EAR]
        forehead = landmarks[FOREHEAD]

        # ---- 估算偏航角（Yaw）：左右转头 ----
        # 鼻尖到左右耳的距离比
        dist_left_ear = abs(nose.x - left_ear.x)
        dist_right_ear = abs(nose.x - right_ear.x)

        if dist_left_ear + dist_right_ear > 0:
            yaw_ratio = (dist_left_ear - dist_right_ear) / (dist_left_ear + dist_right_ear)
            # 转换为近似角度（经验值，比例0.5 ≈ 45°）
            yaw_angle = yaw_ratio * 90
        else:
            yaw_angle = 0

        # ---- 估算俯仰角（Pitch）：低头/抬头 ----
        # 鼻尖相对于额头和下巴的纵向位置
        face_height = abs(chin.y - forehead.y)
        if face_height > 0:
            nose_relative = (nose.y - forehead.y) / face_height
            # 正对屏幕时 nose_relative ≈ 0.5，低头时 > 0.6
            pitch_angle = (nose_relative - 0.5) * 60  # 近似角度
        else:
            pitch_angle = 0

        # ---- 判断 ----
        if abs(yaw_angle) > self.head_yaw_threshold or pitch_angle > self.head_pitch_threshold:
            return CameraState.DISTRACTED

        return CameraState.FOCUS

    def _detect_yawn(self, landmarks):
        """通过嘴巴关键点检测打哈欠

        核心思路：上下嘴唇距离 / 嘴巴宽度 > 阈值 → 打哈欠

        Returns:
            bool
        """
        # 嘴巴关键点
        UPPER_LIP = 13
        LOWER_LIP = 14
        LEFT_MOUTH = 61
        RIGHT_MOUTH = 291

        upper_lip = landmarks[UPPER_LIP]
        lower_lip = landmarks[LOWER_LIP]
        left_mouth = landmarks[LEFT_MOUTH]
        right_mouth = landmarks[RIGHT_MOUTH]

        # 嘴巴张开程度（归一化）
        mouth_open = abs(upper_lip.y - lower_lip.y)
        mouth_width = abs(left_mouth.x - right_mouth.x)

        if mouth_width > 0:
            open_ratio = mouth_open / mouth_width
            return open_ratio > self.mouth_open_threshold

        return False

    # ==================== 状态防抖 ====================

    def _update_state(self, new_state):
        """带防抖的状态更新

        连续 debounce_count 次相同判断才切换状态，
        防止偶然误检导致表情乱跳。
        """
        self._current_state = new_state
        self._state_history.append(new_state)

        # 防抖：历史记录中全部相同才切换
        if len(self._state_history) >= self.debounce_count:
            if all(s == new_state for s in self._state_history):
                if new_state != self._debounced_state:
                    old_state = self._debounced_state
                    self._debounced_state = new_state
                    print(f"[摄像头] 状态变化: {old_state.value} → {new_state.value}")
                    self._handle_state_change(new_state)

    def _handle_state_change(self, state):
        """处理状态变化：更新离开时长、触发回调"""
        if state == CameraState.AWAY:
            # 开始计时离开
            if self._away_start_time is None:
                self._away_start_time = time.time()
        else:
            # 回来了，记录离开时长
            if self._away_start_time is not None:
                self._away_duration_seconds = time.time() - self._away_start_time
                self._away_start_time = None

        # 触发回调
        if self._on_state_change:
            try:
                self._on_state_change(state)
            except Exception as e:
                print(f"[摄像头] 回调异常: {e}")
