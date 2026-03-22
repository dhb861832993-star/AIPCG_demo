import json
import time
import os

BASE = "/Users/dehuaibao/Documents/Unreal Projects/POLYGONCityPack 5.6/Docs/开发文档"
CMD_FILE = os.path.join(BASE, "ue_cmd.json")
RESULT_FILE = os.path.join(BASE, "ue_result.json")

if os.path.exists(RESULT_FILE):
    os.remove(RESULT_FILE)

code = '''
import unreal

# 获取选中的十字路口中心
selected = unreal.EditorLevelLibrary.get_selected_level_actors()
bare_list = [a for a in selected if "Bare" in a.get_actor_label()]
if bare_list:
    center_x = sum(b.get_actor_location().x for b in bare_list) / len(bare_list)
    center_y = sum(b.get_actor_location().y for b in bare_list) / len(bare_list)
else:
    center_x = -7475.0
    center_y = 53790.0

# 搜索主路Actor (包含Road_02但不是Bare/Crossing)
all_actors = unreal.EditorLevelLibrary.get_all_level_actors()
roads = []

for a in all_actors:
    label = a.get_actor_label()
    # 主路标识：包含Test_Road_Seg或Road_02但不是Bare/Crossing
    if ("Test_Road_Seg" in label or "Road_02" in label) and "Bare" not in label and "Crossing" not in label:
        loc = a.get_actor_location()
        rot = a.get_actor_rotation()
        roads.append({
            "label": label,
            "x": round(loc.x - center_x, 0),
            "y": round(loc.y - center_y, 0),
            "yaw": round(rot.yaw, 0)
        })

roads.sort(key=lambda x: (x["x"], x["y"]))
result = roads
'''

cmd = {"type": "execute", "code": code}
with open(CMD_FILE, 'w') as f:
    json.dump(cmd, f)

start = time.time()
while time.time() - start < 20:
    try:
        with open(RESULT_FILE, 'r') as f:
            data = json.load(f)
        if data.get("success") is not None:
            break
    except:
        pass
    time.sleep(0.2)

if os.path.exists(RESULT_FILE):
    with open(RESULT_FILE, 'r') as f:
        data = json.load(f)

    roads = data.get("data", [])

    print(f"找到 {len(roads)} 个主路Road Actor\n")

    # 找出每个方向的第一段
    print("=== 主路起始位置（每方向第一段）===\n")

    # 按坐标分组
    south = [r for r in roads if r["y"] < -1000]  # Y负方向
    north = [r for r in roads if r["y"] > 1000]   # Y正方向
    west = [r for r in roads if r["x"] < -1000]   # X负方向
    east = [r for r in roads if r["x"] > 1000]    # X正方向

    if south:
        south.sort(key=lambda x: -x["y"])  # 按Y从大到小排序
        print(f"南向主路 (Y-):")
        for r in south[:4]:
            print(f"  {r['label']}: offset=({r['x']}, {r['y']}), Yaw={r['yaw']}")
        print()

    if north:
        north.sort(key=lambda x: x["y"])
        print(f"北向主路 (Y+):")
        for r in north[:4]:
            print(f"  {r['label']}: offset=({r['x']}, {r['y']}), Yaw={r['yaw']}")
        print()

    if west:
        west.sort(key=lambda x: -x["x"])
        print(f"西向主路 (X-):")
        for r in west[:4]:
            print(f"  {r['label']}: offset=({r['x']}, {r['y']}), Yaw={r['yaw']}")
        print()

    if east:
        east.sort(key=lambda x: x["x"])
        print(f"东向主路 (X+):")
        for r in east[:4]:
            print(f"  {r['label']}: offset=({r['x']}, {r['y']}), Yaw={r['yaw']}")
        print()
else:
    print("超时")