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
actors = unreal.EditorLevelLibrary.get_selected_level_actors()

result = []
for a in actors:
    loc = a.get_actor_location()
    rot = a.get_actor_rotation()
    label = a.get_actor_label()

    mesh_comps = a.get_components_by_class(unreal.StaticMeshComponent)
    materials = []
    for comp in mesh_comps:
        for i in range(comp.get_num_materials()):
            mat = comp.get_material(i)
            if mat:
                materials.append(str(mat.get_name()))

    result.append({
        "label": label,
        "x": loc.x,
        "y": loc.y,
        "yaw": round(rot.yaw, 0),
        "materials": materials[:3]
    })

# 计算中心点
bare_list = [r for r in result if "Bare" in r["label"]]
if bare_list:
    center_x = sum(b["x"] for b in bare_list) / len(bare_list)
    center_y = sum(b["y"] for b in bare_list) / len(bare_list)
else:
    center_x = 0
    center_y = 0

# 添加偏移信息
for r in result:
    r["dx"] = round(r["x"] - center_x, 0)
    r["dy"] = round(r["y"] - center_y, 0)

result
'''

cmd = {"type": "execute", "code": code}
with open(CMD_FILE, 'w') as f:
    json.dump(cmd, f)

start = time.time()
while time.time() - start < 15:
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

    result = data.get("data", [])

    crossing = [r for r in result if "Crossing" in r["label"]]
    bare = [r for r in result if "Bare" in r["label"]]
    corner = [r for r in result if "Corner" in r["label"]]

    print("=== Road_Crossing ===")
    for c in sorted(crossing, key=lambda x: (x["dx"], x["dy"])):
        print(f"{c['label']}: offset=({c['dx']}, {c['dy']}), Yaw={c['yaw']}, Mat={c['materials']}")

    print("\n=== Road_Bare ===")
    for b in sorted(bare, key=lambda x: (x["dx"], x["dy"])):
        print(f"{b['label']}: offset=({b['dx']}, {b['dy']}), Yaw={b['yaw']}, Mat={b['materials']}")

    print("\n=== Sidewalk_Corner ===")
    for c in sorted(corner, key=lambda x: (x["dx"], x["dy"])):
        print(f"{c['label']}: offset=({c['dx']}, {c['dy']}), Yaw={c['yaw']}, Mat={c['materials']}")
else:
    print("超时")