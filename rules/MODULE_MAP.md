# MODULE_MAP（模块地图）

## Maven 模块
- 入口：app-admin
- 业务/系统/通用/接口：app-business、app-system、app-common、app-api
- 其他：app-mq、app-quartz、app-generator

## 包结构（com.baicai.app）
- admin：启动与配置（非业务）
- api：对外开放接口（业务）
- business：核心业务（业务）
- common：通用枚举/工具（业务支撑）
- framework：框架核心（非业务）
- generator：代码生成（非业务）
- mq：消息队列（基础设施）
- quartz：定时任务（业务）
- system：系统代码（非业务）
- sql：迭代上线 SQL

## 业务开发主目录
- app-business/src/main/java/com/baicai/app/business
    - domain/entity
    - controller
    - service
    - mapper/dao
    - helper

## 默认变更边界
- 默认允许：app-business / app-api / app-common / app-quartz / sql
- 默认禁止：app-admin / app-framework / app-system / app-generator（除非 spec 明确要求）
