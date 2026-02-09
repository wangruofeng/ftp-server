#!/usr/bin/env python3
"""
简易 FTP 服务器
支持匿名登录或用户名/密码认证，可配置端口和根目录。
"""

import os
import argparse
from pyftpdlib.authorizers import DummyAuthorizer
from pyftpdlib.handlers import FTPHandler
from pyftpdlib.servers import FTPServer


def main():
    parser = argparse.ArgumentParser(description="启动 FTP 服务器")
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="监听地址，默认 0.0.0.0（所有网卡）",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=2121,
        help="FTP 端口，默认 2121（避免与系统 21 冲突）",
    )
    parser.add_argument(
        "--root",
        default=os.path.join(os.path.dirname(__file__), "ftp_root"),
        help="FTP 根目录路径",
    )
    parser.add_argument(
        "--user",
        default=None,
        help="登录用户名（不指定则仅匿名）",
    )
    parser.add_argument(
        "--password",
        default=None,
        help="登录密码（与 --user 配合使用）",
    )
    parser.add_argument(
        "--anonymous",
        action="store_true",
        help="允许匿名登录",
    )
    parser.add_argument(
        "--no-anonymous",
        action="store_true",
        help="禁止匿名，仅允许 --user 指定用户登录",
    )
    args = parser.parse_args()

    # 默认允许匿名，除非显式指定 --no-anonymous
    allow_anonymous = args.anonymous or not args.no_anonymous

    # 确保根目录存在
    root = os.path.abspath(args.root)
    os.makedirs(root, exist_ok=True)

    authorizer = DummyAuthorizer()

    if allow_anonymous:
        # 匿名用户：只读访问根目录
        authorizer.add_anonymous(root, perm="elr")

    if args.user and args.password:
        # 实名用户：读写权限
        authorizer.add_user(
            args.user,
            args.password,
            root,
            perm="elradfmwMT",
        )

    handler = FTPHandler
    handler.authorizer = authorizer
    # 可选：设置欢迎信息
    handler.banner = "FTP 服务器已就绪，欢迎使用。"

    server = FTPServer((args.host, args.port), handler)
    print(f"FTP 服务器运行在 {args.host}:{args.port}")
    print(f"根目录: {root}")
    if allow_anonymous:
        print("匿名登录: 用户名 anonymous，密码随意")
    if args.user:
        print(f"用户登录: {args.user} / ****")
    print("按 Ctrl+C 停止服务")
    server.serve_forever()


if __name__ == "__main__":
    main()
