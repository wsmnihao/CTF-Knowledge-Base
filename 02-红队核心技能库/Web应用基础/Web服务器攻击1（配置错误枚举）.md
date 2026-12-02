
> 主题：枚举并识别 Apache、Nginx、Node.js、Python HTTP Server 中的配置错误

## 🎯 核心思想

在同一台机器上跑四种 Web 服务器，会发现一个规律：

> **默认配置为宽松，安全性需要配置。**

版本披露、目录列表、暴露状态页、缺失安全头——这些在 Apache、Nginx、Node.js、Python HTTP 服务器上**出于同样的原因出现**。

---

## 1️⃣ 服务器指纹识别（第一步永远是看头）

```bash
# 只请求响应头
curl -sI http://MACHINE_IP:PORT

# 请求完整响应（看默认错误页）
curl -s http://MACHINE_IP:PORT/nonexistent-page
```

### 四台服务器的默认 Server 头

| 端口 | 服务器 | 默认 Server 头 |
|---|---|---|
| 80 | Apache2 | `Apache/2.4.x (Ubuntu)` |
| 8000 | Python HTTP | `SimpleHTTP/0.6 Python/3.xx.x` |
| 3000 | Node.js Express | 无（由应用设置） |
| 8080 | Nginx | `nginx/1.xx.x` |

**关键点**：
- **Express 没有 Server 头**——它用 `X-Powered-By: Express` 作为指纹
- 头被抑制时，**默认错误页**也能指纹（Python 纯文本、Nginx 带版本、Apache 带名字）

---

## 2️⃣ Python HTTP 服务器（端口 8000）

**特点**：一行命令就起，**没有任何访问控制**，服务整个工作目录（含 .env 等点文件）。

```bash
python3 -m http.server 8000
```

**枚举**：
```bash
curl -s http://MACHINE_IP:8000/        # 目录列表
curl -s http://MACHINE_IP:8000/.env    # 直接读点文件！
# 发现 .zip/.tar.gz → 下载解压找数据库导出/源码
```

**本房间发现**：
- `.env` 泄露 `DATABASE_URL=postgresql://webapp:S3cur3DBPass!@...`
- `backup.zip` 里有 `db_dump.sql` → **flag: `THM{py_server_exposed}`**

---

## 3️⃣ Apache2（端口 80）

**默认 Ubuntu 配置会启用**：目录列表、mod_status、备份文件残留

**枚举方法**：
```bash
# 1. 版本头
curl -sI http://MACHINE_IP:80 | grep -i server

# 2. 目录列表
curl -s http://MACHINE_IP:80/files/

# 3. mod_status 状态页
curl -s http://MACHINE_IP:80/server-status

# 4. Gobuster 找未链接文件（重点 .bak/.htpasswd）
gobuster dir -u http://MACHINE_IP:80 \
  -w /usr/share/wordlists/SecLists/Discovery/Web-Content/common.txt \
  -x bak,txt -t 20
```

**本房间发现**：
- `/server-status` 暴露实时统计（mod_status 配置错误）
- `/files/` 目录列表 → **flag: `THM{apache_dir_listing}`**
- `/backup.bak` 泄露 `dbadmin:Backup2024!`
- `.htpasswd` 找到哈希可离线爆破

**坑**：`Require local` 是默认限制，但 vhost 里任意 `Require all granted` 会静默覆盖它！

---

## 4️⃣ Node.js Express（端口 3000）

**核心**：Express 应用常见**开发模式功能被带到生产**。

**枚举**：
```bash
# 1. 框架指纹
curl -sI http://MACHINE_IP:3000      # X-Powered-By: Express

# 2. 根路径版本信息
curl -s http://MACHINE_IP:3000       # {"status":"ok","app":"...","version":"1.2.0"}

# 3. 触发冗长错误（自定义错误处理会漏栈）
curl -s http://MACHINE_IP:3000/api/users | python3 -m json.tool

# 4. 调试端点枚举路由
curl -s http://MACHINE_IP:3000/api/routes

# 5. 环境变量泄露
curl -s http://MACHINE_IP:3000/api/debug/env

# 6. 静态文件（config.js 里有 API 地址/调试开关）
curl -s http://MACHINE_IP:3000/static/config.js
```

**本房间发现**：
- `/api/debug/env` 泄露 `DB_PASSWORD=NodeDBPass2024!`、`NODE_ENV=development`
- `/static/config.js` → **flag: `THM{node_debug_exposed}`**
- 注意：Express 静态文件对点文件（.env）返回 404（和 Python 相反）

---

## 5️⃣ Nginx（端口 8080）

**环境注意**：本房间 Nginx 跑 8080（80 被 Apache 占了）；生产环境通常 80/443。

