# UE远程执行服务 - 文件监控版
# 在UE中执行后，会创建一个持续运行的服务

import unreal
import json
import os

# 通信路径
BASE = "/Users/dehuaibao/Documents/Unreal Projects/POLYGONCityPack 5.6/Docs/开发文档"
CMD_FILE = os.path.join(BASE, "ue_cmd.json")
RESULT_FILE = os.path.join(BASE, "ue_result.json")

# 全局状态
class RemoteService:
    last_cmd_time = 0
    running = True
    callback_registered = False

    @staticmethod
    def check_command():
        if not os.path.exists(CMD_FILE):
            return

        try:
            # 尝试获取独占锁 - 防止多个回调同时处理
            with open(CMD_FILE, 'r') as f:
                cmd = json.load(f)
        except:
            return

        # 立即删除命令文件，防止其他回调再次处理
        try:
            os.remove(CMD_FILE)
        except:
            pass

        print(f"[RemoteService] 执行: {cmd.get('type', 'unknown')}")

        result = {"success": False, "data": None, "error": None}

        try:
            if cmd.get("type") == "scan":
                result["data"] = RemoteService.scan(cmd.get("params", {}))
                result["success"] = True

            elif cmd.get("type") == "execute":
                code = cmd.get("code", "")
                local_vars = {"unreal": unreal, "service": RemoteService, "result": None}
                exec(code, local_vars)
                # 如果代码设置了result变量，返回它
                result["data"] = local_vars.get("result", "done")
                result["success"] = True

            elif cmd.get("type") == "stop":
                RemoteService.running = False
                result["data"] = "stopped"
                result["success"] = True

            else:
                result["error"] = f"Unknown type: {cmd.get('type')}"

        except Exception as e:
            result["error"] = str(e)

        with open(RESULT_FILE, 'w') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        print(f"[RemoteService] 完成: {result['success']}")

    @staticmethod
    def scan(params):
        paths = params.get("paths", [
            "/Game/PolygonCity/Meshes/Props",
            "/Game/PolygonCity/Meshes/Buildings",
            "/Game/PolygonCity/Meshes/Environments",
            "/Game/PolygonCity/Meshes/VehiclesRigged",
            "/Game/PolygonCity/Meshes/Characters"
        ])

        registry = unreal.AssetRegistryHelpers.get_asset_registry()
        assets = []

        for p in paths:
            for ad in registry.get_assets_by_path(p, recursive=True):
                obj_path = f"{ad.package_name}.{ad.asset_name}"
                try:
                    asset = unreal.EditorAssetLibrary.load_asset(obj_path)
                    info = {
                        "name": str(ad.asset_name),
                        "path": str(ad.package_name),
                        "type": type(asset).__name__
                    }
                    if isinstance(asset, unreal.StaticMesh):
                        b = asset.get_bounding_box()
                        info["dim"] = [round(b.max.x-b.min.x,2), round(b.max.y-b.min.y,2), round(b.max.z-b.min.z,2)]
                    assets.append(info)
                except: pass

        return assets

# 注册到UE的tick
def tick_callback(delta_time):
    if not RemoteService.running:
        return False
    RemoteService.check_command()
    return True

# 启动
print("=" * 50)
print("RemoteService 启动检查")
print("命令文件:", CMD_FILE)

# 检查是否已注册
if RemoteService.callback_registered:
    print("服务已在运行，跳过重复注册")
else:
    print("启动新服务实例")
    # 清空命令文件
    with open(CMD_FILE, 'w') as f:
        json.dump({"type": "ping"}, f)

    # 注册tick回调
    unreal.register_slate_post_tick_callback(tick_callback)
    RemoteService.callback_registered = True
    print("已注册tick回调，服务运行中...")
print("=" * 50)