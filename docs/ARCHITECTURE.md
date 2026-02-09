# 架构说明

## 整体关系

```
                    ┌─────────────────┐
                    │   浏览器 / 用户   │
                    └────────┬──────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
         ▼                   ▼                   ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│  web_server.py  │  │  ftp_server.py  │  │   ftp_cli.py    │
│  (Flask Web UI) │  │  (FTP 协议)     │  │  (FTP 客户端)   │
└────────┬────────┘  └────────┬────────┘  └────────┬────────┘
         │                     │                     │
         │                     │                     │
         └─────────────────────┼─────────────────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │     ftp_root/      │
                    │  (共享文件根目录)   │
                    └─────────────────────┘
```

- **Web 界面**与 **FTP 服务** 可独立运行，也可同时运行；两者默认都使用 `ftp_root` 作为根目录，因此可共享同一套文件。
- **ftp_cli** 连接的是 FTP 服务（`ftp_server.py`），不直接调用 Web 接口。

## 模块说明

### web_server.py（Web 文件管理）

- **技术**：Flask，Jinja2 模板。
- **职责**：提供 HTTP 页面与接口，实现目录浏览、上传、下载、新建目录、删除；路径解析与权限控制在服务端完成。
- **存储**：通过 `FTPStorage` 类封装对本地目录的读写，所有路径经 `resolve_path()` 限制在 `--root` 下，防止路径穿越。
- **模板**：`templates/index.html`（列表与上传）、`mkdir.html`（新建目录）、`delete_confirm.html`（删除确认）。

### ftp_server.py（FTP 服务）

- **技术**：pyftpdlib。
- **职责**：标准 FTP 协议，支持匿名与用户名/密码认证；匿名只读，实名用户可读写（由 authorizer 权限控制）。
- **与 Web 关系**：无直接依赖；若使用相同 `--root`，则与 Web 操作同一套文件。

### ftp_cli.py（命令行客户端）

- **技术**：标准库 `ftplib`。
- **职责**：连接 FTP 服务器，执行 ls / mkdir / rm / upload / download / rename / pwd / cd。
- **默认**：`--host localhost --port 2121 --user admin --password admin123`，需与 `ftp_server.py` 的配置一致（若启用实名用户）。

### FTPStorage（web_server 内）

核心存储管理类，负责所有文件系统操作的安全封装。

#### 路径安全
- **resolve_path(path)**：将相对路径解析为绝对路径，并校验不超出根目录，防止路径穿越攻击
- **get_relative_path(full_path)**：获取相对于根目录的路径，用于前端显示和 URL 生成
- **get_parent_path(path)**：计算父目录相对路径，用于"返回上级"与删除后跳转

#### 文件操作
- **list_files(path)**：列出目录内容，返回包含名称、路径、是否目录、大小、修改时间的字典列表；目录优先，按名称排序
- **create_directory(path, name)**：在指定路径下创建子目录（名称经 `secure_filename` 处理）
- **delete_item(path)**：删除文件或目录（使用 `os.rmdir` 删除空目录，`os.remove` 删除文件）

#### 安全特性
- 所有路径操作都经过 `resolve_path()` 验证，确保不超出根目录
- 文件名使用 `werkzeug.utils.secure_filename()` 过滤，防止恶意文件名
- 使用 `os.path.abspath()` 规范化路径，避免相对路径漏洞

## 数据流示例

1. **Web 浏览目录**：`GET /?path=subdir` → `FTPStorage.list_files('subdir')` → 渲染 `index.html`。
2. **Web 单文件上传**：`POST /upload`（path + file）→ `resolve_path(path)` → `secure_filename` → 写入 `ftp_root/path/filename`。
3. **Web 多文件上传**：`POST /upload`（path + files[]）→ 循环处理每个文件 → 统计成功/失败数量 → Flash 消息提示。
4. **FTP 上传**：客户端连接 `ftp_server.py` → 协议 STOR → pyftpdlib 写入同一 `ftp_root`（若 root 一致）。

## 缓存控制

为确保文件列表实时更新，Web 界面对所有响应禁用缓存：

```python
response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
response.headers['Pragma'] = 'no-cache'
response.headers['Expires'] = '0'
```

这防止了浏览器缓存文件列表，确保用户总是看到最新的文件状态。

## 辅助功能

### 信息框生成

`generate_info_box(host)` 函数生成类似传统 FTP 服务器的欢迎信息框：
- 显示服务器地址（`ftp://host`）
- 包含当前时间戳（GMT 格式）
- 使用星号边框装饰
- 动态更新时间信息

### 模板过滤器

- **format_size**：将字节大小转换为人类可读格式（B/KB/MB/GB/TB）
- **format_datetime**：将日期时间格式化为 FTP 风格（`09-Feb-2026 12:00`）

## 配置与扩展

- **根目录**：Web 用 `--root`，FTP 用 `--root`，两者设成同一目录即可共享文件。
- **端口**：Web 默认 5000，FTP 默认 2121，避免冲突。
- **扩展**：可在 `web_server.py` 中增加路由或 JSON API；FTP 侧可参考 pyftpdlib 文档扩展认证或 FTPS。

## 启动脚本（start_server.sh）

优化的服务器启动脚本，提供以下功能：

### 进程管理
- 自动检测并停止已运行的 `web_server.py` 进程
- 优雅关闭（SIGTERM）后强制关闭（SIGKILL）的降级策略
- 最多等待 5 秒让进程优雅退出

### 端口管理
- 默认端口 8000，被占用时自动递增查找可用端口
- 最多尝试 100 个连续端口
- 使用 `lsof` 检测端口占用

### 用户体验
- 彩色日志输出（INFO/WARN/ERROR）
- 显示实际访问地址
- 使用 `exec` 替换 shell 进程，避免额外进程层级

### 使用方式

```bash
chmod +x start_server.sh
./start_server.sh
```

脚本会自动使用虚拟环境中的 Python（`.venv/bin/python`）。
