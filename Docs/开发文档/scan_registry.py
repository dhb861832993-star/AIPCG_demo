# 不加载资产的扫描 - 直接从AssetRegistry获取
import unreal
import json

print("开始扫描(免加载模式)...")

paths = [
    "/Game/PolygonCity/Meshes/Props",
    "/Game/PolygonCity/Meshes/Buildings",
    "/Game/PolygonCity/Meshes/Environments",
    "/Game/PolygonCity/Meshes/VehiclesRigged",
    "/Game/PolygonCity/Meshes/Characters"
]

registry = unreal.AssetRegistryHelpers.get_asset_registry()
all_assets = []

for p in paths:
    print(f"扫描: {p}")
    assets = registry.get_assets_by_path(p, recursive=True)
    for ad in assets:
        info = {
            "name": str(ad.asset_name),
            "path": str(ad.package_name),
            "class": str(ad.asset_class_path.asset_name)
        }

        # 尝试从AssetData获取标签信息
        tags = ad.get_tag_map() if hasattr(ad, 'get_tag_map') else {}

        # 尝试获取边界信息(如果标签里有)
        if 'Bounds' in tags:
            info["bounds"] = tags['Bounds']

        all_assets.append(info)

# 统计
from collections import Counter
classes = Counter(a["class"] for a in all_assets)

print(f"\n扫描完成! 共 {len(all_assets)} 个资产")
print("\n类型统计:")
for cls, count in classes.most_common():
    print(f"  {cls}: {count}")

# 保存
output = "/Users/dehuaibao/Documents/Unreal Projects/POLYGONCityPack 5.6/Docs/开发文档/knowledge_base/assets/asset_list.json"
with open(output, "w") as f:
    json.dump(all_assets, f, indent=2)
print(f"\n保存到: {output}")