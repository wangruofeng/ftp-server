# FTP 服务器

基于 Python [pyftpdlib](https://github.com/giampaolo/pyftpdlib) 的简易 FTP 服务，支持匿名与用户名/密码登录。

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动服务器（匿名 + 默认端口 2121）

```bash
python ftp_server.py
```

默认会创建并使用目录 `ftp_root` 作为 FTP 根目录。

### 3. 连接方式

- **地址**: `ftp://localhost:2121` 或 `ftp://你的IP:2121`
- **匿名**: 用户名 `anonymous`，密码任意（如留空或填邮箱）
- **命令行**: `ftp localhost 2121` 或使用 FileZilla、Finder 等客户端

## 常用参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--host` | 监听地址 | `0.0.0.0` |
| `--port` | 端口 | `2121` |
| `--root` | FTP 根目录 | `./ftp_root` |
| `--user` | 登录用户名 | 无 |
| `--password` | 登录密码 | 无 |
| `--anonymous` | 是否允许匿名 | 允许 |

### 示例：指定端口和根目录

```bash
python ftp_server.py --port 21 --root /path/to/share
```

### 示例：带用户名密码（同时保留匿名）

```bash
python ftp_server.py --user admin --password your_password
```

### 示例：仅允许指定用户，禁止匿名

```bash
python ftp_server.py --no-anonymous --user admin --password your_password
```

> 注意：在 Linux/macOS 上使用 21 端口通常需要 root：`sudo python ftp_server.py --port 21`

## 权限说明

- **匿名用户**: 只读（可列目录、下载）
- **实名用户**: 可读可写（上传、删除、重命名等）

## 安全建议

- 仅在可信内网使用，或配合防火墙/VPN
- 生产环境建议使用 TLS（FTPS），可考虑 [pyftpdlib 的 TLS 示例](https://github.com/giampaolo/pyftpdlib#ftps-support)
- 不要使用弱密码或默认密码
