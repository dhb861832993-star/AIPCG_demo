# POLYGONCityPack 资产深度扫描脚本 v2
# 修复UE5.6 API兼容性问题

import unreal
import json
from collections import defaultdict

def scan_all_assets():
    """深度扫描所有资产"""

    asset_registry = unreal.AssetRegistryHelpers.get_asset_registry()

    content_paths = [
        "/Game/PolygonCity/Meshes/Props",
        "/Game/PolygonCity/Meshes/Buildings",
        "/Game/PolygonCity/Meshes/Environments",
        "/Game/PolygonCity/Meshes/VehiclesRigged",
        "/Game/PolygonCity/Meshes/Characters"
    ]

    all_assets = []
    stats = {"success": 0, "failed": 0, "errors": defaultdict(int)}

    for path in content_paths:
        print(f"正在扫描: {path}")
        asset_data_list = asset_registry.get_assets_by_path(path, recursive=True)

        for asset_data in asset_data_list:
            try:
                asset_info = scan_single_asset(asset_data)
                all_assets.append(asset_info)
                stats["success"] += 1
            except Exception as e:
                stats["failed"] += 1
                error_type = str(e).split(":")[0] if ":" in str(e) else str(e)[:50]
                stats["errors"][error_type] += 1

    print("\n" + "="*60)
    print("扫描统计")
    print("="*60)
    print(f"成功: {stats['success']}")
    print(f"失败: {stats['failed']}")
    if stats["errors"]:
        print("\n错误类型:")
        for err, count in stats["errors"].items():
            print(f"  {err}: {count}")

    return all_assets

def scan_single_asset(asset_data):
    """扫描单个资产"""

    info = {
        "name": str(asset_data.asset_name),
        "path": str(asset_data.package_name),
        "class": str(asset_data.asset_class_path.asset_name),
    }

    # 加载资产
    asset = unreal.EditorAssetLibrary.load_asset(asset_data.package_name)

    if asset is None:
        info["loaded"] = False
        return info

    info["loaded"] = True

    # ========== 静态网格体 ==========
    if isinstance(asset, unreal.StaticMesh):
        info["type"] = "StaticMesh"

        # 边界框
        try:
            bounds = asset.get_bounding_box()
            size = bounds.max - bounds.min
            info["dimensions"] = {
                "x": round(float(size.x), 2),
                "y": round(float(size.y), 2),
                "z": round(float(size.z), 2)
            }
            info["bounding_box"] = {
                "min": [round(float(bounds.min.x), 2), round(float(bounds.min.y), 2), round(float(bounds.min.z), 2)],
                "max": [round(float(bounds.max.x), 2), round(float(bounds.max.y), 2), round(float(bounds.max.z), 2)]
            }
        except:
            info["dimensions"] = None

        # 材质数量
        try:
            info["material_count"] = asset.get_num_materials()
        except:
            info["material_count"] = None

        # LOD数量
        try:
            info["lod_count"] = asset.get_num_lods()
        except:
            info["lod_count"] = None

        # UV通道
        try:
            info["uv_channels"] = asset.get_num_uv_channels()
        except:
            info["uv_channels"] = None

        # Body Setup (碰撞)
        try:
            body_setup = asset.get_body_setup()
            info["has_collision"] = body_setup is not None
        except:
            info["has_collision"] = None

    # ========== 骨骼网格体 ==========
    elif isinstance(asset, unreal.SkeletalMesh):
        info["type"] = "SkeletalMesh"

        # 边界框 - 使用不同方法
        try:
            # 尝试获取ImportedBounds
            imported_bounds = asset.get_editor_property('imported_bounds')
            if imported_bounds:
                origin = imported_bounds.origin
                box_extent = imported_bounds.box_extent
                info["dimensions"] = {
                    "x": round(float(box_extent.x * 2), 2),
                    "y": round(float(box_extent.y * 2), 2),
                    "z": round(float(box_extent.z * 2), 2)
                }
                info["bounds_origin"] = [round(float(origin.x), 2), round(float(origin.y), 2), round(float(origin.z), 2)]
        except:
            info["dimensions"] = None

        # 骨骼信息
        try:
            skeleton = asset.get_skeleton()
            if skeleton:
                info["skeleton_name"] = str(skeleton.get_name())
                # 尝试获取骨骼数量
                ref_skeleton = skeleton.get_reference_skeleton()
                if ref_skeleton:
                    info["bone_count"] = ref_skeleton.get_num()
        except:
            pass

        # 材质
        try:
            info["material_count"] = asset.get_num_materials()
        except:
            info["material_count"] = None

    # ========== 骨骼 ==========
    elif isinstance(asset, unreal.Skeleton):
        info["type"] = "Skeleton"
        try:
            ref_skeleton = asset.get_reference_skeleton()
            if ref_skeleton:
                info["bone_count"] = ref_skeleton.get_num()
        except:
            pass

    # ========== 物理资产 ==========
    elif isinstance(asset, unreal.PhysicsAsset):
        info["type"] = "PhysicsAsset"
        # 物理体数量
        try:
            info["body_count"] = len(asset.get_editor_property('skeletal_body_setups') or [])
        except:
            pass

    else:
        info["type"] = str(type(asset).__name__)

    return info

def generate_report(assets):
    """生成报告"""

    # 按类型分组
    by_type = defaultdict(list)
    for asset in assets:
        t = asset.get("type", "Unknown")
        by_type[t].append(asset)

    # 按目录分组
    by_path = defaultdict(list)
    for asset in assets:
        path = str(asset.get("path", "")).rsplit('/', 1)[0]
        by_path[path].append(asset)

    print("\n" + "="*60)
    print("资产统计报告")
    print("="*60)
    print(f"\n总资产数: {len(assets)}")

    print("\n按类型统计:")
    for t, items in sorted(by_type.items(), key=lambda x: len(x[1]), reverse=True):
        print(f"  {t}: {len(items)}")

    print("\n按目录统计:")
    for path, items in sorted(by_path.items()):
        folder = path.split('/')[-1]
        print(f"  {folder}: {len(items)}")

    # 尺寸分析（静态网格体）
    static_meshes = [a for a in assets if a.get("type") == "StaticMesh" and a.get("dimensions")]
    if static_meshes:
        print("\n静态网格体尺寸范围:")
        dims = [a["dimensions"] for a in static_meshes]
        max_x = max(d["x"] for d in dims)
        max_y = max(d["y"] for d in dims)
        max_z = max(d["z"] for d in dims)
        min_x = min(d["x"] for d in dims)
        min_y = min(d["y"] for d in dims)
        min_z = min(d["z"] for d in dims)
        print(f"  X: {min_x:.1f} ~ {max_x:.1f}")
        print(f"  Y: {min_y:.1f} ~ {max_y:.1f}")
        print(f"  Z: {min_z:.1f} ~ {max_z:.1f}")

    return by_type, by_path

# ========== 执行扫描 ==========
print("="*60)
print("POLYGONCityPack 资产深度扫描 v2")
print("="*60)

all_assets = scan_all_assets()
by_type, by_path = generate_report(all_assets)

# 保存结果
output_file = "/Users/dehuaibao/Documents/Unreal Projects/POLYGONCityPack 5.6/Docs/开发文档/knowledge_base/assets/asset_details.json"
try:
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_assets, f, indent=2, ensure_ascii=False)
    print(f"\n已保存到: {output_file}")
except Exception as e:
    print(f"\n保存失败: {e}")

print(f"\n扫描完成!")