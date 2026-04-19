#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
普通业务接口测试模板
使用方法：
    1. 修改 BASE_URL 和 TOKEN
    2. 在 test_cases 中配置测试用例
    3. 运行: python api_test.py
"""

import requests
import json
from datetime import datetime

# ==================== 配置区 ====================
BASE_URL = "http://127.0.0.1:8080"
TOKEN = "your_token_here"
TIMEOUT = 30

# 通用请求头
HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {TOKEN}",
    # "Cookie": "your_cookie_here",  # 如需要
}

# ==================== 测试用例配置 ====================
# 每个用例: {name, method, path, params/data, expect_code, description}

test_cases = [
    # -------------------- 列表查询 --------------------
    {
        "name": "列表查询-正常",
        "method": "GET",
        "path": "/api/user/list",
        "params": {"pageNum": 1, "pageSize": 10},
        "expect_code": 200,
        "description": "正常分页查询",
    },
    {
        "name": "列表查询-参数非法",
        "method": "GET",
        "path": "/api/user/list",
        "params": {"pageNum": -1, "pageSize": 0},
        "expect_code": 400,
        "description": "非法分页参数",
    },

    # -------------------- 详情查询 --------------------
    {
        "name": "详情查询-正常",
        "method": "GET",
        "path": "/api/user/detail",
        "params": {"id": 1},
        "expect_code": 200,
        "description": "正常查询详情",
    },
    {
        "name": "详情查询-空ID",
        "method": "GET",
        "path": "/api/user/detail",
        "params": {},
        "expect_code": 400,
        "description": "缺少必填参数",
    },

    # -------------------- 新增 --------------------
    {
        "name": "新增-正常",
        "method": "POST",
        "path": "/api/user/save",
        "data": {
            "name": "测试用户",
            "phone": "13800138000",
            "state": 1,
        },
        "expect_code": 200,
        "description": "正常新增",
    },
    {
        "name": "新增-缺少必填",
        "method": "POST",
        "path": "/api/user/save",
        "data": {"phone": "13800138000"},  # 缺 name
        "expect_code": 400,
        "description": "缺少必填字段",
    },

    # -------------------- 更新 --------------------
    {
        "name": "更新-正常",
        "method": "PUT",
        "path": "/api/user/update",
        "data": {"id": 1, "name": "更新后名称"},
        "expect_code": 200,
        "description": "正常更新",
    },

    # -------------------- 删除 --------------------
    {
        "name": "删除-正常",
        "method": "DELETE",
        "path": "/api/user/delete",
        "params": {"id": 999},
        "expect_code": 200,
        "description": "正常删除",
    },
]

# ==================== 核心逻辑 ====================

class ApiTester:
    def __init__(self, base_url, headers, timeout=30):
        self.base_url = base_url.rstrip("/")
        self.headers = headers
        self.timeout = timeout
        self.results = []

    def run_case(self, case):
        """执行单个测试用例"""
        result = {
            "name": case["name"],
            "description": case.get("description", ""),
            "method": case["method"],
            "url": f"{self.base_url}{case['path']}",
            "passed": False,
            "status_code": None,
            "response": None,
            "error": None,
            "duration_ms": 0,
        }

        try:
            start_time = datetime.now()

            if case["method"] == "GET":
                resp = requests.get(
                    result["url"],
                    params=case.get("params"),
                    headers=self.headers,
                    timeout=self.timeout,
                )
            elif case["method"] == "POST":
                resp = requests.post(
                    result["url"],
                    json=case.get("data"),
                    headers=self.headers,
                    timeout=self.timeout,
                )
            elif case["method"] == "PUT":
                resp = requests.put(
                    result["url"],
                    json=case.get("data"),
                    headers=self.headers,
                    timeout=self.timeout,
                )
            elif case["method"] == "DELETE":
                resp = requests.delete(
                    result["url"],
                    params=case.get("params"),
                    headers=self.headers,
                    timeout=self.timeout,
                )
            else:
                raise ValueError(f"不支持的请求方法: {case['method']}")

            end_time = datetime.now()
            result["duration_ms"] = int((end_time - start_time).total_seconds() * 1000)

            result["status_code"] = resp.status_code

            try:
                result["response"] = resp.json()
            except:
                result["response"] = resp.text[:500]

            # 判断是否通过
            if case.get("expect_code"):
                if resp.status_code == case["expect_code"]:
                    result["passed"] = True
                else:
                    result["error"] = f"期望状态码 {case['expect_code']}，实际 {resp.status_code}"
            else:
                result["passed"] = 200 <= resp.status_code < 300

        except requests.exceptions.Timeout:
            result["error"] = f"请求超时（>{self.timeout}s）"
        except requests.exceptions.ConnectionError:
            result["error"] = "连接失败，请检查服务是否启动"
        except Exception as e:
            result["error"] = str(e)

        return result

    def run_all(self, cases):
        """执行所有测试用例"""
        print(f"\n{'='*60}")
        print(f"API 接口测试")
        print(f"服务地址: {self.base_url}")
        print(f"用例数量: {len(cases)}")
        print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")

        for i, case in enumerate(cases, 1):
            result = self.run_case(case)
            self.results.append(result)

            status = "✓ PASS" if result["passed"] else "✗ FAIL"
            print(f"[{i}/{len(cases)}] {status} | {result['name']}")
            print(f"         {result['method']} {case['path']}")
            print(f"         耗时: {result['duration_ms']}ms")

            if not result["passed"]:
                print(f"         错误: {result['error']}")
                if result.get("response"):
                    resp_str = json.dumps(result["response"], ensure_ascii=False)[:200]
                    print(f"         响应: {resp_str}")
            print()

        return self.results

    def summary(self):
        """输出测试报告"""
        total = len(self.results)
        passed = sum(1 for r in self.results if r["passed"])
        failed = total - passed
        pass_rate = (passed / total * 100) if total > 0 else 0

        print(f"\n{'='*60}")
        print(f"测试报告")
        print(f"{'='*60}")
        print(f"总计: {total} | 通过: {passed} | 失败: {failed} | 通过率: {pass_rate:.1f}%")
        print(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        if failed > 0:
            print(f"\n失败用例:")
            for r in self.results:
                if not r["passed"]:
                    print(f"  - {r['name']}: {r['error']}")

        print(f"{'='*60}\n")
        return {"total": total, "passed": passed, "failed": failed, "pass_rate": pass_rate}


def main():
    tester = ApiTester(BASE_URL, HEADERS, TIMEOUT)
    tester.run_all(test_cases)
    tester.summary()


if __name__ == "__main__":
    main()
