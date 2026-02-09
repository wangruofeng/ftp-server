#!/usr/bin/env python3
"""
FTP Web 界面服务器
提供浏览器访问 FTP 服务的 Web 界面
"""

import os
import argparse
from datetime import datetime
from flask import Flask, render_template, request, send_file, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max upload


class FTPStorage:
    """文件存储管理类"""

    def __init__(self, root_dir):
        self.root_dir = os.path.abspath(root_dir)

    def resolve_path(self, path=''):
        """解析相对路径，防止路径穿越攻击"""
        if not path:
            return self.root_dir
        # 移除开头的 /
        path = path.lstrip('/')
        full_path = os.path.join(self.root_dir, path)
        # 确保路径在根目录内
        full_path = os.path.abspath(full_path)
        if not full_path.startswith(self.root_dir):
            raise ValueError("Path traversal detected")
        return full_path

    def get_relative_path(self, full_path):
        """获取相对路径"""
        return os.path.relpath(full_path, self.root_dir)

    def list_files(self, path=''):
        """列出目录内容"""
        full_path = self.resolve_path(path)
        if not os.path.exists(full_path):
            return []
        if not os.path.isdir(full_path):
            return []

        items = []
        for item in os.listdir(full_path):
            item_path = os.path.join(full_path, item)
            rel_path = self.get_relative_path(item_path)
            is_dir = os.path.isdir(item_path)
            size = 0 if is_dir else os.path.getsize(item_path)
            # 获取修改时间
            mtime = os.path.getmtime(item_path)
            modified_time = datetime.fromtimestamp(mtime)
            items.append({
                'name': item,
                'path': rel_path,
                'is_dir': is_dir,
                'size': size,
                'modified': modified_time,
            })
        # 目录排在前面，然后按名称排序
        items.sort(key=lambda x: (not x['is_dir'], x['name'].lower()))
        return items

    def create_directory(self, path, name):
        """创建目录"""
        full_path = self.resolve_path(path)
        dir_path = os.path.join(full_path, secure_filename(name))
        os.makedirs(dir_path, exist_ok=True)
        return self.get_relative_path(dir_path)

    def delete_item(self, path):
        """删除文件或目录"""
        full_path = self.resolve_path(path)
        if not os.path.exists(full_path):
            return False
        if os.path.isdir(full_path):
            os.rmdir(full_path)
        else:
            os.remove(full_path)
        return True

    def get_parent_path(self, path):
        """获取父目录路径"""
        if not path or path == '/':
            return None
        parts = path.rstrip('/').split('/')
        if len(parts) == 1:
            # 单级子目录，返回空字符串表示根目录
            return ''
        if len(parts) > 1:
            return '/'.join(parts[:-1])
        return None


# 全局存储实例
storage = None


def generate_info_box(host):
    """生成对齐的星号信息框"""
    from datetime import datetime

    total_width = 73
    prefix = "*** "
    suffix = " ***"
    content_width = total_width - len(prefix) - len(suffix)

    # 生成时间戳
    now = datetime.now()
    days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    timestamp = f"{days[now.weekday()]}, {now.day:02d}-{months[now.month-1]}-{now.year} {now.hour:02d}:{now.minute:02d}:{now.second:02d} GMT"

    lines = [
        "         This is a real FTP server with Web UI",
        "                                                                  ",
        f"                 ftp://{host}",
        "                                                                  ",
        "          You can browse, upload and download",
        "                   files from here",
        "                                                                  ",
        "          Powered by Python Flask | FTP Server",
        "                                                                  ",
        "                   Last updated:",
        f"          {timestamp}",
        "                                                                  ",
    ]

    box_lines = []
    for line in lines:
        padded = line[:content_width].ljust(content_width)
        box_lines.append(prefix + padded + suffix)

    border = '*' * total_width
    return '\n'.join([border] + box_lines + [border])


@app.route('/')
def index():
    """主页 - 文件浏览"""
    path = request.args.get('path', '')
    current_path = path if path else '/'

    try:
        files = storage.list_files(path)
        parent_path = storage.get_parent_path(path)
        info_box = generate_info_box(request.host)

        response = render_template('index.html',
                                   files=files,
                                   current_path=current_path,
                                   parent_path=parent_path,
                                   info_box=info_box)
        # 禁用缓存
        response = app.make_response(response)
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response
    except Exception as e:
        flash(f'错误: {str(e)}', 'error')
        response = render_template('index.html',
                                   files=[],
                                   current_path=current_path,
                                   parent_path=None,
                                   info_box=generate_info_box(request.host))
        response = app.make_response(response)
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response


