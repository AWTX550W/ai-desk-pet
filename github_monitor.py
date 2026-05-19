"""GitHub 提交监控模块 - 通过 GitHub API 读取用户最近7天提交次数"""

import requests
from datetime import datetime, timedelta

from config import GITHUB_TOKEN, GITHUB_USERNAME, GITHUB_API_URL


class GitHubMonitor:
    """GitHub 提交监控器

    工作原理：
    1. 调用 GitHub REST API 的 events 接口
    2. 统计最近7天的 PushEvent 数量
    3. 返回提交次数给 StateManager 决定表情

    备选方案（更精确）：使用 GraphQL API 查询 contribution calendar，
    但需要更复杂的认证，基础版先用 REST API。
    """

    def __init__(self, token=None, username=None):
        self.token = token or GITHUB_TOKEN
        self.username = username or GITHUB_USERNAME
        self._session = requests.Session()
        if self.token:
            self._session.headers["Authorization"] = f"token {self.token}"
        self._session.headers["Accept"] = "application/vnd.github.v3+json"

    def check_config(self):
        """检查配置是否完整

        Returns:
            (bool, str): (是否配置完整, 错误信息)
        """
        if not self.username:
            return False, "未设置 GitHub 用户名，请在 config.py 或环境变量 GITHUB_USERNAME 中设置"
        return True, ""

    def get_commit_count_7d(self):
        """获取最近7天的提交次数

        Returns:
            int: 提交次数（失败时返回 0）
        """
        ok, msg = self.check_config()
        if not ok:
            print(f"[GitHub] 配置错误: {msg}")
            return 0

        try:
            # 方案1：通过用户的 public events 获取
            url = f"{GITHUB_API_URL}/users/{self.username}/events"
            params = {"per_page": 100}

            response = self._session.get(url, params=params, timeout=10)

            if response.status_code == 401:
                print("[GitHub] Token 无效或已过期，请重新生成")
                return 0
            elif response.status_code == 404:
                print(f"[GitHub] 用户 {self.username} 不存在")
                return 0
            elif response.status_code != 200:
                print(f"[GitHub] API 请求失败: HTTP {response.status_code}")
                return 0

            events = response.json()
            seven_days_ago = datetime.now() - timedelta(days=7)
            commit_count = 0

            for event in events:
                if event.get("type") != "PushEvent":
                    continue
                # 解析事件时间
                created_at = event.get("created_at", "")
                if not created_at:
                    continue
                try:
                    event_time = datetime.strptime(created_at, "%Y-%m-%dT%H:%M:%SZ")
                except ValueError:
                    continue
                if event_time >= seven_days_ago:
                    # 每个 PushEvent 可能有多个 commit
                    commit_count += len(event.get("payload", {}).get("commits", []))

            print(f"[GitHub] 最近7天提交次数: {commit_count}")
            return commit_count

        except requests.exceptions.Timeout:
            print("[GitHub] 请求超时，请检查网络")
            return 0
        except requests.exceptions.ConnectionError:
            print("[GitHub] 网络连接失败")
            return 0
        except Exception as e:
            print(f"[GitHub] 未知错误: {e}")
            return 0

    def get_commit_count_graphql(self):
        """通过 GraphQL API 获取精确的 contribution 数（需要 Token）

        更精确但需要认证，基础版可选不用。
        """
        if not self.token:
            print("[GitHub] GraphQL 需要 Token，跳过")
            return 0

        # 计算日期范围
        today = datetime.now().strftime("%Y-%m-%dT00:00:00Z")
        week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%dT00:00:00Z")

        query = """
        query($login: String!, $from: DateTime!, $to: DateTime!) {
            user(login: $login) {
                contributionsCollection(from: $from, to: $to) {
                    totalCommitContributions
                }
            }
        }
        """

        try:
            response = self._session.post(
                f"{GITHUB_API_URL}/graphql",
                json={
                    "query": query,
                    "variables": {
                        "login": self.username,
                        "from": week_ago,
                        "to": today,
                    }
                },
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                count = data.get("data", {}).get("user", {}).get("contributionsCollection", {}).get("totalCommitContributions", 0)
                print(f"[GitHub GraphQL] 7天贡献数: {count}")
                return count
            else:
                print(f"[GitHub GraphQL] 请求失败: {response.status_code}")
                return 0
        except Exception as e:
            print(f"[GitHub GraphQL] 错误: {e}")
            return 0
