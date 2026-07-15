#!/usr/bin/env bash

ROOT="$(cd "$(dirname "$0")" && pwd)"
VENV="$ROOT/.venv"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"
DATA="$ROOT/data"
DB="$DATA/lms.db"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BOLD='\033[1m'
NC='\033[0m'

ok()   { echo -e "  ${GREEN}[OK]${NC} $*"; }
warn() { echo -e "  ${YELLOW}[警告]${NC} $*"; }
fail() {
    echo ""
    echo -e "  ${RED}${BOLD}[错误]${NC} $*"
    echo ""
    echo -e "  ${RED}${BOLD}╔══════════════════════════════════╗${NC}"
    echo -e "  ${RED}${BOLD}║        部署失败，请修复后重试      ║${NC}"
    echo -e "  ${RED}${BOLD}╚══════════════════════════════════╝${NC}"
    echo ""
    exit 1
}

echo ""
echo " ============================================"
echo "    内存实验室管理系统 LMS -- 首次部署"
echo " ============================================"
echo ""

# ── 1. 检查 Python ────────────────────────────────────────────────────────────
echo "[1/6] 检查 Python ..."
if ! command -v python3 &>/dev/null; then
    fail "未检测到 python3\n\n  修复方法：请安装 Python 3.10+\n  下载地址：https://www.python.org/downloads/"
fi

# 检查 Python 版本是否 >= 3.10
PY_VER_OK=$(python3 -c 'import sys; print("OK" if sys.version_info >= (3, 10) else "FAIL")' 2>/dev/null)
if [ "$PY_VER_OK" != "OK" ]; then
    PY_VER=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")' 2>/dev/null)
    fail "当前 Python 版本过低 ($PY_VER)！\n\n  Model Context Protocol (mcp) 依赖要求 Python >= 3.10。\n  修复方法：请安装更高版本的 Python (建议 3.10 或 3.11+)\n  下载地址：https://www.python.org/downloads/"
fi

PY_VER=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")' 2>/dev/null)
ok "$(python3 --version | head -n 1)  (兼容正常)"
echo ""

# ── 2. 检查 Node.js ───────────────────────────────────────────────────────────
echo "[2/6] 检查 Node.js ..."
if ! command -v node &>/dev/null; then
    fail "未检测到 Node.js\n\n  修复方法：请安装 Node.js 18+\n  推荐使用 nvm：https://github.com/nvm-sh/nvm"
fi
ok "Node.js $(node --version)"
echo ""

# ── 3. 创建虚拟环境 + 安装后端依赖 ───────────────────────────────────────────
echo "[3/6] 准备 Python 虚拟环境 ..."
if [ ! -f "$VENV/bin/python" ]; then
    echo "  创建虚拟环境 .venv ..."
    if ! python3 -m venv "$VENV" 2>&1; then
        fail "虚拟环境创建失败\n\n  修复方法：确认已安装 python3-venv\n    Ubuntu/Debian: sudo apt install python3-venv\n    CentOS:        sudo yum install python3-venv"
    fi
    ok "虚拟环境创建完成"
else
    ok "虚拟环境已存在，跳过创建"
fi

echo "  安装后端依赖（阿里云镜像）..."
INSTALL_LOG=$(mktemp)
if ! "$VENV/bin/pip" install -r "$BACKEND/requirements.txt" \
        -i https://mirrors.aliyun.com/pypi/simple/ \
        --trusted-host mirrors.aliyun.com -q 2>"$INSTALL_LOG"; then
    warn "阿里云镜像失败，切换清华镜像..."
    if ! "$VENV/bin/pip" install -r "$BACKEND/requirements.txt" \
            -i https://pypi.tuna.tsinghua.edu.cn/simple/ \
            --trusted-host pypi.tuna.tsinghua.edu.cn -q 2>"$INSTALL_LOG"; then
        warn "国内镜像均失败，使用官方源（可能较慢）..."
        if ! "$VENV/bin/pip" install -r "$BACKEND/requirements.txt" 2>"$INSTALL_LOG"; then
            echo ""
            echo "  pip 输出："
            cat "$INSTALL_LOG"
            rm -f "$INSTALL_LOG"
            fail "后端依赖安装失败\n\n  修复方法：\n    1. 检查网络连接\n    2. 查看上方 pip 错误信息，确认 requirements.txt 中的包版本兼容性\n    3. 手动运行：.venv/bin/pip install -r backend/requirements.txt"
        fi
    fi
fi
rm -f "$INSTALL_LOG"
ok "后端依赖安装完成"
echo ""

# ── 4. 初始化数据库 ───────────────────────────────────────────────────────────
echo "[4/6] 初始化数据库 ..."
mkdir -p "$DATA"
if [ -f "$DB" ]; then
    ok "数据库已存在，跳过初始化"
else
    cd "$BACKEND"
    DB_LOG=$(mktemp)
    if ! "$VENV/bin/python" init_db.py 2>&1 | tee "$DB_LOG"; then
        echo ""
        fail "数据库初始化失败\n\n  修复方法：\n    1. 查看上方错误信息\n    2. 确认 backend/app/models/ 中的模型字段与 init_db.py 一致\n    3. 手动运行：cd backend && ../.venv/bin/python init_db.py"
    fi
    # 检查输出中是否包含 [错误]（init_db.py 内部错误但未抛出非零退出码的兜底）
    if grep -q "\[错误\]\|Error during" "$DB_LOG" 2>/dev/null; then
        rm -f "$DB_LOG"
        fail "数据库初始化过程中出现错误（见上方输出）\n\n  修复方法：手动运行 cd backend && ../.venv/bin/python init_db.py 查看详情"
    fi
    rm -f "$DB_LOG"
    ok "数据库初始化完成"
fi
echo ""

# ── 5. 安装前端依赖 ───────────────────────────────────────────────────────────
echo "[5/6] 安装前端依赖 ..."
cd "$FRONTEND"
if [ ! -d "node_modules" ]; then
    NPM_LOG=$(mktemp)
    if ! npm install --registry https://registry.npmmirror.com 2>"$NPM_LOG"; then
        warn "淘宝镜像失败，使用官方源..."
        if ! npm install 2>"$NPM_LOG"; then
            echo ""
            echo "  npm 输出："
            cat "$NPM_LOG"
            rm -f "$NPM_LOG"
            fail "前端依赖安装失败\n\n  修复方法：\n    1. 检查网络连接\n    2. 查看上方 npm 错误信息\n    3. 手动运行：cd frontend && npm install"
        fi
    fi
    rm -f "$NPM_LOG"
    ok "前端依赖安装完成"
else
    ok "node_modules 已存在，跳过"
fi
echo ""

# ── 6. 完成 ───────────────────────────────────────────────────────────────────
echo "[6/6] 部署完成"
echo ""
echo -e " ${GREEN}============================================${NC}"
echo -e " ${GREEN}  部署成功！执行以下命令启动系统：${NC}"
echo ""
echo "     bash start.sh"
echo ""
echo "  默认登录账号："
echo "    admin / admin123          系统管理员"
echo "    labadmin / labadmin123    实验室管理员"
echo "    tester / tester123        测试员"
echo "    projectowner / po123      项目负责人"
echo -e " ${GREEN}============================================${NC}"
echo ""
