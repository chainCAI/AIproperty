# TEST_PLAYBOOK（测试/回归怎么玩 - ）

##  目标
把“人工点接口验收”升级为“命令行跑接口回归 + 自动断言”。

## 回归资产
- tests/api/：存放接口回归用例（YAML）
- 每个需求至少 3 条用例：正常 / 参数非法 / 边界(或空结果)
- 用例必须有断言：至少断言 $.code（建议加关键字段断言）

## API 回归 runner（ 内置自研脚本）
- 执行：./ci/run_api.sh
- 用例：tests/api/*.yaml 或 tests/api/*.yml
- 鉴权：默认自动加 Authorization: Bearer ${TOKEN}
- Cookie：如需可传入环境变量 COOKIE

### 环境变量
- BASE_URL：接口地址（默认 http://127.0.0.1:8080）
- TOKEN：必填（Bearer token）
- COOKIE：可选（如接口依赖 cookie，会自动加到请求头）

## 运行入口（裁判）
- 一切以 ./ci/run.sh 为准
- run.sh 会先跑 Maven 测试，再跑 API 回归

## 数据准备（ 策略）
- 第一批优先覆盖“读接口”（列表/详情），数据更稳定
- 写接口回归可先用：
    - 固定测试账号 + 固定可重复数据
    - 或由 spec 提供建数 SQL（放 sql/，后续可升级到 db/seed）
