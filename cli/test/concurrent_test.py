#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
并发接口测试模板
使用方法：
    1. 修改 BASE_URL 和 TOKEN
    2. 在 test_config 中配置并发参数
    3. 运行: python concurrent_test.py

依赖安装：
    pip install requests
"""

import requests
import json
import threading
import time
from datetime import datetime
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

# ==================== 配置区 ====================
BASE_URL = "http://127.0.0.1:8080"
TOKEN = "your_token_here"
TIMEOUT = 30

HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {TOKEN}",
}

# ==================== 并发测试配置 ====================
test_config = {
    # 并发用户数
    "concurrent_users": 50,
    # 每个用户请求次数
    "requests_per_user": 10,
    # 目标接口配置
    "target": {
        "method": "POST",
        "path": "/api/user/list",
        "data": {"pageNum": 1, "pageSize": 20},
        # 或者 GET 请求：
        # "method": "GET",
        # "params": {"pageNum": 1, "pageSize": 20},
    },
}

# ==================== 核心逻辑 ====================

class ConcurrentTester:
    def __init__(self, base_url, headers, timeout=30):
        self.base_url = base_url.rstrip("/")
        self.headers = headers
        self.timeout = timeout
        self.lock = threading.Lock()
        self.results = []
        self.start_time = None
        self.end_time = None

    def _send_request(self, user_id, request_id):
        """发送单个请求"""
        config = test_config["target"]
        url = f"{self.base_url}{config['path']}"

        result = {
            "user_id": user_id,
            "request_id": request_id,
            "success": False,
            "status_code": None,
            "duration_ms": 0,
            "error": None,
        }

        try:
            start = time.time()

            if config["method"] == "GET":
                resp = requests.get(
                    url,
                    params=config.get("params"),
                    headers=self.headers,
                    timeout=self.timeout,
                )
            elif config["method"] == "POST":
                resp = requests.post(
                    url,
                    json=config.get("data"),
                    headers=self.headers,
                    timeout=self.timeout,
                )
            elif config["method"] == "PUT":
                resp = requests.put(
                    url,
                    json=config.get("data"),
                    headers=self.headers,
                    timeout=self.timeout,
                )
            else:
                raise ValueError(f"不支持的请求方法: {config['method']}")

            result["duration_ms"] = int((time.time() - start) * 1000)
            result["status_code"] = resp.status_code
            result["success"] = 200 <= resp.status_code < 300

            if not result["success"]:
                try:
                    result["error"] = resp.json().get("msg", "未知错误")[:100]
                except:
                    result["error"] = resp.text[:100]

        except requests.exceptions.Timeout:
            result["duration_ms"] = self.timeout * 1000
            result["error"] = "请求超时"
        except requests.exceptions.ConnectionError:
            result["error"] = "连接失败"
        except Exception as e:
            result["error"] = str(e)[:100]

        return result

    def _worker(self, user_id, requests_per_user):
        """单个并发用户的工作函数"""
        local_results = []
        for i in range(requests_per_user):
            result = self._send_request(user_id, i + 1)
            local_results.append(result)
        return local_results

    def run(self):
        """执行并发测试"""
        concurrent_users = test_config["concurrent_users"]
        requests_per_user = test_config["requests_per_user"]
        total_requests = concurrent_users * requests_per_user

        print(f"\n{'='*60}")
        print(f"并发接口测试")
        print(f"{'='*60}")
        print(f"服务地址: {self.base_url}")
        print(f"目标接口: {test_config['target']['method']} {test_config['target']['path']}")
        print(f"并发用户: {concurrent_users}")
        print(f"每用户请求: {requests_per_user}")
        print(f"总请求数: {total_requests}")
        print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")

        print("测试进行中，请稍候...")

        self.start_time = time.time()

        with ThreadPoolExecutor(max_workers=concurrent_users) as executor:
            futures = {
                executor.submit(self._worker, user_id, requests_per_user): user_id
                for user_id in range(1, concurrent_users + 1)
            }

            for future in as_completed(futures):
                try:
                    user_results = future.result()
                    self.results.extend(user_results)
                    # 实时进度
                    done = len(self.results)
                    if done % 100 == 0 or done == total_requests:
                        print(f"  进度: {done}/{total_requests} ({done/total_requests*100:.1f}%)")
                except Exception as e:
                    print(f"  用户任务异常: {e}")

        self.end_time = time.time()

    def summary(self):
        """输出测试报告"""
        if not self.results:
            print("无测试结果")
            return

        total = len(self.results)
        success = sum(1 for r in self.results if r["success"])
        failed = total - success

        # 响应时间统计
        durations = [r["duration_ms"] for r in self.results if r["duration_ms"] > 0]
        if durations:
            avg_time = sum(durations) / len(durations)
            min_time = min(durations)
            max_time = max(durations)
            durations_sorted = sorted(durations)
            p50 = durations_sorted[int(len(durations_sorted) * 0.5)]
            p90 = durations_sorted[int(len(durations_sorted) * 0.9)]
            p99 = durations_sorted[int(len(durations_sorted) * 0.99)]
        else:
            avg_time = min_time = max_time = p50 = p90 = p99 = 0

        # QPS 计算
        total_time = self.end_time - self.start_time if self.end_time and self.start_time else 1
        qps = total / total_time if total_time > 0 else 0

        # 状态码分布
        status_codes = defaultdict(int)
        for r in self.results:
            code = r.get("status_code") or "error"
            status_codes[code] += 1

        # 错误分布
        errors = defaultdict(int)
        for r in self.results:
            if r["error"]:
                errors[r["error"][:50]] += 1

        print(f"\n{'='*60}")
        print(f"测试报告")
        print(f"{'='*60}")
        print(f"\n【请求统计】")
        print(f"  总请求数: {total}")
        print(f"  成功: {success} ({success/total*100:.1f}%)")
        print(f"  失败: {failed} ({failed/total*100:.1f}%)")

        print(f"\n【响应时间】")
        print(f"  平均: {avg_time:.0f}ms")
        print(f"  最小: {min_time}ms")
        print(f"  最大: {max_time}ms")
        print(f"  P50: {p50}ms")
        print(f"  P90: {p90}ms")
        print(f"  P99: {p99}ms")

        print(f"\n【吞吐量】")
        print(f"  总耗时: {total_time:.2f}s")
        print(f"  QPS: {qps:.1f} req/s")

        print(f"\n【状态码分布】")
        for code, count in sorted(status_codes.items(), key=lambda x: -x[1]):
            print(f"  {code}: {count} ({count/total*100:.1f}%)")

        if errors:
            print(f"\n【错误分布】")
            for err, count in sorted(errors.items(), key=lambda x: -x[1])[:5]:
                print(f"  {err}: {count}")

        print(f"\n{'='*60}")
        print(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")

        return {
            "total": total,
            "success": success,
            "failed": failed,
            "qps": qps,
            "avg_time_ms": avg_time,
            "p99_time_ms": p99,
        }


def main():
    tester = ConcurrentTester(BASE_URL, HEADERS, TIMEOUT)
    tester.run()
    tester.summary()


if __name__ == "__main__":
    main()
