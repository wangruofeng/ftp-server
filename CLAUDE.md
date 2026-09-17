# ftp-server

Python 实现的文件共享三件套：Flask Web 文件管理界面（日常使用）+ 标准 FTP 协议服务 + FTP 命令行客户端。兄弟项目 `../ftp-server-v2`（远端 easy-ftp）是下一代版本，两者独立演进。

## 怎么跑

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

./start_server.sh            # Web 界面，默认 8000 起自动找可用端口
python web_server.py --port 5000 --debug   # 直接启动（默认 5000）
python ftp_server.py --port 2121           # 经典 FTP 服务（配合 FileZilla 等）
python ftp_cli.py --host localhost --port 2121 ls   # 命令行客户端
```

## 技术栈

- Python 3.7+ / Flask ≥3.0（Web）/ pyftpdlib ≥1.5.9（FTP）
- Jinja2 模板 + 原生 CSS，无前端构建
- 上传单文件上限 100MB（`MAX_CONTENT_LENGTH`）

## 目录与约定

- `web_server.py` Web 服务：路由 7 个（/、/upload、/download、/mkdir、/delete_confirm、/delete、/api/browse）
- `ftp_server.py` FTP 服务：DummyAuthorizer，默认允许匿名，`--no-anonymous` 关闭
- `ftp_cli.py` 客户端：ls/mkdir/rm/upload/download/rename/pwd/cd
- `templates/` Jinja2 模板；`static/` 仅 favicon；`docs/` API.md 与 ARCHITECTURE.md 与代码同步维护
- `ftp_root/` 运行时文件根目录，已 gitignore，不算仓库内容
- 文档结构以 `docs/API.md` 的端点清单为准，改路由必须同步它

## 当前状态与下一步

- v1.1.0（2026-02-09）：多文件上传、启动脚本、favicon、动态信息框已交付
- 维护模式：功能稳定，文档已全面对齐
- 生产使用前必须改 `web_server.py` 里的 `secret_key`，并上 HTTPS/WSGI
