#!/bin/bash
# 一键部署到 GitHub Pages
# 使用前需要：
# 1. 在 https://github.com/new 创建空仓库，名字如 house-calc
# 2. 运行本脚本

set -e

echo "===== 房产置换测算 - GitHub Pages 部署 ====="
echo ""

if ! command -v gh &> /dev/null; then
    echo "正在安装 GitHub CLI..."
    brew install gh
fi

# 检查登录状态
if ! gh auth status &>/dev/null; then
    echo "请先登录 GitHub："
    gh auth login
fi

read -p "GitHub 用户名: " USERNAME
read -p "仓库名 (如 house-calc): " REPO

REMOTE="https://github.com/$USERNAME/$REPO.git"

git remote add origin "$REMOTE" 2>/dev/null || git remote set-url origin "$REMOTE"

# 推送到 gh-pages 分支
git checkout -b gh-pages 2>/dev/null || git checkout gh-pages
git push -u origin gh-pages --force

echo ""
echo "===== 部署成功 ====="
echo "访问地址: https://$USERNAME.github.io/$REPO"
echo ""
echo "如果 404，请去 GitHub 仓库 Settings -> Pages -> Source 选择 gh-pages 分支"
