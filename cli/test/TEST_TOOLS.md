# 接口测试工具

## 工具列表

| 文件 | 用途 |
|------|------|
| `api_test.py` | 业务接口测试 |
| `concurrent_test.py` | 并发压测 |
| `external_api_test.py` | 外部接口测试 |

## 使用方法

```bash
# 修改脚本顶部的 BASE_URL、TOKEN 配置后执行
python cli/test/api_test.py
python cli/test/concurrent_test.py
python cli/test/external_api_test.py
```
