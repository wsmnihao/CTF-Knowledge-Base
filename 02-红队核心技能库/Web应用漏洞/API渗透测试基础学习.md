### REST API的工作原理

#### 1. REST API 架构与端点
*   **资源 (Resource)**：API 暴露的数据对象（如用户、订单）。
*   **端点 (Endpoint)**：访问资源的 URL 路径，如 `/v1/users`。
*   **版本控制**：URL 里通常带版本号（如 `/v1/`、`/v2/`）。
*   **测试重点**：REST API 的 URL 极其规律（如 `/v1/users/42`），这为**IDOR/BOLA**（改 ID 越权）提供了天然的温床。

#### 2. HTTP 方法 (CRUD 映射)
*   **GET**：读取（查）。
*   **POST**：创建（增）。
*   **PUT**：全量更新（改，需要传完整数据）。
*   **PATCH**：局部更新（改，只传要改的字段）。
*   **DELETE**：删除。
*   *红队技巧*：如果某个接口用 `PUT` 被拦截，试试换成 `PATCH`，或者用 `POST` 加上 `_method=PATCH` 绕过。

#### 3. HTTP 状态码（渗透时的判断依据）
*   **200 OK**：成功。
*   **201 Created**：创建成功（通常是 POST 返回）。
*   **400 Bad Request**：请求格式错误（根据报错可以猜后端参数）。
*   **401 Unauthorized**：未认证（没带 Token）。
*   **403 Forbidden**：**已认证但无权限（BOLA 越权的关键信号！）**
* **404 Not Found**：资源不存在
* **405 Method Not Allowed**：此端点不支持 HTTP 方法
*   **429 Too Many Requests**：触发了速率限制（防止爆破）。
* **500 Internal Server Error**：服务器端故障;可能表明注入或逻辑缺陷

#### 4. 认证机制
*   **API Key**：静态密钥，放在 `X-API-Key` 头里。一旦泄露，永久有效。
*   **Bearer Token / JWT**：最常见。放在 `Authorization: Bearer <token>` 头里。
*   **JWT (JSON Web Token) 结构**：三段式，用点分隔。
*   **Header**：算法（如 HS256）。
*   **Payload**：**明文 Base64 编码**（包含 `user_id`、`role`、`exp`）。任何人都能解开看，所以千万别放密码。
*   **Signature**：签名（防止篡改）。

### 对象级授权失效 (BOLA) / API 越权

**本质**：API 验证了你的身份（Authentication），但没验证你是否有权操作这个数据（Authorization）。
**别名**：在传统 Web 里叫 **IDOR**，在 API 里叫 **BOLA**，是 OWASP API Top 10 的 **第一名**。

#### 1. BOLA 的四种藏身之处（不要只看 URL）
*   **URL 路径**：`GET /v1/users/1045` -> 改成 `/v1/users/1`
*   **查询字符串**：`GET /v1/orders?owner_id=13` -> 改成 `owner_id=1`
*   **POST Body**：`{"user_id": 13, "action": "view"}` -> 改成 `1`
*   **自定义 Header**：`X-User-ID: 13` -> 改成 `1`

#### 2. 读写双杀
*   **读越权**：看别人的数据（信息泄露）。
*   **写越权**：`PATCH` 或 `PUT` 别人的 ID，直接修改别人的密码或数据（危害极其严重，可能导致账户接管）。

#### 3. 自动化批量拖库
如果 API 的 ID 是自增数字（1, 2, 3...），抓到一个包，直接扔进 Burp Intruder 把 ID 设为 payload（1-10000），几分钟就能把全站用户的数据全拉下来。

#### 4. UUID 的欺骗性
有的 API 用 UUID 防止猜解。但 UUID 会通过其他接口、错误报错、或者前端 JS 泄露。拿到 UUID 后，依然可以越权。


### API 漏洞：认证损坏与过度数据暴露

