# FTP Server 项目

提供 **FTP 协议服务** 与 **Web 文件管理界面** 的 Python 项目，支持浏览器浏览/上传/下载、命令行 FTP 客户端与经典 FTP 服务两种方式。

## 功能概览

| 模块 | 说明 |
|------|------|
| **Web 界面** (`web_server.py`) | 浏览器访问，目录浏览、上传、下载、新建文件夹、删除，风格类似传统 FTP 索引页 |
| **FTP 服务** (`ftp_server.py`) | 基于 pyftpdlib 的标准 FTP 服务，支持匿名/用户名密码 |
| **命令行客户端** (`ftp_cli.py`) | 连接 FTP 或配合 Web 后端使用，支持 ls / mkdir / rm / upload / download 等 |

## 项目结构

```
ftp-server/
├── web_server.py      # Flask Web 文件管理服务（推荐日常使用）
├── ftp_server.py      # 标准 FTP 协议服务（pyftpdlib）
├── ftp_cli.py         # FTP 命令行客户端
├── requirements.txt   # Python 依赖
├── ftp_root/          # 默认文件根目录（自动创建）
├── templates/         # Web 界面模板
│   ├── index.html
│   ├── mkdir.html
│   └── delete_confirm.html
└── docs/              # 项目文档
    ├── API.md
    └── ARCHITECTURE.md
```

## 快速开始

### 1. 安装依赖

```bash
cd ftp-server
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 启动 Web 界面（推荐）

```bash
python web_server.py --port 5001
```

浏览器访问：**http://127.0.0.1:5001**

- 支持：浏览目录、上传文件、下载文件、新建文件夹、删除文件/文件夹
- 开发时加 `--debug` 可自动重载模板：`python web_server.py --port 5001 --debug`

### 3. 启动经典 FTP 服务（可选）

```bash
python ftp_server.py --port 2121
```

- 使用 FTP 客户端（FileZilla、命令行 `ftp` 等）连接 `ftp://localhost:2121`
- 匿名登录：用户名 `anonymous`，密码任意

### 4. 使用命令行客户端（连接 FTP 服务）

需先启动 `ftp_server.py`，然后：

```bash
python ftp_cli.py --host localhost --port 2121 --user admin --password admin123 ls
python ftp_cli.py upload ./local.txt
python ftp_cli.py download remote.txt
```

## Web 服务参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--host` | 监听地址 | `0.0.0.0` |
| `--port` | 端口 | `5000` |
| `--root` | 文件根目录 | `./ftp_root` |
| `--debug` | 调试模式（模板/代码变更自动重载） | 关 |

示例：

```bash
python web_server.py --port 5001 --root /path/to/share --debug
```

## FTP 服务参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--host` | 监听地址 | `0.0.0.0` |
| `--port` | FTP 端口 | `2121` |
| `--root` | FTP 根目录 | `./ftp_root` |
| `--user` | 登录用户名 | 无 |
| `--password` | 登录密码 | 无 |
| `--no-anonymous` | 禁止匿名登录 | 默认允许匿名 |

## 命令行客户端 (ftp_cli) 命令

在与 FTP 服务配合使用时，支持：

- `ls [path]` — 列出目录
- `mkdir <name>` — 创建目录
- `rm <path>` — 删除文件或目录
- `upload <local> [remote]` — 上传文件
- `download <remote> [local]` — 下载文件
- `rename <old> <new>` — 重命名
- `pwd` — 显示当前目录
- `cd <path>` — 切换目录

## 依赖

- **flask** ≥ 3.0 — Web 界面
- **pyftpdlib** ≥ 1.5.9 — FTP 服务（仅在使用 `ftp_server.py` 时需要）

## 安全与使用建议

- 默认配置仅适合本地或内网使用。
- 生产环境请修改 `web_server.py` 中的 `secret_key`，并考虑使用 HTTPS 与 WSGI 服务器。
- FTP 服务建议仅在可信网络使用，或配合 VPN/防火墙；可参考 pyftpdlib 文档配置 FTPS。

## 更多文档

- [Web API 说明](docs/API.md)
- [架构说明](docs/ARCHITECTURE.md)
