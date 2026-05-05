#!/usr/bin/env python3
"""
AI错题本代理脚本
用法: python proxy.py
默认监听 0.0.0.0:5001
"""

import json
import os
import urllib.request
import urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler

# ============ 配置 ============
# 方式1：直接填死API Key（不推荐，会泄露）
# API_KEY = "your-api-key-here"
# BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"  # 豆包
# MODEL = "doubao-1-5-pro-32k-250115"  # 你的豆包模型ID

# 方式2：从环境变量读取（推荐）
API_KEY = os.environ.get("AI_API_KEY", "")
BASE_URL = os.environ.get("AI_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")
MODEL = os.environ.get("AI_MODEL", "doubao-1-5-pro-32k-250115")

PORT = int(os.environ.get("PORT", "5001"))

# 支持的提供商配置
PROVIDERS = {
    "doubao": {
        "base_url": "https://ark.cn-beijing.volces.com/api/v3",
        "model": "doubao-1-5-pro-32k-250115",
    },
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o-mini",
    },
    "siliconflow": {
        "base_url": "https://api.siliconflow.cn/v1",
        "model": "Qwen/Qwen2.5-72B-Instruct",
    },
    "dashscope": {
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "model": "qwen-plus",
    },
}


def send_ai_request(messages, api_key=None, provider=None):
    """调用AI API获取答案"""
    key = api_key or API_KEY
    if not key:
        raise Exception("未配置API Key，请设置环境变量 AI_API_KEY 或在请求中传入")

    # 确定base_url和model
    if provider and provider in PROVIDERS:
        cfg = PROVIDERS[provider]
        base = cfg["base_url"]
        model = cfg["model"]
    else:
        base = BASE_URL
        model = MODEL

    url = f"{base}/chat/completions"

    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.3,
        "max_tokens": 1024,
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            return result
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        raise Exception(f"API错误 {e.code}: {body}")
    except Exception as e:
        raise Exception(f"请求失败: {str(e)}")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # 简化日志输出
        print(f"[{self.command}] {self.path} - {args[0]}")

    def _set_headers(self, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.end_headers()

    def do_OPTIONS(self):
        self._set_headers()

    def do_GET(self):
        if self.path == "/health":
            self._set_headers()
            self.wfile.write(json.dumps({"status": "ok", "api_key_configured": bool(API_KEY)}).encode())
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "not found"}).encode())

    def do_POST(self):
        if self.path == "/chat":
            try:
                content_len = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(content_len).decode("utf-8")
                data = json.loads(body)

                messages = data.get("messages", [])
                api_key = data.get("api_key") or self.headers.get("Authorization", "").replace("Bearer ", "")
                provider = data.get("provider") or data.get("model")

                result = send_ai_request(messages, api_key, provider)
                self._set_headers()
                self.wfile.write(json.dumps(result).encode())
            except Exception as e:
                self._set_headers(500)
                self.wfile.write(json.dumps({"error": str(e)}).encode())
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "not found"}).encode())


def main():
    print("=" * 50)
    print("📷 AI错题本代理服务器")
    print("=" * 50)
    print(f"\n监听地址: http://0.0.0.0:{PORT}")
    print(f"健康检查: http://localhost:{PORT}/health")
    print(f"AI接口:   http://localhost:{PORT}/chat")
    print()

    if not API_KEY:
        print("⚠️ 警告: 未配置API Key")
        print("   请设置环境变量: export AI_API_KEY='your-key'")
        print("   或在请求中传入 api_key 字段")
        print()
        print("支持的提供商:")
        for name, cfg in PROVIDERS.items():
            print(f"   - {name}: {cfg['base_url']}")
        print()
        print("设置示例（豆包）:")
        print("   export AI_API_KEY='your-doubao-api-key'")
        print("   export AI_BASE_URL='https://ark.cn-beijing.volces.com/api/v3'")
        print("   export AI_MODEL='doubao-1-5-pro-32k-250115'")
        print()
        print("设置示例（硅基流动 - 国内可用，免费额度）:")
        print("   export AI_API_KEY='your-siliconflow-key'")
        print("   export AI_BASE_URL='https://api.siliconflow.cn/v1'")
        print("   export AI_MODEL='Qwen/Qwen2.5-72B-Instruct'")
        print()
    else:
        print(f"✅ API Key 已配置")
        print(f"   Base URL: {BASE_URL}")
        print(f"   Model:    {MODEL}")
        print()

    print("按 Ctrl+C 停止服务器\n")

    server = HTTPServer(("0.0.0.0", PORT), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务器已停止")


if __name__ == "__main__":
    main()
