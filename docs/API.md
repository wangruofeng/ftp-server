# Web API 说明

`web_server.py` 提供的 HTTP 接口说明。

## 页面路由

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | 首页，浏览目录。查询参数 `path` 为相对路径，空表示根目录 |
| GET | `/mkdir` | 新建文件夹表单。查询参数 `path` 为当前目录 |
| POST | `/mkdir` | 提交新建文件夹。表单字段：`path`, `name` |
| GET | `/delete_confirm` | 删除确认页。查询参数 `path` 为要删除的文件/目录相对路径 |
| POST | `/delete` | 执行删除。表单字段：`path` |
| POST | `/upload` | 上传文件。表单字段：`path`（目录）, `file`（文件） |
| GET | `/download/<path:filepath>` | 下载文件，`filepath` 为相对路径 |

## 接口说明

### 首页 GET /

- **查询参数**：`path`（可选）— 要列出的目录相对路径，默认根目录。
- **行为**：列出该目录下的文件与子目录，返回 HTML 页面。

### 上传 POST /upload

- **表单**：
  - `path`：上传到的目录相对路径
  - `file`：上传的文件（支持多个文件，multipart）
- **行为**：
  - 支持单文件或批量文件上传
  - 每个文件名都经过 `secure_filename()` 安全过滤
  - 单个文件最大 100MB（通过 `MAX_CONTENT_LENGTH` 配置）
- **响应**：
  - 成功：重定向回当前目录并显示成功消息（包含成功上传的文件数量）
  - 部分失败：显示成功和失败的文件数量及错误详情
  - 失败：显示错误信息并重定向回当前目录

### 下载 GET /download/\<path:filepath\>

- **路径参数**：`filepath` — 文件的相对路径。
- **行为**：返回文件流，`Content-Disposition: attachment`，文件名由服务端根据路径解析。
- **目录**：若路径为目录则重定向到该目录的浏览页。

### 新建目录 POST /mkdir

- **表单**：`path`（当前目录）, `name`（新目录名）。
- **行为**：在 `path` 下创建目录，成功后重定向到该目录浏览页。

### 删除 POST /delete

- **表单**：`path` — 要删除的文件或目录相对路径。
- **行为**：删除该路径对应的文件或空目录，成功后重定向到其父目录。

## JSON API

### GET /api/browse

用于以 JSON 形式获取目录列表，便于前端或脚本调用。

- **查询参数**：`path`（可选）— 目录相对路径，默认根目录。
- **成功响应**（200）：

```json
{
  "success": true,
  "path": "subdir",
  "files": [
    {
      "name": "file.txt",
      "path": "subdir/file.txt",
      "is_dir": false,
      "size": 1024,
      "modified": "2026-02-09 12:00:00"
    }
  ]
}
```

- **错误响应**（400）：`{ "success": false, "error": "错误信息" }`

## 路径与安全

- 所有涉及路径的接口均通过 `FTPStorage.resolve_path()` 解析，限制在配置的 `--root` 根目录内，防止路径穿越。
- 上传文件名经 `werkzeug.utils.secure_filename()` 处理，避免恶意文件名。
- 使用 Flask 的 `secret_key` 进行会话加密（生产环境请修改默认密钥）。
- 所有页面响应都禁用缓存，确保敏感信息不被浏览器缓存。

## Flash 消息类型

Web 界面使用 Flask Flash 消息系统向用户反馈操作结果：

- **success** - 操作成功（绿色提示）
- **error** - 操作失败（红色提示）

消息在页面顶部显示，自动消失或可手动关闭。

## 配置参数

### Flask 配置

```python
app.secret_key = 'your-secret-key-change-this'  # 生产环境请修改
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB 上传限制
```

### 命令行参数

```bash
python web_server.py --host 0.0.0.0 --port 5000 --root ./ftp_root --debug
```

- `--host`：监听地址（默认 0.0.0.0）
- `--port`：Web 服务端口（默认 5000）
- `--root`：文件根目录（默认 ./ftp_root）
- `--debug`：启用调试模式，支持代码和模板自动重载
