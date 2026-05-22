#!/bin/bash

echo "Starting Frontend Development Server..."

# 检查Node.js版本
node_version=$(node --version 2>&1 | cut -d'v' -f2)
required_version="18.0.0"
if [ "$(printf '%s\n' "$required_version" "$node_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "Warning: Node.js 18+ recommended. Current version: v$node_version"
fi

# 安装依赖
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
fi

# 启动开发服务器
echo "Starting development server on http://localhost:3000"
npm run dev