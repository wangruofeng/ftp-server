#!/bin/bash
# 优化的 FTP 服务器启动脚本

set -e

# 配置
DEFAULT_HOST="0.0.0.0"
DEFAULT_PORT=8000
PYTHON_BIN="./.venv/bin/python"

# 颜色输出
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查 Python 是否存在
if [ ! -f "$PYTHON_BIN" ]; then
    log_error "Python not found at $PYTHON_BIN"
    exit 1
fi

# 查找并停止所有 web_server 进程
log_info "检查现有进程..."
PID=$(pgrep -f "web_server.py" || true)

if [ -n "$PID" ]; then
    log_warn "发现运行中的进程 (PID: $PID)，正在停止..."
    pkill -TERM -f "web_server.py" || true

    # 等待进程结束（最多 5 秒）
    for i in {1..5}; do
        if ! pgrep -f "web_server.py" > /dev/null 2>&1; then
            log_info "进程已停止"
            break
        fi
        sleep 1
    done

    # 如果还在运行，强制杀死
    if pgrep -f "web_server.py" > /dev/null 2>&1; then
        log_warn "强制停止进程..."
        pkill -9 -f "web_server.py" || true
        sleep 1
    fi
else
    log_info "没有运行中的进程"
fi

# 检查端口是否可用
check_port() {
    local port=$1
    if lsof -i :$port > /dev/null 2>&1; then
        return 1  # 端口被占用
    fi
    return 0  # 端口可用
}

# 查找可用端口
find_available_port() {
    local start_port=$1
    local port=$start_port

    while [ $port -le $((start_port + 100)) ]; do
        if check_port $port; then
            echo $port
            return 0
        fi
        port=$((port + 1))
    done

    log_error "无法找到可用端口 (从 $start_port 开始的 100 个端口都被占用)"
    exit 1
}

# 查找可用端口
PORT=$(find_available_port $DEFAULT_PORT)

if [ "$PORT" != "$DEFAULT_PORT" ]; then
    log_warn "端口 $DEFAULT_PORT 被占用，使用端口 $PORT"
fi

# 启动服务器
log_info "启动服务器..."
log_info "访问地址: http://127.0.0.1:$PORT"

# 使用 exec 确保 shell 替换，避免产生额外的进程
exec $PYTHON_BIN web_server.py --host $DEFAULT_HOST --port $PORT
