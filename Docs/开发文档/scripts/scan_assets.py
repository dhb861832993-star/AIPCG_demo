"""
UE 资产扫描脚本
在 UE 编辑器中运行，导出完整资产信息到 YAML

使用方法:
1. 确保启用了 Python Editor Script Plugin
2. 在 UE 中打开 Python 控制台 (Window > Developer Tools > Output Log > Python)
3. 运行: exec(open("scan_assets.py").read())
"""

import unreal
import json
import os

# ========== 配置 ==========
PROJECT_PATH = "/Game/PolygonCity"
OUTPUT_PATH = "D:/asset_scan_result.json"  # 修改为你的输出路径

# ========== 扫描函数 ==========

def get_asset_details(asset, asset_path):
    """获取单个资产的详细信息"""
    details = {
        "name": str(asset.asset_name),
        "path": str(asset_path),
        "type": str(asset.asset_class_path.asset_name),
    }

    # 加载资产
    loaded_asset = unreal.EditorAssetLibrary.load_asset(asset_path)

    if loaded_asset is None:
        return details

    # ========== 静态网格 ==========
    if isinstance(loaded_asset, unreal.StaticMesh):
        details["type"] = "StaticMesh"

        # 边界框尺寸
        bounds = loaded_asset.get_bounds()
        details["bounds"] = {
            "origin": [bounds.origin.x, bounds.origin.y, bounds.origin.z],
            "box_extent": [bounds.box_extent.x, bounds.box_extent.y, bounds.box_extent.z],
            "sphere_radius": bounds.sphere_radius
        }
        details["size"] = {
            "x": bounds.box_extent.x * 2,
            "y": bounds.box_extent.y * 2,
            "z": bounds.box_extent.z * 2
        }

        # 材质槽
        materials = []
        for i in range(loaded_asset.get_num_sections()):
            mat = loaded_asset.get_material(i)
            if mat:
                materials.append(str(mat.get_name()))
        details["materials"] = materials

        # Socket 点
        sockets = []
        for socket in loaded_asset.get_sockets():
            sockets.append({
                "name": str(socket.get_socket_name()),
                "location": [socket.relative_location.x, socket.relative_location.y, socket.relative_location.z],
                "rotation": [socket.relative_rotation.pitch, socket.relative_rotation.yaw, socket.relative_rotation.roll]
            })
        details["sockets"] = sockets

        # 碰撞信息
        details["has_collision"] = loaded_asset.get_collision_complexity() != unreal.CollisionComplexity.NO_COLLISION
        details["collision_complexity"] = str(loaded_asset.get_collision_complexity())

        # LOD 数量
        details["lod_count"] = loaded_asset.get_num_lods()

        # 三角形数量
        details["triangle_count"] = loaded_asset.get_num_triangles()

    # ========== 骨骼网格 ==========
    elif isinstance(loaded_asset, unreal.SkeletalMesh):
        details["type"] = "SkeletalMesh"

        # 边界框
        bounds = loaded_asset.get_bounds()
        details["bounds"] = {
            "origin": [bounds.origin.x, bounds.origin.y, bounds.origin.z],
            "box_extent": [bounds.box_extent.x, bounds.box_extent.y, bounds.box_extent.z]
        }

        # 骨骼数量
        skeleton = loaded_asset.get_skeleton()
        if skeleton:
            details["bone_count"] = skeleton.get_referenceSkeleton().get_num()

        # 材质
        materials = []
        for i in range(loaded_asset.get_material_count()):
            mat = loaded_asset.get_material(i)
            if mat:
                materials.append(str(mat.get_name()))
        details["materials"] = materials

    # ========== 材质 ==========
    elif isinstance(loaded_asset, unreal.Material) or isinstance(loaded_asset, unreal.MaterialInstanceConstant):
        details["type"] = "Material"
        details["is_instance"] = isinstance(loaded_asset, unreal.MaterialInstanceConstant)

        # 材质属性
        if hasattr(loaded_asset, 'get_blend_mode'):
            details["blend_mode"] = str(loaded_asset.get_blend_mode())
        if hasattr(loaded_asset, 'is_two_sided'):
            details["two_sided"] = loaded_asset.is_two_sided()

    # ========== 蓝图 ==========
    elif isinstance(loaded_asset, unreal.Blueprint):
        details["type"] = "Blueprint"
        # 可以获取蓝图类信息
        bp_class = loaded_asset.get_class()
        if bp_class:
            details["parent_class"] = str(bp_class.get_name())

    # ========== 纹理 ==========
    elif isinstance(loaded_asset, unreal.Texture2D):
        details["type"] = "Texture2D"
        details["size"] = {
            "width": loaded_asset.blueprint_get_size_x(),
            "height": loaded_asset.blueprint_get_size_y()
        }
        details["format"] = str(loaded_asset.get_pixel_format())

    return details


def scan_project(project_path):
    """扫描项目资产"""
    print(f"开始扫描: {project_path}")

    asset_registry = unreal.AssetRegistryHelpers.get_asset_registry()

    # 获取所有资产
    assets = asset_registry.get_assets_by_path(project_path, recursive=True)

    print(f"发现 {len(assets)} 个资产")

    results = {
        "project_path": str(project_path),
        "scan_time": str(unreal.SystemLibrary.get_game_time_in_seconds()),
        "total_count": len(assets),
        "categories": {},
        "assets": []
    }

    # 扫描每个资产
    for i, asset in enumerate(assets):
        asset_path = str(asset.package_name)

        # 进度显示
        if i % 50 == 0:
            print(f"扫描进度: {i}/{len(assets)}")

        try:
            details = get_asset_details(asset, asset_path)
            results["assets"].append(details)

            # 分类统计
            asset_type = details.get("type", "Unknown")
            if asset_type not in results["categories"]:
                results["categories"][asset_type] = 0
            results["categories"][asset_type] += 1

        except Exception as e:
            print(f"扫描失败: {asset_path}, 错误: {e}")
            results["assets"].append({
                "name": str(asset.asset_name),
                "path": asset_path,
                "type": "Unknown",
                "error": str(e)
            })

    return results


def save_results(results, output_path):
    """保存扫描结果"""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"结果已保存到: {output_path}")


# ========== 主执行 ==========

if __name__ == "__main__":
    print("=" * 50)
    print("UE 资产扫描器 v1.0")
    print("=" * 50)

    # 执行扫描
    results = scan_project(PROJECT_PATH)

    # 打印统计
    print("\n========== 扫描结果 ==========")
    print(f"总资产数: {results['total_count']}")
    print("\n分类统计:")
    for cat, count in results["categories"].items():
        print(f"  {cat}: {count}")

    # 保存结果
    save_results(results, OUTPUT_PATH)

    print("\n扫描完成!")