@app.route('/upload', methods=['POST'])
def upload():
    """文件上传"""
    path = request.form.get('path', '')
    if 'file' not in request.files:
        flash('没有选择文件', 'error')
        return redirect(url_for('index', path=path))

    files = request.files.getlist('file')
    if not files or files[0].filename == '':
        flash('没有选择文件', 'error')
        return redirect(url_for('index', path=path))

    success_count = 0
    error_count = 0
    errors = []

    try:
        full_path = storage.resolve_path(path)
        for file in files:
            if file.filename:
                try:
                    filename = secure_filename(file.filename)
                    file_path = os.path.join(full_path, filename)
                    file.save(file_path)
                    success_count += 1
                except Exception as e:
                    error_count += 1
                    errors.append(f'{file.filename}: {str(e)}')

        if success_count > 0:
            flash(f'成功上传 {success_count} 个文件！', 'success')
        if error_count > 0:
            flash(f'{error_count} 个文件上传失败: {"; ".join(errors)}', 'error')
    except Exception as e:
        flash(f'上传失败: {str(e)}', 'error')

    return redirect(url_for('index', path=path))


@app.route('/download/<path:filepath>')
def download(filepath):
    """文件下载"""
    try:
        full_path = storage.resolve_path(filepath)
        if os.path.isdir(full_path):
            return redirect(url_for('index', path=filepath))
        return send_file(full_path, as_attachment=True, download_name=os.path.basename(full_path))
    except Exception as e:
        flash(f'下载失败: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route('/mkdir', methods=['GET', 'POST'])
def mkdir():
    """创建目录"""
    path = request.args.get('path', '') or request.form.get('path', '')

    if request.method == 'GET':
        return render_template('mkdir.html', current_path=path)

    name = request.form.get('name', '').strip()

    if not name:
        flash('目录名不能为空', 'error')
        return render_template('mkdir.html', current_path=path)

    try:
        storage.create_directory(path, name)
        flash(f'目录 "{name}" 创建成功！', 'success')
        return redirect(url_for('index', path=path))
    except Exception as e:
        flash(f'创建失败: {str(e)}', 'error')
        return render_template('mkdir.html', current_path=path)


@app.route('/delete_confirm')
def delete_confirm():
    """删除确认页面"""
    path = request.args.get('path', '')

    if not path:
        flash('路径不能为空', 'error')
        return redirect(url_for('index'))

    # 获取文件/文件夹名称
    item_name = path.split('/')[-1]
    parent_path = storage.get_parent_path(path)

    return render_template('delete_confirm.html',
                         item_name=item_name,
                         item_path=path,
                         parent_path=parent_path or '')


@app.route('/delete', methods=['POST'])
def delete():
    """删除文件或目录"""
    path = request.form.get('path', '')

    if not path:
        flash('路径不能为空', 'error')
        return redirect(url_for('index'))

    try:
        storage.delete_item(path)
        flash('删除成功！', 'success')
    except Exception as e:
        flash(f'删除失败: {str(e)}', 'error')

    # 重定向到父目录
    parent = storage.get_parent_path(path)
    return redirect(url_for('index', path=parent or ''))


@app.route('/api/browse')
def api_browse():
    """API: 浏览文件（JSON 格式）"""
    path = request.args.get('path', '')
    try:
        files = storage.list_files(path)
        return jsonify({
            'success': True,
            'path': path,
            'files': files
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


def format_size(size):
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def format_datetime(dt):
    """格式化日期时间为 FTP 格式"""
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
              'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    return f"{dt.day:02d}-{months[dt.month-1]}-{dt.year} {dt.hour:02d}:{dt.minute:02d}"


def main():
    global storage

    parser = argparse.ArgumentParser(description="启动 FTP Web 界面服务器")
    parser.add_argument(
        '--host',
        default='0.0.0.0',
        help='监听地址，默认 0.0.0.0（所有网卡）',
    )
    parser.add_argument(
        '--port',
        type=int,
        default=5000,
        help='Web 端口，默认 5000',
    )
    parser.add_argument(
        '--root',
        default=os.path.join(os.path.dirname(__file__), 'ftp_root'),
        help='文件根目录路径',
    )
    parser.add_argument(
        '--debug',
        action='store_true',
        help='启用调试模式',
    )
    args = parser.parse_args()

    # 确保根目录存在
    os.makedirs(args.root, exist_ok=True)

    # 初始化存储
    storage = FTPStorage(args.root)

    # 添加模板过滤器和扩展
    app.jinja_env.filters['format_size'] = format_size
    app.jinja_env.filters['format_datetime'] = format_datetime
    # 启用 enumerate 扩展
    app.jinja_env.add_extension('jinja2.ext.loopcontrols')

    print("=" * 50)
    print("     FTP Web 界面服务器")
    print("=" * 50)
    print(f"Web 地址: http://{args.host}:{args.port}")
    print(f"根目录: {args.root}")
    print("按 Ctrl+C 停止服务")
    print("=" * 50)

    app.run(host=args.host, port=args.port, debug=args.debug)


if __name__ == '__main__':
    main()
