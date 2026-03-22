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
selected = unreal.EditorLevelLibrary.get_selected_level_actors()

bare_list = [a for a in selected if "Bare" in a.get_actor_label()]
if bare_list:
    center_x = sum(b.get_actor_location().x for b in bare_list) / len(bare_list)
    center_y = sum(b.get_actor_location().y for b in bare_list) / len(bare_list)
else:
    center_x = 0
    center_y = 0

actors = []
for a in selected:
    label = a.get_actor_label()
    loc = a.get_actor_location()
    rot = a.get_actor_rotation()
    actors.append({
        "label": label,
        "dx": round(loc.x - center_x, 0),
        "dy": round(loc.y - center_y, 0),
        "yaw": round(rot.yaw, 0)
    })

actors.sort(key=lambda x: (x["dx"], x["dy"]))
{"center": [center_x, center_y], "count": len(actors), "actors": actors}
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

    result = data.get("data", {})
    if isinstance(result, list):
        print("返回格式错误")
        print(result)
    else:
        center = result.get("center", [0, 0])
        actors = result.get("actors", [])

        print(f"十字路口中心: ({center[0]:.0f}, {center[1]:.0f})")
        print(f"选中 {result.get('count', 0)} 个Actor\n")

        roads = []
        sidewalks = []
        crossing = []
        bare = []
        corner = []

        for a in actors:
            label = a["label"]
            if "Road_02" in label and "Bare" not in label and "Crossing" not in label:
                roads.append(a)
            elif "Sidewalk" in label and "Corner" not in label:
                sidewalks.append(a)
            elif "Crossing" in label:
                crossing.append(a)
            elif "Bare" in label:
                bare.append(a)
            elif "Corner" in label:
                corner.append(a)

        print("=== 主路 Road ===")
        for r in roads:
            print(f"  {r['label']}: offset=({r['dx']}, {r['dy']}), Yaw={r['yaw']}")

        print("\n=== 人行道 Sidewalk ===")
        for s in sidewalks:
            print(f"  {s['label']}: offset=({s['dx']}, {s['dy']}), Yaw={s['yaw']}")

        print("\n=== 斑马线 Crossing ===")
        for c in crossing:
            print(f"  {c['label']}: offset=({c['dx']}, {c['dy']}), Yaw={c['yaw']}")

        print("\n=== 中心 Bare ===")
        for b in bare:
            print(f"  {b['label']}: offset=({b['dx']}, {b['dy']}), Yaw={b['yaw']}")

        print("\n=== 拐角 Corner ===")
        for c in corner:
            print(f"  {c['label']}: offset=({c['dx']}, {c['dy']}), Yaw={c['yaw']}")
else:
    print("超时")