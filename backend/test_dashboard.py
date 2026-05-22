#!/usr/bin/env python3
import requests
import json

# 测试dashboard端点
url = "http://localhost:8001/api/v1/stats/dashboard"

# 首先尝试不带token的请求
print("1. 测试不带token的请求:")
response = requests.get(url)
print(f"状态码: {response.status_code}")
print(f"响应内容: {response.text}")
print()

# 如果有token，可以在这里添加带token的测试
# headers = {"Authorization": "Bearer your_token_here"}
# response = requests.get(url, headers=headers)
# print(f"带token的响应: {response.text}")