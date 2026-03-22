# POLYGONCityPack 资产深度扫描脚本
# 在UE Output Log (Python模式) 中执行: exec(open("路径/asset_scanner.py").read())

import unreal
import json
from collections import defaultdict

def scan_all_assets():
    """深度扫描所有资产，获取详细信息"""

    asset_registry = unreal.AssetRegistryHelpers.get_asset_registry()

    # 资产路径
    content_paths = [
        "/Game/PolygonCity/Meshes/Props",
        "/Game/PolygonCity/Meshes/Buildings",
        "/Game/PolygonCity/Meshes/Environments",
        "/Game/PolygonCity/Meshes/VehiclesRigged",
        "/Game/PolygonCity/Meshes/Characters"
    ]

    all_assets = []

    for path in content_paths:
        print(f"正在扫描: {path}")

        # 获取该路径下所有资产
        asset_data_list = asset_registry.get_assets_by_path(path, recursive=True)

        for asset_data in asset_data_list:
            try:
                asset_info = scan_single_asset(asset_data, asset_registry)
                all_assets.append(asset_info)
            except Exception as e:
                print(f"扫描失败: {asset_data.asset_name} - {e}")

    return all_assets

def scan_single_asset(asset_data, asset_registry):
    """扫描单个资产获取详细信息"""

    info = {
        "name": str(asset_data.asset_name),
        "path": str(asset_data.package_name),
        "class": str(asset_data.asset_class_path.asset_name),
    }

    # 获取实际资产对象
    asset = unreal.EditorAssetLibrary.load_asset(asset_data.package_name)

    if asset is None:
        info["loaded"] = False
        return info

    info["loaded"] = True

    # ========== 静态网格体 ==========
    if isinstance(asset, unreal.StaticMesh):
        info["type"] = "StaticMesh"

        # 边界框信息
        bounds = asset.get_bounding_box()
        info["bounding_box"] = {
            "min": [float(bounds.min.x), float(bounds.min.y), float(bounds.min.z)],
            "max": [float(bounds.max.x), float(bounds.max.y), float(bounds.max.z)],
        }

        # 计算实际尺寸
        size = bounds.max - bounds.min
        info["dimensions"] = {
            "x": float(size.x),
            "y": float(size.y),
            "z": float(size.z)
        }

        # 碰撞信息
        info["collision"] = {
            "complex": asset.get_editor_property("collision_complexity").name if hasattr(asset, 'get_editor_property') else "unknown",
            "body_setup_exists": asset.get_body_setup() is not None,
        }

        # 材质信息
        materials = []
        for i in range(asset.get_num_materials()):
            mat = asset.get_material(i)
            if mat:
                materials.append(str(mat.get_name()))
        info["materials"] = materials
        info["material_count"] = len(materials)

        # LOD信息
        info["lod_count"] = asset.get_num_lods()

        # 顶点数和三角形数
        num_verts = 0
        num_tris = 0
        for lod_idx in range(asset.get_num_lods()):
            lod_info = asset.get_lod_info(lod_idx)
            # 获取渲染数据
        info["vertex_count"] = "N/A"  # 需要更复杂的获取方式
        info["triangle_count"] = "N/A"

        # UV通道数
        info["uv_channels"] = asset.get_num_uv_channels()

    # ========== 骨骼网格体 ==========
    elif isinstance(asset, unreal.SkeletalMesh):
        info["type"] = "SkeletalMesh"

        # 边界框
        bounds = asset.get_bounding_box()
        info["bounding_box"] = {
            "min": [float(bounds.min.x), float(bounds.min.y), float(bounds.min.z)],
            "max": [float(bounds.max.x), float(bounds.max.y), float(bounds.max.z)],
        }

        size = bounds.max - bounds.min
        info["dimensions"] = {
            "x": float(size.x),
            "y": float(size.y),
            "z": float(size.z)
        }

        # 骨骼信息
        skeleton = asset.get_skeleton()
        if skeleton:
            bones = skeleton.get_editor_property("bone_tree") if hasattr(skeleton, 'get_editor_property') else []
            info["bone_count"] = len(bones) if bones else "unknown"
            info["skeleton_name"] = str(skeleton.get_name())

        # 材质
        materials = []
        for i in range(asset.get_num_materials()):
            mat = asset.get_material(i)
            if mat:
                materials.append(str(mat.get_name()))
        info["materials"] = materials
        info["material_count"] = len(materials)

    # ========== 其他类型 ==========
    else:
        info["type"] = str(type(asset).__name__)

    return info

def generate_report(assets):
    """生成统计报告"""

    # 按类型分组
    by_type = defaultdict(list)
    for asset in assets:
        asset_type = asset.get("type", "Unknown")
        by_type[asset_type].append(asset)

    print("\n" + "="*60)
    print("资产扫描报告")
    print("="*60)

    print(f"\n总资产数: {len(assets)}")

    print("\n按类型统计:")
    for asset_type, items in by_type.items():
        print(f"  {asset_type}: {len(items)}")

    # 按目录分组
    by_path = defaultdict(list)
    for asset in assets:
        path = str(asset.get("path", "")).rsplit('/', 1)[0]
        by_path[path].append(asset)

    print("\n按目录统计:")
    for path, items in sorted(by_path.items()):
        print(f"  {path}: {len(items)}")

    return by_type, by_path

def save_to_json(assets, output_path):
    """保存到JSON文件"""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(assets, f, indent=2, ensure_ascii=False)
    print(f"\n已保存到: {output_path}")

# ========== 执行扫描 ==========
print("开始深度扫描资产...")
all_assets = scan_all_assets()
by_type, by_path = generate_report(all_assets)

# 保存结果
output_file = "/Users/dehuaibao/Documents/Unreal Projects/POLYGONCityPack 5.6/Docs/开发文档/knowledge_base/assets/asset_details.json"
save_to_json(all_assets, output_file)

print(f"\n扫描完成! 共扫描 {len(all_assets)} 个资产")