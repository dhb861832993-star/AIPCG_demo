# 简单扫描脚本 - 只扫描一次，不循环
import unreal
import json

print("开始扫描...")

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
    for ad in registry.get_assets_by_path(p, recursive=True):
        try:
            asset = unreal.EditorAssetLibrary.load_asset(ad.package_name)
            info = {
                "name": str(ad.asset_name),
                "path": str(ad.package_name),
                "type": type(asset).__name__ if asset else "None"
            }

            if isinstance(asset, unreal.StaticMesh):
                bounds = asset.get_bounding_box()
                info["dim"] = [round(float(bounds.max.x - bounds.min.x), 2),
                              round(float(bounds.max.y - bounds.min.y), 2),
                              round(float(bounds.max.z - bounds.min.z), 2)]
                info["mat"] = asset.get_num_materials()
                info["lod"] = asset.get_num_lods()
            elif isinstance(asset, unreal.SkeletalMesh):
                try:
                    b = asset.get_editor_property('imported_bounds')
                    if b:
                        info["dim"] = [round(float(b.box_extent.x * 2), 2),
                                      round(float(b.box_extent.y * 2), 2),
                                      round(float(b.box_extent.z * 2), 2)]
                except: pass

            all_assets.append(info)
        except Exception as e:
            print(f"跳过: {ad.asset_name}")

output = "/Users/dehuaibao/Documents/Unreal Projects/POLYGONCityPack 5.6/Docs/开发文档/knowledge_base/assets/asset_details.json"
with open(output, "w") as f:
    json.dump(all_assets, f, indent=2)

print(f"完成! 共 {len(all_assets)} 个资产")
print(f"保存到: {output}")