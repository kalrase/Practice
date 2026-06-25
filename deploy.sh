#!/bin/bash
# ============================================================
# GroupItem 一键部署脚本
# 使用方法: bash deploy.sh [start|stop|restart|status|logs|backup]
# ============================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 项目根目录
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_DIR"

# Compose 命令兼容（支持 docker-compose 和 docker compose）
if command -v docker-compose &> /dev/null; then
    COMPOSE_CMD="docker-compose"
else
    COMPOSE_CMD="docker compose"
fi

# ------------------------------------------------------------
# 工具函数
# ------------------------------------------------------------
print_info()    { echo -e "${BLUE}[INFO]${NC} $1"; }
print_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
print_error()   { echo -e "${RED}[ERROR]${NC} $1"; }
print_cmd()     { echo -e "  ${CYAN}$1${NC}  $2"; }

# 从 .env 读取变量（去掉注释和空行）
get_env_var() {
    local key="$1"
    local default="$2"
    local value
    value=$(grep -E "^${key}=" .env 2>/dev/null | tail -1 | cut -d '=' -f2- | sed 's/^["'\'']\(.*\)["'\'']/\1/')
    echo "${value:-$default}"
}

# ------------------------------------------------------------
# 1. 检查 Docker 和 Docker Compose 是否安装
# ------------------------------------------------------------
check_docker() {
    print_info "检查 Docker 环境..."

    if ! command -v docker &> /dev/null; then
        print_error "Docker 未安装，请先安装 Docker"
        print_info "安装指南: https://docs.docker.com/get-docker/"
        exit 1
    fi

    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
        print_error "Docker Compose 未安装，请先安装 Docker Compose"
        print_info "安装指南: https://docs.docker.com/compose/install/"
        exit 1
    fi

    # 检查 Docker 守护进程是否运行
    if ! docker info &> /dev/null; then
        print_error "Docker 服务未运行，请启动 Docker 后重试"
        exit 1
    fi

    print_success "Docker 环境检查通过 (docker: $(docker --version | awk '{print $3}' | tr -d ','))"
}

# ------------------------------------------------------------
# 2. 检查 .env 文件，不存在则从 .env.example 复制
# ------------------------------------------------------------
check_env() {
    print_info "检查环境配置文件..."

    if [ ! -f .env ]; then
        if [ -f .env.example ]; then
            print_warning ".env 文件不存在，正在从 .env.example 复制..."
            cp .env.example .env
            print_warning "已创建 .env 文件，请根据实际情况修改以下关键配置:"
            print_warning "  - MYSQL_ROOT_PASSWORD / MYSQL_PASSWORD"
            print_warning "  - APP_SECRET_KEY / JWT_SECRET_KEY"
            print_warning "  - DB_PASSWORD"
            echo ""
        else
            print_error ".env.example 文件也不存在，无法创建 .env"
            exit 1
        fi
    else
        print_success ".env 文件已存在"
    fi
}

# ------------------------------------------------------------
# 3. 构建 Docker 镜像
# ------------------------------------------------------------
build_services() {
    print_info "构建 Docker 镜像..."
    $COMPOSE_CMD build "$@"
    print_success "Docker 镜像构建完成"
}

# ------------------------------------------------------------
# 4. 启动服务
# ------------------------------------------------------------
start_services() {
    print_info "启动所有服务..."
    $COMPOSE_CMD up -d
    print_success "所有服务已启动"
}

# ------------------------------------------------------------
# 5. 等待 MySQL 启动
# ------------------------------------------------------------
wait_for_mysql() {
    print_info "等待 MySQL 服务就绪..."

    local max_retries=30
    local retry=0
    local mysql_root_pass
    mysql_root_pass=$(get_env_var "MYSQL_ROOT_PASSWORD" "root_password_change_me")

    while [ $retry -lt $max_retries ]; do
        if $COMPOSE_CMD exec -T mysql mysqladmin ping -h localhost -u root -p"${mysql_root_pass}" --silent 2>/dev/null; then
            print_success "MySQL 服务已就绪"
            return 0
        fi
        retry=$((retry + 1))
        print_info "等待 MySQL 启动... ($retry/$max_retries)"
        sleep 2
    done

    print_error "MySQL 服务启动超时（$((max_retries * 2)) 秒）"
    print_info "请检查日志: $COMPOSE_CMD logs mysql"
    exit 1
}

# ------------------------------------------------------------
# 6. 初始化数据库（如果需要）
# ------------------------------------------------------------
init_database() {
    local mysql_root_pass
    mysql_root_pass=$(get_env_var "MYSQL_ROOT_PASSWORD" "root_password_change_me")

    # 执行初始化 SQL
    if [ -f database/init.sql ]; then
        print_info "执行数据库初始化脚本 (database/init.sql)..."
        $COMPOSE_CMD exec -T mysql mysql -u root -p"${mysql_root_pass}" < database/init.sql
        print_success "数据库初始化完成"
    else
        print_warning "database/init.sql 不存在，跳过初始化"
    fi

    # 执行迁移脚本（如果存在）
    if [ -d database/migrations ] && ls database/migrations/*.sql &>/dev/null; then
        print_info "执行数据库迁移脚本..."
        for migration in database/migrations/*.sql; do
            print_info "  执行: $(basename "$migration")"
            $COMPOSE_CMD exec -T mysql mysql -u root -p"${mysql_root_pass}" < "$migration"
        done
        print_success "数据库迁移完成"
    fi
}

# ------------------------------------------------------------
# 7. 显示服务状态和访问地址
# ------------------------------------------------------------
show_status() {
    print_info "服务运行状态:"
    echo "------------------------------------------------------------"
    $COMPOSE_CMD ps
    echo "------------------------------------------------------------"
}

show_access_info() {
    local h5_port admin_port backend_port
    h5_port=$(get_env_var "FRONTEND_H5_PORT" "80")
    admin_port=$(get_env_var "FRONTEND_ADMIN_PORT" "81")
    backend_port=$(get_env_var "BACKEND_PORT" "8000")

    echo ""
    echo "============================================================"
    print_success "部署完成！服务访问地址："
    echo "============================================================"
    print_info "H5 前端:       http://localhost:${h5_port}"
    print_info "管理后台:      http://localhost:${admin_port}"
    print_info "后端 API:      http://localhost:${backend_port}"
    print_info "API 文档:      http://localhost:${backend_port}/api/docs"
    echo "============================================================"
    print_info "默认管理员账号: admin / admin123"
    echo "============================================================"
}

# ------------------------------------------------------------
# 8. 常用命令提示
# ------------------------------------------------------------
show_common_commands() {
    echo ""
    print_info "常用命令："
    echo "------------------------------------------------------------"
    print_cmd "查看日志:"       "bash deploy.sh logs"
    print_cmd "停止服务:"       "bash deploy.sh stop"
    print_cmd "重启服务:"       "bash deploy.sh restart"
    print_cmd "备份数据库:"     "bash deploy.sh backup"
    print_cmd "查看状态:"       "bash deploy.sh status"
    print_cmd "重新构建:"       "bash deploy.sh build"
    print_cmd "更新部署:"       "bash deploy.sh update"
    print_cmd "清理所有资源:"   "bash deploy.sh cleanup"
    echo "------------------------------------------------------------"
}

# ------------------------------------------------------------
# 停止 / 重启 / 日志
# ------------------------------------------------------------
stop_services() {
    print_info "停止所有服务..."
    $COMPOSE_CMD down
    print_success "所有服务已停止"
}

restart_services() {
    print_info "重启所有服务..."
    $COMPOSE_CMD restart
    print_success "所有服务已重启"
}

show_logs() {
    $COMPOSE_CMD logs -f --tail=100
}

# ------------------------------------------------------------
# 备份数据库
# ------------------------------------------------------------
backup_database() {
    local mysql_root_pass db_name
    mysql_root_pass=$(get_env_var "MYSQL_ROOT_PASSWORD" "root_password_change_me")
    db_name=$(get_env_var "MYSQL_DATABASE" "groupitem")

    local backup_dir="database/backups"
    local timestamp
    timestamp=$(date +"%Y%m%d_%H%M%S")
    local backup_file="${backup_dir}/${db_name}_${timestamp}.sql"

    mkdir -p "$backup_dir"

    print_info "备份数据库 ${db_name}..."
    $COMPOSE_CMD exec -T mysql mysqldump -u root -p"${mysql_root_pass}" \
        --single-transaction --routines --triggers --events \
        "$db_name" > "$backup_file"

    local file_size
    file_size=$(du -h "$backup_file" | cut -f1)
    print_success "数据库备份完成: ${backup_file} (${file_size})"

    # 清理 30 天前的备份
    local old_backups
    old_backups=$(find "$backup_dir" -name "*.sql" -mtime +30 2>/dev/null | wc -l)
    if [ "$old_backups" -gt 0 ]; then
        print_info "清理 30 天前的备份文件 (${old_backups} 个)..."
        find "$backup_dir" -name "*.sql" -mtime +30 -delete
    fi
}

# ------------------------------------------------------------
# 清理资源
# ------------------------------------------------------------
cleanup() {
    print_warning "这将删除所有容器、镜像和数据卷（包括数据库数据）"
    read -p "确定要继续吗？(y/N): " confirm

    if [ "$confirm" = "y" ] || [ "$confirm" = "Y" ]; then
        print_info "停止并删除所有容器、镜像和数据卷..."
        $COMPOSE_CMD down -v --rmi all
        print_success "清理完成"
    else
        print_info "已取消清理操作"
    fi
}

# ------------------------------------------------------------
# 更新服务
# ------------------------------------------------------------
update_services() {
    print_info "更新服务..."

    # 备份数据库
    if $COMPOSE_CMD ps mysql 2>/dev/null | grep -q "Up"; then
        print_info "更新前自动备份数据库..."
        backup_database
    fi

    # 拉取最新代码
    if [ -d .git ]; then
        print_info "拉取最新代码..."
        git pull
    fi

    # 重新构建并启动
    build_services
    $COMPOSE_CMD up -d

    # 等待 MySQL 就绪后执行迁移
    wait_for_mysql
    init_database

    show_status
    print_success "服务更新完成"
}

# ------------------------------------------------------------
# 帮助信息
# ------------------------------------------------------------
show_help() {
    echo ""
    echo "============================================================"
    echo "  GroupItem 一键部署脚本"
    echo "============================================================"
    echo ""
    echo "使用方法: bash deploy.sh [命令]"
    echo ""
    echo "可用命令:"
    echo "------------------------------------------------------------"
    print_cmd "start      " "构建并启动所有服务（首次部署）"
    print_cmd "stop       " "停止所有服务"
    print_cmd "restart    " "重启所有服务"
    print_cmd "status     " "显示服务运行状态"
    print_cmd "logs       " "查看服务日志（实时跟踪）"
    print_cmd "build      " "重新构建 Docker 镜像"
    print_cmd "update     " "更新代码并重新部署（自动备份）"
    print_cmd "init-db    " "手动初始化/迁移数据库"
    print_cmd "backup     " "备份 MySQL 数据库"
    print_cmd "cleanup    " "清理所有资源（删除容器、镜像和数据）"
    print_cmd "help       " "显示此帮助信息"
    echo "------------------------------------------------------------"
    echo ""
    echo "示例:"
    echo "  bash deploy.sh start      # 首次部署"
    echo "  bash deploy.sh logs       # 查看实时日志"
    echo "  bash deploy.sh restart    # 重启服务"
    echo "  bash deploy.sh backup     # 备份数据库"
    echo "  bash deploy.sh update     # 更新并重新部署"
    echo ""
}

# ------------------------------------------------------------
# 主函数
# ------------------------------------------------------------
main() {
    # 检查 Docker 环境（help 命令除外）
    if [ "${1:-}" != "help" ] && [ "${1:-}" != "--help" ] && [ "${1:-}" != "-h" ]; then
        check_docker
    fi

    # 加载环境变量
    if [ -f .env ]; then
        set -a
        # shellcheck disable=SC1091
        source <(grep -v '^#' .env | sed 's/\r$//')
        set +a
    fi

    case "${1:-start}" in
        start)
            check_env
            build_services
            start_services
            wait_for_mysql
            init_database
            show_status
            show_access_info
            show_common_commands
            ;;
        stop)
            stop_services
            ;;
        restart)
            restart_services
            show_status
            ;;
        status)
            show_status
            ;;
        logs)
            show_logs
            ;;
        build)
            build_services
            ;;
        update)
            check_env
            update_services
            show_access_info
            ;;
        init-db)
            wait_for_mysql
            init_database
            ;;
        backup)
            backup_database
            ;;
        cleanup)
            cleanup
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            print_error "未知命令: $1"
            show_help
            exit 1
            ;;
    esac
}

main "$@"
