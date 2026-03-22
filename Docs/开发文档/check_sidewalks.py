#!/usr/bin/env python3
import json
import time
import os

BASE = "/Users/dehuaibao/Documents/Unreal Projects/POLYGONCityPack 5.6/Docs/开发文档"
CMD_FILE = os.path.join(BASE, "ue_cmd.json")
RESULT_FILE = os.path.join(BASE, "ue_result.json")

# 清除旧结果
if os.path.exists(RESULT_FILE):
    os.remove(RESULT_FILE)

# 发送命令
cmd = {
    "type": "execute",
    "code": """
import unreal
actors = unreal.EditorLevelLibrary.get_all_level_actors()
sidewalks = [a for a in actors if 'Sidewalk' in a.get_actor_label()]
result = []
for sw in sidewalks:
    loc = sw.get_actor_location()
    result.append(f"{sw.get_actor_label()}: ({loc.x}, {loc.y}, {loc.z})")
result.sort()
"\\n".join(result)
"""
}

with open(CMD_FILE, 'w') as f:
    json.dump(cmd, f)

# 等待结果
start = time.time()
while time.time() - start < 10:
    try:
        with open(RESULT_FILE, 'r') as f:
            data = json.load(f)
        if data.get("success") is not None:
            print(json.dumps(data, indent=2, ensure_ascii=False))
            break
    except:
        pass
    time.sleep(0.2)
else:
    print("超时")