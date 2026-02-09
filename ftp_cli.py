#!/usr/bin/env python3
"""
FTP 命令行工具
用于快速浏览和管理 FTP 服务器
"""

import sys
import argparse
from ftplib import FTP, error_perm

def format_size(size):
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"

def cmd_list(ftp, path=''):
    """列出文件"""
    if path:
        ftp.cwd(path)

    print(f"\n📁 当前目录: {ftp.pwd()}")
    print("\n" + "=" * 60)
    print(f"{'类型':<6} {'大小':>12} {'名称'}")
    print("=" * 60)

    # 获取详细列表
    lines = []
    ftp.retrlines('LIST', lines.append)

    for line in lines:
        parts = line.split()
        if len(parts) >= 9:
            perms = parts[0]
            size = parts[4] if parts[0][0] == '-' else '-'
            name = ' '.join(parts[8:])
            is_dir = perms.startswith('d')

            icon = '📁' if is_dir else '📄'
            size_str = size if size != '-' else '(目录)'

            print(f"{icon} {size_str:>10} {name}")

    print("=" * 60)

def cmd_mkdir(ftp, name):
    """创建目录"""
    try:
        ftp.mkd(name)
        print(f"✓ 目录 '{name}' 创建成功")
    except error_perm as e:
        print(f"✗ 创建失败: {e}")

def cmd_delete(ftp, path):
    """删除文件或目录"""
    try:
        # 判断是文件还是目录
        current = ftp.pwd()
        try:
            ftp.cwd(path)
            ftp.cwd(current)
            # 是目录
            ftp.rmd(path)
            print(f"✓ 目录 '{path}' 删除成功")
        except:
            # 是文件
            ftp.delete(path)
            print(f"✓ 文件 '{path}' 删除成功")
    except error_perm as e:
        print(f"✗ 删除失败: {e}")

def cmd_upload(ftp, local_file, remote_name=None):
    """上传文件"""
    if not remote_name:
        # 从本地路径提取文件名
        import os
        remote_name = os.path.basename(local_file)

    try:
        with open(local_file, 'rb') as f:
            ftp.storbinary(f'STOR {remote_name}', f)
        print(f"✓ 文件 '{local_file}' 上传成功 → '{remote_name}'")
    except FileNotFoundError:
        print(f"✗ 本地文件不存在: {local_file}")
    except error_perm as e:
        print(f"✗ 上传失败: {e}")

def cmd_download(ftp, remote_file, local_name=None):
    """下载文件"""
    if not local_name:
        local_name = remote_file

    try:
        with open(local_name, 'wb') as f:
            ftp.retrbinary(f'RETR {remote_file}', f.write)
        print(f"✓ 文件 '{remote_file}' 下载成功 → '{local_name}'")
    except error_perm as e:
        print(f"✗ 下载失败: {e}")

def cmd_rename(ftp, old_name, new_name):
    """重命名文件"""
    try:
        ftp.rename(old_name, new_name)
        print(f"✓ 重命名成功: '{old_name}' → '{new_name}'")
    except error_perm as e:
        print(f"✗ 重命名失败: {e}")

def cmd_pwd(ftp):
    """显示当前目录"""
    print(f"📁 {ftp.pwd()}")

def cmd_cd(ftp, path):
    """切换目录"""
    try:
        ftp.cwd(path)
        print(f"✓ 切换到: {ftp.pwd()}")
    except error_perm as e:
        print(f"✗ 切换失败: {e}")

def main():
    parser = argparse.ArgumentParser(description='FTP 命令行工具')
    parser.add_argument('--host', default='localhost', help='FTP 服务器地址')
    parser.add_argument('--port', type=int, default=2121, help='FTP 端口')
    parser.add_argument('--user', default='admin', help='用户名')
    parser.add_argument('--password', default='admin123', help='密码')

    subparsers = parser.add_subparsers(dest='command', help='命令')

    # ls 命令
    ls_parser = subparsers.add_parser('ls', help='列出文件')
    ls_parser.add_argument('path', nargs='?', default='', help='路径')

    # mkdir 命令
    mkdir_parser = subparsers.add_parser('mkdir', help='创建目录')
    mkdir_parser.add_argument('name', help='目录名')

    # rm 命令
    rm_parser = subparsers.add_parser('rm', help='删除文件/目录')
    rm_parser.add_argument('path', help='路径')

    # upload 命令
    upload_parser = subparsers.add_parser('upload', help='上传文件')
    upload_parser.add_argument('local', help='本地文件')
    upload_parser.add_argument('remote', nargs='?', help='远程文件名')

    # download 命令
    download_parser = subparsers.add_parser('download', help='下载文件')
    download_parser.add_argument('remote', help='远程文件')
    download_parser.add_argument('local', nargs='?', help='本地文件名')

    # rename 命令
    rename_parser = subparsers.add_parser('rename', help='重命名')
    rename_parser.add_argument('old', help='旧名称')
    rename_parser.add_argument('new', help='新名称')

    # pwd 命令
    subparsers.add_parser('pwd', help='显示当前目录')

    # cd 命令
    cd_parser = subparsers.add_parser('cd', help='切换目录')
    cd_parser.add_argument('path', help='目标路径')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # 连接 FTP 服务器
    try:
        ftp = FTP()
        ftp.connect(args.host, args.port)
        ftp.login(args.user, args.password)
        print(f"✓ 已连接到 {args.host}:{args.port}\n")
    except Exception as e:
        print(f"✗ 连接失败: {e}")
        sys.exit(1)

    # 执行命令
    try:
        if args.command == 'ls':
            cmd_list(ftp, args.path)
        elif args.command == 'mkdir':
            cmd_mkdir(ftp, args.name)
        elif args.command == 'rm':
            cmd_delete(ftp, args.path)
        elif args.command == 'upload':
            cmd_upload(ftp, args.local, args.remote)
        elif args.command == 'download':
            cmd_download(ftp, args.remote, args.local)
        elif args.command == 'rename':
            cmd_rename(ftp, args.old, args.new)
        elif args.command == 'pwd':
            cmd_pwd(ftp)
        elif args.command == 'cd':
            cmd_cd(ftp, args.path)
    finally:
        ftp.quit()

if __name__ == '__main__':
    main()
