#!/bin/bash
# ============================================
# 科科今天吃什么 - 一键部署脚本
# ============================================
# 用法: ./deploy.sh [选项]
# 选项:
#   install   - 首次安装
#   update    - 更新代码
#   restart   - 重启服务
#   logs      - 查看日志
#   backup    - 备份数据库

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# 检查环境
check_env() {
    if [ ! -f ".env" ]; then
        log_error ".env 文件不存在！"
        log_info "请先复制 env.example.txt 为 .env 并配置"
        exit 1
    fi
}

# 首次安装
install() {
    log_info "开始首次安装..."
    
    # 检查 Python
    if ! command -v python3 &> /dev/null; then
        log_error "请先安装 Python 3.10+"
        exit 1
    fi
    
    # 创建虚拟环境
    if [ ! -d "venv" ]; then
        log_info "创建虚拟环境..."
        python3 -m venv venv
    fi
    
    # 激活虚拟环境
    source venv/bin/activate
    
    # 安装依赖
    log_info "安装依赖..."
    pip install -r requirements.txt
    
    # 创建必要目录
    mkdir -p logs media staticfiles
    
    # 数据库迁移
    log_info "数据库迁移..."
    python manage.py migrate
    
    # 收集静态文件
    log_info "收集静态文件..."
    python manage.py collectstatic --noinput
    
    # 创建超级用户
    log_info "创建管理员账户..."
    python manage.py createsuperuser
    
    log_info "安装完成！"
    log_info "启动服务: ./deploy.sh start"
}

# 启动服务
start() {
    check_env
    log_info "启动服务..."
    
    source venv/bin/activate
    
    # 使用 gunicorn 启动
    gunicorn keke_food.wsgi:application \
        --bind 0.0.0.0:8000 \
        --workers 2 \
        --threads 4 \
        --timeout 120 \
        --access-logfile logs/access.log \
        --error-logfile logs/error.log \
        --daemon
    
    log_info "服务已启动 http://localhost:8000"
}

# 停止服务
stop() {
    log_info "停止服务..."
    pkill -f "gunicorn keke_food" || true
    log_info "服务已停止"
}

# 重启服务
restart() {
    stop
    sleep 2
    start
}

# 更新代码
update() {
    log_info "更新代码..."
    
    # 备份数据库
    backup
    
    # 拉取代码
    git pull origin main
    
    # 激活虚拟环境
    source venv/bin/activate
    
    # 更新依赖
    pip install -r requirements.txt
    
    # 数据库迁移
    python manage.py migrate
    
    # 收集静态文件
    python manage.py collectstatic --noinput
    
    # 重启服务
    restart
    
    log_info "更新完成！"
}

# 查看日志
logs() {
    tail -f logs/error.log
}

# 备份数据库
backup() {
    BACKUP_FILE="backups/db_$(date +%Y%m%d_%H%M%S).sqlite3"
    mkdir -p backups
    cp db.sqlite3 "$BACKUP_FILE"
    log_info "数据库已备份到: $BACKUP_FILE"
}

# Docker 部署
docker_deploy() {
    check_env
    log_info "Docker 部署..."
    docker-compose up -d --build
    log_info "Docker 部署完成！"
}

# 显示帮助
help() {
    echo "科科今天吃什么 - 部署脚本"
    echo ""
    echo "用法: ./deploy.sh [命令]"
    echo ""
    echo "命令:"
    echo "  install    首次安装"
    echo "  start      启动服务"
    echo "  stop       停止服务"
    echo "  restart    重启服务"
    echo "  update     更新代码"
    echo "  logs       查看日志"
    echo "  backup     备份数据库"
    echo "  docker     Docker 部署"
    echo "  help       显示帮助"
}

# 主程序
case "$1" in
    install)
        install
        ;;
    start)
        start
        ;;
    stop)
        stop
        ;;
    restart)
        restart
        ;;
    update)
        update
        ;;
    logs)
        logs
        ;;
    backup)
        backup
        ;;
    docker)
        docker_deploy
        ;;
    help|*)
        help
        ;;
esac
