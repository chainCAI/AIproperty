# CONVENTIONS（编码与分层规范）

## 技术与基础约定
- Java 17 / Spring Boot
- MyBatis-Plus 优先；必要时可用 MyBatis XML
- Oracle 11g / Redis
- Knife4j + Swagger 3
- 鉴权：Authorization: Bearer <TOKEN>（如有 Cookie 也需携带）

## 模块与边界
- 业务主要在 app-business 下实现（见 `AIdocs/rules/MODULE_MAP.md`）
- 非业务模块尽量不改（除非 spec 明确要求）

## 业务分层（app-business）
- domain/entity：业务实体，继承 BaseEntity（createUserId/createTime/updateUserId/updateTime/deleted）
- controller：仅参数校验/权限/路由，返回 AjaxResult
- service：业务规则与事务
- mapper/dao：数据访问
- helper：业务辅助类

## 非空判断与防御式编程（重要）
### 单对象（Object）
- 使用 `java.util.Objects.isNull()` / `java.util.Objects.nonNull()` 做非空判断
- 适用场景：参数、DTO、BO、Entity、单个 id 等

### 集合（Collection/List/Set 等）
- 使用 `org.apache.commons.collections4.CollectionUtils.isEmpty()` / `isNotEmpty()` 判断
- 适用场景：ids 列表、查询结果集合、批量入参等

### MyBatis-Plus 旧版本“空 SQL / 无意义 SQL”规避（强制）
由于 MyBatis-Plus 版本较旧，存在 **入参为空仍触发查询/执行空 SQL** 的风险。
因此：
- 当 `id`/`ids` 为空或无效时，**禁止**继续调用 mapper/dao 执行查询/更新/删除。
- 必须在 service 层提前短路处理（推荐写法）：
  - 对单个 id：`Objects.isNull(id)` 直接返回“空对象/空结果”
  - 对 ids 集合：`CollectionUtils.isEmpty(ids)` 直接返回 `Collections.emptyList()` 或空分页
- 可使用 `Optional` 做更清晰的链式处理，但不得为了“优雅”而绕过显式短路。

**返回约定（建议）**
- 查询单对象：返回 `null` 或构造好的空 VO/DTO（按你们接口契约约定）
- 查询集合：返回 `Collections.emptyList()`（不要返回 null）
- 分页：返回空 records + 正确的 total/page 信息（不要为了空集合去访问数据库）

> 目的：避免空入参触发无意义 SQL，减少线上风险和性能浪费。

## CRUD 约定（高频）
- 列表：返回 VOList
- 新增：入参 SaveDTO
- 详情：返回 DetailVO
- 中间变量：DTO/BO
- 返回体：AjaxResult（字段：code/msg/data）

## 断言与异常
- 空/Null/非法入参优先使用：com.baicai.app.common.utils.AssertUtil
- AssertUtil 用于抛出 ServiceException，并支持自定义错误文案拼装

## Swagger/Knife4j
- VO/DTO 字段：必须 @Schema(description="...")
- Controller 返回自定义 VO 时，在方法上显式声明响应 Schema：
  @ApiResponses(value = {
  @ApiResponse(responseCode = "200",
  content = {@Content(mediaType = "application/json",
  schema = @Schema(implementation = XXX.class))})
  })

## 枚举与展示字段
- 枚举编码从 1 开始（例如 state: 1启用 2禁用）
- VO/DTO 需要展示名称时使用 from 静态方法组装，例如：
  public static XxxVO from(XxxEntity entity) {
  XxxVO vo = new XxxVO();
  // copy fields...
  vo.setStateName(StateEnum.getNameByCode(entity.getState()));
  return vo;
  }

## deleted 逻辑
- MyBatis-Plus：deleted 自动处理（查询条件无需重复写）
- MyBatis XML：必须显式写 deleted 过滤条件（例如 deleted=0）

## SQL 交付（sql/）
- 涉及 SQL：提供 ddl 和 dml 两个文件（按版本/任务命名）
- 新增表必须包含 BaseEntity 字段（create/update/deleted）并补齐 comment
