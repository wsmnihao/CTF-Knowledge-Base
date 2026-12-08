### 🎯 Intruder 是什么

Burp Suite 内置的**模糊测试（Fuzzing）工具**，能自动修改请求中的特定值并批量重发。它的工作流是：从 Proxy 捕获请求 → 标记要替换的位置 → 填入字典（Payload）→ 自动发送大量变体请求。

![](./附件/Burp%20Suite学习-03-入侵者-2026-12-03-19-30-58.png)

**典型用途：**

- 登录表单暴力破解（替换用户名/密码）
- 模糊攻击：测试子目录、端点、虚拟主机
- 功能类似命令行工具 **Wfuzz / ffuf**

> ⚠️ 注意：社区版有**速率限制**，速度远慢于专业版，因此实战中从业者常改用 ffuf 等工具，但 Intruder 仍是必学基础。

#### 📑 四个子标签页

| 标签页                    | 作用                                          |
| ---------------------- | ------------------------------------------- |
| **Positions（位置）**      | **选择攻击类型** + 配置请求中要插入 payload 的位置（用 `§` 标记） |
| **Payloads（有效载荷）**     | 定义要插入的值（加载字典、设置前缀/后缀、正则跳过等）                 |
| **Resource Pool（资源池）** | 社区版用处不大，主要用于专业版的自动化任务与资源分配                  |
| **Options（设置）**        | 配置攻击行为：标记含特定文本的响应、处理 3xx 重定向等               |

### 概览

![](./附件/Burp%20Suite学习-03-入侵者-2026-12-03-19-33-48.png)

Positions 标签页的作用是**标记请求中要被替换的位置（Payload Positions）**。Burp Suite 会自动识别可能的插入点（如 URL 参数、表单字段、Cookie 值），并用绿色高亮显示。

### 🛠️ 三个核心按钮

| 按钮          | 作用                                                        |
| ----------- | --------------------------------------------------------- |
| **Add §**   | 手动添加标记：在请求编辑器中选中要替换的文本 → 点击 `Add §`，Burp 会用 `§` 符号包裹选中的内容 |
| **Clear §** | 清除所有已定义的 `§` 标记，恢复空白画布                                    |
| **Auto §**  | 自动重新识别并标记最可能的位置（清除后想恢复默认标记时用）                             |

### 💡 标记规则

- 位置用一对 `§` 符号包裹，例如 `username§admin§` 表示 `admin` 会被 payload 替换。
- 位置可以设在请求的任何字段：URL 参数、POST Body、Cookie、Header 等13。
- 位置不能重叠1。


### 有效载荷

![](./附件/Burp%20Suite学习-03-入侵者-2026-12-03-19-39-32.png)

Payloads 标签页负责**创建、分配和配置攻击数据（Payload）**，分为四个部分：

| 部分                                  | 作用                                                                                                                                |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| **Payload 组 (Payload Sets)**        | 选择要配置的位置和 Payload 类型。单 Payload 集攻击（Sniper/Battering ram）只有一个下拉选项；多 Payload 集攻击（Pitchfork/Cluster bomb）每个位置各有一个，按**从上到下、从左到右**顺序分配 |
| **Payload 设置 (Payload Settings)**   | 针对所选类型的具体选项。如 Simple list 可手动添加、粘贴、从文件加载、删除、去重；加载超大列表时小心 Burp 崩溃                                                                  |
| **Payload 处理 (Payload Processing)** | 定义规则对每个 Payload 做变换：加前缀/后缀、大小写转换、正则跳过、编码/哈希等                                                                                      |
| **Payload 编码 (Payload Encoding)**   | 自定义编码行为。默认 URL 编码，可修改编码字符列表或取消勾选                                                                                                  |
![](./附件/Burp%20Suite学习-03-入侵者-2026-12-03-19-39-47.png)
### 🛠️ 常用处理规则（Payload Processing）

- **Add prefix / Add suffix：** 在 Payload 前后加固定字符（如 SQLi 测试加 `'`）
- **Match/replace：** 正则匹配替换
- **Substring / Reverse substring：** 截取子串
- **Modify case：** 大小写转换
- **Encode / Decode / Hash：** 编码、解码、哈希（如 MD5 密码字典）
- **Skip if matches regex：** 跳过匹配正则的 Payload

### 攻击类型简介

**四种攻击类型对比**
Intruder 的 Positions 标签页下拉菜单提供四种攻击类型，本质区别在于**字典数量**与**替换策略**：

| 攻击类型                   | 字典数量 | 替换策略                        | 典型场景          |
| ---------------------- | ---- | --------------------------- | ------------- |
| **Sniper（狙击手）**        | 单字典  | **轮流替换**：一次只替换一个位置，其他位置保持原值 | 已知用户名，爆破密码    |
| **Battering ram（攻城锤）** | 单字典  | **同步替换**：所有位置同时填入同一个值       | 测试竞态条件、相同值多参数 |
| **Pitchfork（干草叉）**     | 多字典  | **一一对应**：每个位置配一个字典，按索引并行遍历  | 已知用户名密码对应关系   |
| **Cluster bomb（集束炸弹）** | 多字典  | **笛卡尔积**：所有字典全组合爆破          | 完全未知的账号+密码组合  |

#### 💡 记忆口诀

- **Sniper**：一次试一把钥匙开一把锁
- **Battering ram**：同一把钥匙同时开所有锁
- **Pitchfork**：多把钥匙按顺序同时开对应的锁
- **Cluster bomb**：所有钥匙尝试开所有锁的所有组合

### 狙击手（Sniper）

Burp Suite中最常见的一种攻击方式，适合于单点攻击，需要一个有效的攻击载荷（字典），逐一对目标进行爆破尝试。