**枚举**：
```bash
# 1. 版本头
curl -sI http://MACHINE_IP:8080 | grep -i server   # nginx/1.24.0 (Ubuntu)

# 2. 目录列表（autoindex on 才会开）
curl -s http://MACHINE_IP:8080/files/

# 3. stub_status 连接统计
curl -s http://MACHINE_IP:8080/nginx_status
```

**本房间发现**：
- `autoindex on` 暴露 `/files/` → **flag: `THM{nginx_autoindex}`**
- `/nginx_status` 暴露连接数/请求数（`allow all` 配置错误，应 `allow 127.0.0.1`）

**配置要点**：
- `server_tokens off` 关版本披露
- `autoindex off` 关目录列表（默认 off）
- `stub_status` 限制 `allow 127.0.0.1; deny all;`

---

## 6️⃣ 通用模式（所有服务器都有）

### 安全头缺失（默认状态）

| 头 | 作用 | 示例值 |
|---|---|---|
| `X-Frame-Options` | 防点击劫持（iframe 嵌入） | `DENY` / `SAMEORIGIN` |
| `X-Content-Type-Options` | 防 MIME 嗅探 | `nosniff` |
| `Content-Security-Policy` | 限制资源加载来源 | `default-src 'self'` |
| `Referrer-Policy` | 控制 Referer 泄露 | `no-referrer` |
| `Strict-Transport-Security` | 强制 HTTPS | `max-age=31536000` |

```bash
# 一键审计所有端口的安全头
curl -sI http://MACHINE_IP:PORT/ | \
  grep -iE "x-frame-options|x-content-type|content-security-policy|strict-transport|referrer-policy"
```

### Nikto 自动扫描

```bash
nikto -h http://MACHINE_IP:80 -nointeractive
```

可在授权测试中用，会报：版本、缺安全头、`/server-status`、目录索引（"Directory indexing found"）等。

**注意**：Nikto 流量大、特征明显，**不适合隐蔽测试**。

### 四服务器对比表（房间核心结论）

| 配置错误 | Apache | Python HTTP | Node.js | Nginx |
|---|---|---|---|---|
| 版本披露 | ✅ | ✅ | 部分 | ✅ |
| 目录列表 | `/files/` | 根目录 | N/A | `/files/` |
| 状态/调试端点 | `/server-status` | N/A | `/api/debug/env`、`/api/routes` | `/nginx_status` |
| 敏感文件 | `backup.bak`、`internal-notes.txt` | `.env`、`notes.txt`、`backup.zip` | `config.js` | `server-config.txt`、`deploy-notes.txt` |
| 安全头缺失 | 全部 | 全部 | 全部 | 全部 |

---

## 📋 命令速查

```bash
# 指纹
curl -sI http://IP:PORT
# 默认错误页
curl -s http://IP:PORT/nonexistent
# 目录列表
curl -s http://IP:PORT/files/
# 敏感文件
curl -s http://IP:PORT/.env
# 状态页
curl -s http://IP:PORT/server-status      # Apache
curl -s http://IP:PORT/nginx_status       # Nginx
# 目录爆破
gobuster dir -u http://IP -w <wordlist> -x bak,txt -t 20
# 自动扫描
nikto -h http://IP -nointeractive
```

---

## 🏁 答案汇总（本房间）

| 问题 | 答案 |
|---|---|
| Python 8000 的 Server 头 | `SimpleHTTP/0.6 Python/3.12.3` |
| 3000 端口透露框架的头 | `X-Powered-By` |
| 8080 端口的 Web 软件 | `nginx` |
| Python HTTP 的 .env 数据库密码 | `S3cur3DBPass!` |
| Python HTTP 的 flag | `THM{py_server_exposed}` |
| Apache 的 module 状态页 | `mod_status` |
| Apache 目录的 flag | `THM{apache_dir_listing}` |
| Node.js 的 NODE_ENV | `development` |
| Node.js 静态文件 flag | `THM{node_debug_exposed}` |
| Nginx 目录列表指令 | `autoindex on` |
| Nginx 状态页路径 | `/nginx_status` |
| Nginx 目录 flag | `THM{nginx_autoindex}` |
| 缺失导致 iframe 嵌入的头 | `X-Frame-Options` |
| Nikto 目录索引报告文案 | `Directory indexing found` |

---

## ✅ 下次可复用流程

```
1. curl -sI 看 Server / X-Powered-By → 认服务器
2. 标准端口 80/8000/3000/8080 都试一遍
3. 80/8080 → /files/ 目录列表 + /server-status + gobuster -x bak
4. 8000 → .env、zip 压缩包直接读
5. 3000 → /api/routes、/api/debug/env、错误栈、static 文件
6. 安全检查头 + Nikto 兜底
7. 记住：默认配置是宽松的，枚举就是收益
```