#### 1. 认证损坏 (Broken Authentication)
*   **缺乏速率限制 (No Rate Limiting)**：
  *   API 为程序化访问设计，往往没有验证码或账号锁定机制。
  *   **攻击**：挂上字典直接无限次爆破登录，或使用泄露的账密进行撞库。
  *   **防御**：对登录失败请求计数，超过阈值返回 `429 Too Many Requests`。

#### 2. JWT 实现缺陷（极其高频）
*   **弱签名密钥**：如果开发者用 `secret`、`password` 作为 HS256 的密钥，攻击者可以用 `hashcat` 离线爆破出密钥，然后自己伪造 Admin 的 Token。
*   **算法置空攻击 (Algorithm None)**：把 JWT 的 Header 里的 `"alg": "HS256"` 改成 `"alg": "none"`，并且把后面的签名段直接删掉（保留最后的点）。如果后端代码不严谨，会认为这是一个合法的无签名 Token。
*   **缺少过期验证**：Token 里的 `exp` 字段过期了，但服务端不校验，导致被盗的 Token 永久有效。

#### 3. 过度的数据暴露 (Excessive Data Exposure)
*   **成因**：后端开发图省事，直接把数据库里的整个 `User` 表对象转成 JSON 发给前端，指望前端只渲染 `username` 和 `email`。
*   **致命点**：前端的“过滤”只是视觉上的，只要你打开 F12 或 Burp 抓包，所有的 `password_hash`（密码哈希）、`api_key`（云服务密钥）、`internal_notes`（内部备注）全在明文 JSON 里。
*   **红队技巧**：在任何 API 请求里（尤其是登录、查资料），**永远不要只看网页显示了什么，一定要看 Burp 抓到的原始 JSON 响应体**，看有没有隐藏的敏感字段。


### API 漏洞：批量赋值 (Mass Assignment)

**原理**：后端直接拿客户端传过来的 JSON/表单数据，一股脑塞进数据库（如 `User.update(**request.json)`），没有过滤哪些字段是客户端可以改的。

#### 1. 漏洞成因
后端 `User` 对象往往有各种敏感字段：`role`（角色）、`is_admin`（是否是管理员）、`account_balance`（余额）、`email_verified`（邮箱是否验证）。
正常前端只传 `username` 或 `email`，但如果黑客抓包，在 JSON 里强行加上 `"role": "admin"`，后端如果没有白名单过滤，就直接给你赋予了管理员权限。

#### 2. 实战挖掘方法
*   **第一步：找敏感字段名**：怎么知道后端有哪些字段？看它返回的 JSON！这就叫“过度数据暴露 (Excessive Data Exposure)”引领“批量赋值”。返回包里有什么（比如 `role`、`is_admin`），你就尝试在请求包里传什么。
*   **第二步：在 PATCH/PUT/POST 里注入**：比如 `PATCH /v1/users/me` 原本是改邮箱，你加上 `"role": "admin"` 试试。
*   **第三步：扩展到注册接口**：在注册用户时，除了传账号密码，强行加入 `"is_admin": true`，有时候一注册就是管理员。

#### 3. 防御方案
*   **白名单强制过滤**：使用 DTO（数据传输对象）或数据类（Data Class），只把允许用户修改的字段（如 `username`、`email`）绑定到实体，其余的（如 `role`）直接丢弃。

### API 实战 Kill Chain：从普通用户到接管后台

**漏洞利用公式**：过度数据泄露 (发现字段名) + 批量赋值 (强行改字段) = 垂直越权。

#### 攻击三步曲：
1. **侦查 (Recon)**：通过 `GET` 请求获取自己的资料，检查原始 JSON 响应。寻找 `role`、`is_admin`、`permissions` 等字段。这被称为**过度数据泄露**，它告诉了我们数据库里有什么。
2. **提权 (Escalate)**：拦截修改资料的 `PATCH` 或 `PUT` 请求，在 Body 里强行注入 `"role": "admin"`。如果后端没有过滤用户提交的字段（**批量赋值漏洞**），你的权限就会被瞬间提升。
3. **利用 (Exploit)**：拿着升级后的权限（或 Token），去请求只有管理员才能访问的端点（如 `/v1/admin/xxx`），获取最终敏感数据（Flag）。