**示例代码**
```text
POST /support/login/ HTTP/1.1
Host: 10.49.137.37
User-Agent: Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:80.0) Gecko/20100101 Firefox/80.0
Accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8
Accept-Language: en-US,en;q=0.5
Accept-Encoding: gzip, deflate
Content-Type: application/x-www-form-urlencoded
Content-Length: 37
Origin: http://10.49.137.37
Connection: close
Referer: http://10.49.137.37/support/login/
Upgrade-Insecure-Requests: 1

username=§pentester§&password=§Expl01ted§      # 添加过的载荷位置信息，用字典对这个进行爆破          
```

#### 请求数计算公式：
```bash
requests = 字典单词数 × 标记位置数
```
如下所示，有效载荷

| 请求编号 | 请求结构                                 |
| ---- | ------------------------------------ |
| 1    | username=burp&password=Expl01ted     |
| 2    | username=suite&password=Expl01ted    |
| 3    | username=intruder&password=Expl01ted |
| 4    | username=pentester&password=burp     |
| 5    | username=pentester&password=suite    |
| 6    | username=pentester&password=intruder |


文中示例：3 个词 × 2 个位置 = 6 个请求（先爆破 username 三轮，再爆破 password 三轮，其余字段保持 `pentester` / `Expl01ted` 原值）。

#### 💡 适用判断
想"逐个参数分别测试"就用 Sniper；它精细、可控，请求量也最小

### 攻城锤（Battering ram）

Battering ram 与 Sniper 的本质区别只有一句话：**同一个 payload 同时塞进所有标记位置**，而不是轮流替换。

还是那个词表 `burp / suite / intruder`，两个位置 `username=§§&password=§§`，发出的请求是：

| 请求  | Body                                  |
| --- | ------------------------------------- |
| 1   | `username=burp&password=burp`         |
| 2   | `username=suite&password=suite`       |
| 3   | `username=intruder&password=intruder` |

**请求数公式：** `requests = 字典单词数`（和位置数量无关，这是和 Sniper 的关键差异——Sniper 是 词数×位置数）。

#### 💡 什么时候用

- 多个参数要填**相同的值**：比如同时测多个 header、多个 cookie 字段里同一 payload；
- 测某个值在多处出现时的行为（如反射型 XSS，把 `<script>` 同时塞进所有参数观察回显）；
- 实战使用频率远低于 Sniper，主要是"概念上必须知道"。

### 草叉/三叉戟攻击（Pitchfork）

Pitchfork 的本质是**"多套字典，一一对应，同步推进"**：

- 每个标记位置分配**独立的一套字典**（Payload Set）；
- 第 N 个请求 = 每个字典各取第 N 项，同时填入对应位置；
- 所有字典**并行遍历**，像干草叉的多根齿同时插入。
- 每个位置使用一组有效载荷（最多20组）

文中例子：

| 请求  | username（字典A） | password（字典B） |
| --- | ------------- | ------------- |
| 1   | joel          | J03l          |
| 2   | harriet       | Emma1815      |
| 3   | alex          | Sk1ll         |

#### ⚠️ 关键陷阱：最短字典决定请求数
```text
requests = 最短字典的长度
```

如果字典 A 有 1000 个用户名，字典 B 只有 10 个密码 → **只发 10 个请求**，A 剩下的 990 个用户名直接被丢弃。这是 Pitchfork 最容易踩的坑，实战中撞库前务必确认两份列表行数对齐。

#### 💡 典型场景：撞库攻击 (Credential Stuffing)

Pitchfork 是**撞库的标准工具**。你从泄露数据库里拿到成对的 `username:password`，拆成两个文件（一行一个用户名、一行一个密码，顺序严格对应），用 Pitchfork 灌进去——每个请求就是一对完整的凭据。这正是 PortSwigger 官方文档推荐的用法6。

#### 🆚 与 Cluster bomb 的分水岭

- **Pitchfork**：字典一一对应，请求数 = 最短字典长度（线性）
- **Cluster bomb**：字典全组合，请求数 = 字典A × 字典B（指数爆炸）

知道用户名密码的配对关系 → Pitchfork；完全不知道，要穷举所有组合 → Cluster bomb。

### 集束炸弹（Cluster bomb）

Cluster bomb 的本质是**"多套字典，全组合，笛卡尔积"**：

- 每个标记位置分配**独立的一套字典**（最多 20 套）；
- 所有字典进行**全排列组合**，即字典A的每一项都要和字典B的每一项配对一次；
- 请求数 = **各字典长度的乘积**（这是四种攻击类型中增长最猛的）13。

文中例子：3 个用户名 × 3 个密码 = 9 个请求，完整覆盖了 joel/harriet/alex 与 J03l/Emma1815/Sk1ll 的所有组合。

#### ⚠️ 请求数爆炸风险

```text
requests = 字典A长度 × 字典B长度 × 字典C长度 × ...
```

- 100 个常见用户名 × 10000 个弱口令 = **1,000,000 个请求**
- 社区版 Burp 有速率限制，这种量级会跑到天荒地老，实战中要么缩小字典、要么换 ffuf 多线程跑28。

#### 💡 典型场景：未知凭据的暴力破解

当你**既不知道用户名、也不知道密码**，或者需要测试"用户名枚举 + 密码爆破"的组合时，Cluster bomb 是唯一选择。它的地毯式覆盖能力是其他三种模式无法比拟的27。

#### 🆚 与 Pitchfork 的分水岭（再强调一次）


| 参数   | Pitchfork  | Cluster Bomb |
| ---- | ---------- | ------------ |
| 字典关系 | 一一对应，同步推进  | 全组合，笛卡尔积     |
| 请求数  | 最短字典长度     | 各字典长度相乘      |
| 适用场景 | 撞库（已知配对关系） | 暴力破解（未知配对关系） |


