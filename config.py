"""AI 程序员桌宠 - 全局配置"""

import os

# ==================== 基础路径 ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# ==================== GitHub 配置 ====================
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
GITHUB_USERNAME = os.environ.get("GITHUB_USERNAME", "")

# ==================== 窗口配置 ====================
WINDOW_WIDTH = 128
WINDOW_HEIGHT = 128
WINDOW_ALPHA = 0.95
ALWAYS_ON_TOP = True

# ==================== 表情状态定义 ====================
PET_STATES = {
    "celebrating": "pet_celebrating.png",  # 狂喜：7天提交≥30次
    "happy": "pet_happy.png",              # 开心：提交活跃 / 专注看屏幕
    "normal": "pet_normal.png",            # 普通：正常提交节奏
    "bored": "pet_bored.png",              # 无聊：7天提交1-2次
    "sad": "pet_sad.png",                  # 难过：很久没提交
    "rest": "pet_rest.png",                # 催休息：定时提醒 / 打哈欠
    "sleeping": "pet_sleeping.png",        # 睡觉：深夜/长时间无操作
    "angry": "pet_angry.png",              # 生气：摸鱼被抓
    "shocked": "pet_shocked.png",          # 震惊：从专注突然变摸鱼
    "lonely": "pet_lonely.png",            # 孤单：主人离开很久
    "peeking": "pet_peeking.png",          # 偷看：离开后刚回来
    "thinking": "pet_thinking.png",        # 思考：低头+静止
    "wink": "pet_wink.png",                # 眨眼：卖萌/调皮
    "love": "pet_love.png",                # 爱心：看到主人/被关心
    "cool": "pet_cool.png",                # 耍酷：墨镜+自信
    "hungry": "pet_hungry.png",            # 饿了：肚子叫/饭点
    "dancing": "pet_dancing.png",          # 跳舞：开心到飞起
    "sweat": "pet_sweat.png",              # 紧张：满头大汗/压力
}

# ==================== GitHub 状态切换阈值 ====================
CELEBRATING_THRESHOLD = 30  # >= 30 次 → 狂喜
HAPPY_THRESHOLD = 10        # >= 10 次 → 开心
NORMAL_THRESHOLD = 3        # >= 3 次  → 普通
BORED_THRESHOLD = 1         # >= 1 次  → 无聊
# 0 次 → 难过

# ==================== 休息提醒 ====================
REMINDER_INTERVAL_MINUTES = 60
REMINDER_MESSAGE = "主人已经工作 {minutes} 分钟了，起来活动一下吧！🤖"

# ==================== GitHub API ====================
GITHUB_API_URL = "https://api.github.com"
GITHUB_CHECK_INTERVAL_MINUTES = 30

# ==================== 摄像头配置 ====================
CAMERA_ENABLED = True                   # 是否启用摄像头
CAMERA_CAPTURE_INTERVAL = 2.0           # 每隔多少秒采样一帧
CAMERA_DEBOUNCE_COUNT = 3               # 防抖：连续几次相同判断才切换
CAMERA_HEAD_YAW_THRESHOLD = 20.0        # 头部水平偏转阈值（度）
CAMERA_HEAD_PITCH_THRESHOLD = 15.0      # 头部低头阈值（度）
CAMERA_MOUTH_OPEN_THRESHOLD = 0.06      # 嘴巴张开阈值（归一化）

# ==================== 离开时长阈值 ====================
LONELY_THRESHOLD_SECONDS = 300          # 离开超过300秒(5分钟) → 孤单

# ==================== 气泡关心语 ====================
BUBBLE_MESSAGES = {
    "celebrating": [
        "提交达人！今天效率爆表！🎉🎉🎉",
        "30+提交！你是代码机器吗！🤖✨",
        "太强了！保持住这股劲！💪💪",
    ],
    "happy": [
        "主人今天好努力！继续保持~ 💪",
        "代码写得飞起！✨",
        "提交达人就是你！🎉",
        "今天效率爆表呀~ 🚀",
    ],
    "focus": [
        "专注模式开启，加油！🎯",
        "认真工作的样子最帅了~ 😎",
        "你专注的时候我都不敢动~",
    ],
    "thinking": [
        "在想什么难题呢？🤔",
        "思考中的主人最有魅力~ 💡",
        "慢慢想，不着急~ 🧠",
    ],
    "distracted": [
        "诶？是不是在看别的？👀",
        "主人！回来写代码！😤",
        "我看见了哦~ 摸鱼被抓！🐟",
        "屏幕那边的风景更好吗？🤨",
    ],
    "shocked": [
        "啊！刚才不还在写代码吗！😱",
        "被抓包了！嘿嘿~ 😏",
        "专注→摸鱼？我全看到了！👀",
    ],
    "yawning": [
        "困了吗？要不要休息一下~ 🥱",
        "打哈欠啦！去喝杯水吧~ 💧",
        "累了就歇会儿，我等你~ 💤",
    ],
    "away": [
        "主人去哪了？我在这等你~ 🥺",
        "回来记得找我哦~",
        "一个人好无聊...",
    ],
    "away_back": [
        "你回来啦！等了你好久~ 🤗",
        "终于等到你了！{time}没见~",
        "主人回来了！开心！🎉",
    ],
    "peeking": [
        "偷偷看你回来了没~ 🫣",
        "主人！你终于回来了！",
        "我一直在门口等着呢~ 👀",
    ],
    "sleeping": [
        "嘘...主人睡着了，我也歇会~ 💤",
        "深夜了，早点休息吧~ 🌙",
        "晚安~ 明天继续加油~ ⭐",
    ],
    "bored": [
        "就提交了一次？再来点嘛~ 🥱",
        "好无聊啊...写点代码吧~",
        "今天的代码量有点少哦~ 😴",
    ],
    "sad": [
        "好久没提交了，要不要写两行？😢",
        "我有点担心你的进度...",
        "主人别灰心，慢慢来~ 💪",
    ],
    "wink": [
        "嘿嘿~ 😜",
        "给你一个wink~ 😉",
        "今天也是元气满满的一天！✨",
    ],
    "love": [
        "主人最好了！❤️",
        "有你在身边真开心~ 💕",
        "最喜欢你了！🥰",
    ],
    "cool": [
        "代码写完了，收工！😎",
        "这就是大佬的实力！🕶️",
        "今天状态真不错~ 💪😎",
    ],
    "hungry": [
        "咕噜咕噜...肚子叫了~ 🍚",
        "饭点到了！该吃饭啦~ 🍜",
        "饿了吗？去吃点东西吧~ 🍕",
    ],
    "dancing": [
        "开心到跳起来！🕺💃",
        "一起来跳舞吧~ 🎵🎶",
        "啦啦啦~ 今天真开心！🎉",
    ],
    "sweat": [
        "看起来好紧张...深呼吸~ 😰",
        "压力太大了吧？休息一下~ 💦",
        "别急别急，慢慢来~ 🧘",
    ],
}

BUBBLE_DISPLAY_SECONDS = 5              # 气泡显示时长（秒）
BUBBLE_COOLDOWN_SECONDS = 15            # 同类消息冷却时间（秒）

# ==================== 素材生成 ====================
AUTO_GENERATE_ASSETS = True
