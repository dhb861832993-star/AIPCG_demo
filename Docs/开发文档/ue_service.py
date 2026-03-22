# UE端服务脚本 - 在UE Output Log Python中执行一次即可
# 此脚本会监控命令文件并执行，实现自动化通信

import unreal
import json
import os
import time
import threading

# 通信文件路径
BASE_PATH = "/Users/dehuaibao/Documents/Unreal Projects/POLYGONCityPack 5.6/Docs/开发文档"
CMD_FILE = os.path.join(BASE_PATH, "ue_command.json")
RESULT_FILE = os.path.join(BASE_PATH, "ue_result.json")

def execute_command(cmd_data):
    """执行接收到的命令"""
    cmd_type = cmd_data.get("type", "unknown")
    params = cmd_data.get("params", {})

    result = {"success": False, "data": None, "error": None}

    try:
        if cmd_type == "scan_assets":
            # 扫描资产
            result["data"] = scan_assets(params)
            result["success"] = True

        elif cmd_type == "get_asset_info":
            # 获取单个资产信息
            asset_path = params.get("path")
            result["data"] = get_asset_info(asset_path)
            result["success"] = True

        elif cmd_type == "ping":
            result["data"] = "pong"
            result["success"] = True

        elif cmd_type == "execute_python":
            # 执行任意Python代码
            code = params.get("code", "")
            exec_globals = {"unreal": unreal}
            exec(code, exec_globals)
            result["data"] = "executed"
            result["success"] = True

        elif cmd_type == "stop":
            result["data"] = "stopping"
            result["success"] = True
            return result, True  # 停止信号

        else:
            result["error"] = f"Unknown command: {cmd_type}"

    except Exception as e:
        result["error"] = str(e)

    return result, False

def scan_assets(params):
    """扫描资产"""
    paths = params.get("paths", [
        "/Game/PolygonCity/Meshes/Props",
        "/Game/PolygonCity/Meshes/Buildings",
        "/Game/PolygonCity/Meshes/Environments",
        "/Game/PolygonCity/Meshes/VehiclesRigged",
        "/Game/PolygonCity/Meshes/Characters"
    ])

    asset_registry = unreal.AssetRegistryHelpers.get_asset_registry()
    all_assets = []

    for path in paths:
        asset_list = asset_registry.get_assets_by_path(path, recursive=True)
        for asset_data in asset_list:
            asset_info = {
                "name": str(asset_data.asset_name),
                "path": str(asset_data.package_name),
                "class": str(asset_data.asset_class_path.asset_name),
            }

            # 加载并获取详细信息
            asset = unreal.EditorAssetLibrary.load_asset(asset_data.package_name)
            if asset:
                asset_info["loaded"] = True

                # 静态网格体
                if isinstance(asset, unreal.StaticMesh):
                    asset_info["type"] = "StaticMesh"
                    try:
                        bounds = asset.get_bounding_box()
                        size = bounds.max - bounds.min
                        asset_info["dimensions"] = {
                            "x": round(float(size.x), 2),
                            "y": round(float(size.y), 2),
                            "z": round(float(size.z), 2)
                        }
                    except: pass
                    try: asset_info["material_count"] = asset.get_num_materials()
                    except: pass
                    try: asset_info["lod_count"] = asset.get_num_lods()
                    except: pass
                    try: asset_info["has_collision"] = asset.get_body_setup() is not None
                    except: pass

                # 骨骼网格体
                elif isinstance(asset, unreal.SkeletalMesh):
                    asset_info["type"] = "SkeletalMesh"
                    try:
                        imported_bounds = asset.get_editor_property('imported_bounds')
                        if imported_bounds:
                            extent = imported_bounds.box_extent
                            asset_info["dimensions"] = {
                                "x": round(float(extent.x * 2), 2),
                                "y": round(float(extent.y * 2), 2),
                                "z": round(float(extent.z * 2), 2)
                            }
                    except: pass
                    try:
                        skeleton = asset.get_skeleton()
                        if skeleton:
                            ref_skel = skeleton.get_reference_skeleton()
                            asset_info["bone_count"] = ref_skel.get_num() if ref_skel else 0
                    except: pass

                elif isinstance(asset, unreal.Skeleton):
                    asset_info["type"] = "Skeleton"
                    try:
                        ref_skel = asset.get_reference_skeleton()
                        asset_info["bone_count"] = ref_skel.get_num() if ref_skel else 0
                    except: pass

                elif isinstance(asset, unreal.PhysicsAsset):
                    asset_info["type"] = "PhysicsAsset"

            all_assets.append(asset_info)

    return all_assets

def get_asset_info(asset_path):
    """获取单个资产详细信息"""
    asset = unreal.EditorAssetLibrary.load_asset(asset_path)
    if not asset:
        return None

    info = {
        "name": str(asset.get_name()),
        "path": asset_path,
        "type": type(asset).__name__
    }

    # 根据类型获取详细信息
    if isinstance(asset, unreal.StaticMesh):
        try:
            bounds = asset.get_bounding_box()
            info["dimensions"] = {
                "x": round(float(bounds.max.x - bounds.min.x), 2),
                "y": round(float(bounds.max.y - bounds.min.y), 2),
                "z": round(float(bounds.max.z - bounds.min.z), 2)
            }
            info["material_count"] = asset.get_num_materials()
            info["lod_count"] = asset.get_num_lods()
            info["uv_channels"] = asset.get_num_uv_channels()
            info["has_collision"] = asset.get_body_setup() is not None
        except Exception as e:
            info["error"] = str(e)

    return info

def file_monitor():
    """文件监控循环"""
    print("UE服务已启动，等待命令...")
    print(f"命令文件: {CMD_FILE}")
    print("发送停止命令: 设置 type='stop'")

    last_mtime = 0

    while True:
        try:
            # 检查命令文件
            if os.path.exists(CMD_FILE):
                mtime = os.path.getmtime(CMD_FILE)
                if mtime > last_mtime:
                    last_mtime = mtime

                    # 读取命令
                    with open(CMD_FILE, 'r') as f:
                        cmd_data = json.load(f)

                    print(f"\n收到命令: {cmd_data.get('type')}")

                    # 执行命令
                    result, should_stop = execute_command(cmd_data)

                    # 写入结果
                    with open(RESULT_FILE, 'w') as f:
                        json.dump(result, f, indent=2, ensure_ascii=False)

                    print(f"执行完成: success={result['success']}")

                    if should_stop:
                        print("服务停止")
                        break

        except Exception as e:
            print(f"错误: {e}")

        time.sleep(0.5)

# 启动服务
print("="*60)
print("UE Python 文件通信服务")
print("="*60)
file_monitor()