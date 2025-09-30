import requests
import json

# 测试元素反应计算接口
reaction_data = {
    "em": 100,
    "base_reaction_multiplier": 1.5
}

try:
    response = requests.post("http://127.0.0.1:8000/calculate_reaction", 
                            json=reaction_data)
    print("状态码:", response.status_code)
    print("响应内容:", response.json())
except Exception as e:
    print("请求出错:", e)