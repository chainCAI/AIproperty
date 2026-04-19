#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
外部接口调用测试模板
用于测试调用外部第三方API的场景

使用方法：
    1. 在 api_configs 中配置要测试的外部接口
    2. 运行: python external_api_test.py
"""

import requests
import json
import time
from datetime import datetime
from typing import Optional, Dict, Any

# ==================== 外部接口配置 ====================

api_configs = [
    # 示例1: 调用天气API
    {
        "name": "天气查询",
        "enabled": True,
        "method": "GET",
        "url": "https://api.openweathermap.org/data/2.5/weather",
        "params": {
            "q": "Beijing",
            "appid": "your_api_key",
            "units": "metric",
        },
        "headers": {},
        "expect_status": 200,
        "expect_field": "weather",  # 期望响应中包含的字段
        "timeout": 10,
    },
    # 示例2: 调用支付回调模拟
    {
        "name": "支付回调模拟",
        "enabled": False,  # 设为 False 可跳过
        "method": "POST",
        "url": "https://your-domain.com/api/payment/callback",
        "data": {
            "orderId": "ORDER_001",
            "status": "SUCCESS",
            "amount": 100.00,
            "timestamp": "auto",  # auto 表示自动生成
        },
        "headers": {
            "Content-Type": "application/json",
            "X-Signature": "your_signature",
        },
        "expect_status": 200,
        "timeout": 15,
    },
    # 示例3: 调用内部微服务
    {
        "name": "用户服务-查询",
        "enabled": True,
        "method": "GET",
        "url": "http://user-service:8081/api/user/info",
        "params": {"userId": 1001},
        "headers": {
            "Authorization": "Bearer internal_token",
            "X-Request-Id": "auto",  # auto 自动生成 UUID
        },
        "expect_status": 200,
        "expect_field": "data",
        "timeout": 5,
    },
]

# ==================== 核心逻辑 ====================

class ExternalApiTester:
    def __init__(self):
        self.results = []

    def _generate_dynamic_value(self, value: str) -> str:
        """生成动态值"""
        import uuid

        if value == "auto":
            return str(uuid.uuid4())
        elif value == "timestamp":
            return str(int(time.time() * 1000))
        elif value == "datetime":
            return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return value

    def _process_dynamic_data(self, data: Dict) -> Dict:
        """处理动态数据字段"""
        if not data:
            return data

        result = {}
        for k, v in data.items():
            if isinstance(v, str) and v in ["auto", "timestamp", "datetime"]:
                result[k] = self._generate_dynamic_value(v)
            else:
                result[k] = v
        return result

    def test_api(self, config: Dict) -> Dict:
        """测试单个外部接口"""
        result = {
            "name": config["name"],
            "url": config["url"],
            "method": config["method"],
            "success": False,
            "status_code": None,
            "duration_ms": 0,
            "response": None,
            "error": None,
            "validations": [],
        }

        try:
            # 处理动态参数
            params = self._process_dynamic_data(config.get("params"))
            data = self._process_dynamic_data(config.get("data"))
            headers = self._process_dynamic_data(config.get("headers"))

            timeout = config.get("timeout", 10)
            start = time.time()

            if config["method"] == "GET":
                resp = requests.get(
                    config["url"],
                    params=params,
                    headers=headers,
                    timeout=timeout,
                )
            elif config["method"] == "POST":
                resp = requests.post(
                    config["url"],
                    json=data,
                    headers=headers,
                    timeout=timeout,
                )
            elif config["method"] == "PUT":
                resp = requests.put(
                    config["url"],
                    json=data,
                    headers=headers,
                    timeout=timeout,
                )
            elif config["method"] == "DELETE":
                resp = requests.delete(
                    config["url"],
                    params=params,
                    headers=headers,
                    timeout=timeout,
                )
            else:
                raise ValueError(f"不支持的请求方法: {config['method']}")

            result["duration_ms"] = int((time.time() - start) * 1000)
            result["status_code"] = resp.status_code

            try:
                result["response"] = resp.json()
            except:
                result["response"] = resp.text[:500]

            # 验证状态码
            expect_status = config.get("expect_status")
            if expect_status:
                if resp.status_code == expect_status:
                    result["validations"].append(("状态码", True, f"{resp.status_code}"))
                else:
                    result["validations"].append(
                        ("状态码", False, f"期望 {expect_status}，实际 {resp.status_code}")
                    )

            # 验证响应字段
            expect_field = config.get("expect_field")
            if expect_field and isinstance(result["response"], dict):
                if expect_field in result["response"]:
                    result["validations"].append((f"字段[{expect_field}]", True, "存在"))
                else:
                    result["validations"].append(
                        (f"字段[{expect_field}]", False, "不存在")
                    )

            # 综合判断成功
            result["success"] = all(v[1] for v in result["validations"])

        except requests.exceptions.Timeout:
            result["error"] = f"请求超时（>{config.get('timeout', 10)}s）"
        except requests.exceptions.ConnectionError as e:
            result["error"] = f"连接失败: {str(e)[:100]}"
        except Exception as e:
            result["error"] = str(e)[:200]

        return result

    def run_all(self, configs: list):
        """测试所有已启用的接口"""
        enabled_configs = [c for c in configs if c.get("enabled", True)]

        print(f"\n{'='*60}")
        print(f"外部接口测试")
        print(f"{'='*60}")
        print(f"总配置: {len(configs)} | 已启用: {len(enabled_configs)}")
        print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")

        for i, config in enumerate(enabled_configs, 1):
            print(f"[{i}/{len(enabled_configs)}] 测试: {config['name']}")
            print(f"           {config['method']} {config['url']}")

            result = self.test_api(config)
            self.results.append(result)

            status = "✓ PASS" if result["success"] else "✗ FAIL"
            print(f"           {status} | 耗时: {result['duration_ms']}ms")

            if result["validations"]:
                for v_name, v_pass, v_msg in result["validations"]:
                    v_status = "✓" if v_pass else "✗"
                    print(f"             {v_status} {v_name}: {v_msg}")

            if result["error"]:
                print(f"           错误: {result['error']}")

            print()

        return self.results

    def summary(self):
        """输出测试报告"""
        total = len(self.results)
        passed = sum(1 for r in self.results if r["success"])
        failed = total - passed

        # 响应时间统计
        durations = [r["duration_ms"] for r in self.results if r["duration_ms"] > 0]
        avg_time = sum(durations) / len(durations) if durations else 0

        print(f"\n{'='*60}")
        print(f"测试报告")
        print(f"{'='*60}")
        print(f"总计: {total} | 通过: {passed} | 失败: {failed}")
        print(f"平均响应时间: {avg_time:.0f}ms")
        print(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        if failed > 0:
            print(f"\n失败接口:")
            for r in self.results:
                if not r["success"]:
                    print(f"  - {r['name']}: {r['error'] or '验证失败'}")

        print(f"{'='*60}\n")


def main():
    tester = ExternalApiTester()
    tester.run_all(api_configs)
    tester.summary()


if __name__ == "__main__":
    main()
