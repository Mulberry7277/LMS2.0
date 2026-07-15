#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
VENV="$ROOT/.venv"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

ok()   { echo -e "  ${GREEN}[OK]${NC} $*"; }
warn() { echo -e "  ${YELLOW}[提示]${NC} $*"; }
err()  { echo -e "  ${RED}[错误]${NC} $*"; exit 1; }

# 检查是否已部署
[ -f "$VENV/bin/python" ] || err "未检测到虚拟环境，请先执行 bash deploy.sh 完成首次部署"
[ -d "$FRONTEND/node_modules" ] || err "未检测到前端依赖，请先执行 bash deploy.sh 完成首次部署"

echo ""
echo " ============================================"
echo "    内存实验室管理系统 LMS -- 启动"
echo " ============================================"
echo ""

cleanup() {
    echo ""
    warn "正在停止所有服务..."
    [ -n "${BACKEND_PID:-}" ] && kill "$BACKEND_PID" 2>/dev/null || true
    [ -n "${FRONTEND_PID:-}" ] && kill "$FRONTEND_PID" 2>/dev/null || true
    wait 2>/dev/null || true
    ok "已停止"
    exit 0
}
trap cleanup SIGINT SIGTERM

# 启动后端
echo "  启动后端服务..."
cd "$BACKEND"
"$VENV/bin/python" run.py &
BACKEND_PID=$!
ok "后端进程 PID=$BACKEND_PID"

# 等待后端就绪
echo "  等待后端就绪..."
for i in $(seq 1 10); do
    if curl -sf http://localhost:8000/health >/dev/null 2>&1; then
        ok "后端已就绪"
        break
    fi
    sleep 1
    if [ $i -eq 10 ]; then
        warn "后端未在 10s 内响应，继续启动前端（可能还在加载）"
    fi
done

# 启动前端
echo "  启动前端服务..."
cd "$FRONTEND"
npm run dev &
FRONTEND_PID=$!
ok "前端进程 PID=$FRONTEND_PID"

echo ""
echo " ============================================"
echo -e "   ${GREEN}系统已启动！${NC}"
echo ""
echo "   前端地址:  http://localhost:33211"
echo "   后端接口:  http://localhost:8000"
echo "   API 文档:  http://localhost:8000/docs"
echo ""
echo "   按 Ctrl+C 停止所有服务"
echo " ============================================"
echo ""

# 保持进程运行
wait
