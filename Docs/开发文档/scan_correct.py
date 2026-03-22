# 正确的深度扫描脚本
import unreal
import json

print("开始深度扫描...")

paths = [
    "/Game/PolygonCity/Meshes/Props",
    "/Game/PolygonCity/Meshes/Buildings",
    "/Game/PolygonCity/Meshes/Environments",
    "/Game/PolygonCity/Meshes/VehiclesRigged",
    "/Game/PolygonCity/Meshes/Characters"
]

registry = unreal.AssetRegistryHelpers.get_asset_registry()
all_assets = []
stats = {"StaticMesh": 0, "SkeletalMesh": 0, "Skeleton": 0, "PhysicsAsset": 0, "Other": 0}

for p in paths:
    print(f"扫描: {p}")
    assets = registry.get_assets_by_path(p, recursive=True)

    for ad in assets:
        asset_name = str(ad.asset_name)
        package_name = str(ad.package_name)
        asset_class = str(ad.asset_class_path.asset_name)

        info = {
            "name": asset_name,
            "path": package_name,
            "class": asset_class
        }

        # 正确的对象路径格式
        obj_path = f"{package_name}.{asset_name}"

        try:
            asset = unreal.EditorAssetLibrary.load_asset(obj_path)

            if isinstance(asset, unreal.StaticMesh):
                stats["StaticMesh"] += 1
                info["type"] = "StaticMesh"

                bounds = asset.get_bounding_box()
                info["dimensions"] = {
                    "x": round(float(bounds.max.x - bounds.min.x), 2),
                    "y": round(float(bounds.max.y - bounds.min.y), 2),
                    "z": round(float(bounds.max.z - bounds.min.z), 2)
                }
                info["materials"] = asset.get_num_materials()
                info["lods"] = asset.get_num_lods()

                # 碰撞
                body = asset.get_body_setup()
                info["has_collision"] = body is not None

            elif isinstance(asset, unreal.SkeletalMesh):
                stats["SkeletalMesh"] += 1
                info["type"] = "SkeletalMesh"

                # 尝试获取边界
                try:
                    imported_bounds = asset.get_editor_property('imported_bounds')
                    if imported_bounds:
                        info["dimensions"] = {
                            "x": round(float(imported_bounds.box_extent.x * 2), 2),
                            "y": round(float(imported_bounds.box_extent.y * 2), 2),
                            "z": round(float(imported_bounds.box_extent.z * 2), 2)
                        }
                except:
                    pass

                # 骨骼
                skel = asset.get_skeleton()
                if skel:
                    info["skeleton"] = str(skel.get_name())
                    ref = skel.get_reference_skeleton()
                    if ref:
                        info["bones"] = ref.get_num()

            elif isinstance(asset, unreal.Skeleton):
                stats["Skeleton"] += 1
                info["type"] = "Skeleton"
                ref = asset.get_reference_skeleton()
                if ref:
                    info["bones"] = ref.get_num()

            elif isinstance(asset, unreal.PhysicsAsset):
                stats["PhysicsAsset"] += 1
                info["type"] = "PhysicsAsset"

            else:
                stats["Other"] += 1
                info["type"] = asset_class

        except Exception as e:
            info["error"] = str(e)[:50]

        all_assets.append(info)

print(f"\n扫描完成! 共 {len(all_assets)} 个资产")
print("\n类型统计:")
for t, c in stats.items():
    if c > 0:
        print(f"  {t}: {c}")

# 保存
output = "/Users/dehuaibao/Documents/Unreal Projects/POLYGONCityPack 5.6/Docs/开发文档/knowledge_base/assets/asset_details.json"
with open(output, "w") as f:
    json.dump(all_assets, f, indent=2)
print(f"\n保存到: {output}")