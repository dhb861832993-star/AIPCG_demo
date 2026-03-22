#!/usr/bin/env python3
"""
UE远程执行客户端 - 直接控制Unreal Engine

用法:
    from ue_remote import UERemote
    ue = UERemote()

    # 执行任意代码
    ue.exec("import unreal; print(unreal.SystemLibrary.get_engine_version())")

    # 执行并获取返回值
    version = ue.eval("unreal.SystemLibrary.get_engine_version()")

    # 扫描资产
    assets = ue.scan_assets("/Game/PolygonCity/Meshes/Props")

    # 获取单个资产信息
    info = ue.get_asset_info("/Game/PolygonCity/Meshes/Props/SM_Prop_Cone_01")

    # 在场景中生成Actor
    ue.spawn_actor("/Game/PolygonCity/Meshes/Props/SM_Prop_Cone_01", location=(0,0,100))
"""

import json
import time
import os

BASE = "/Users/dehuaibao/Documents/Unreal Projects/POLYGONCityPack 5.6/Docs/开发文档"
CMD_FILE = os.path.join(BASE, "ue_cmd.json")
RESULT_FILE = os.path.join(BASE, "ue_result.json")

class UERemote:
    def __init__(self, timeout=10):
        self.timeout = timeout

    def _send(self, cmd):
        with open(CMD_FILE, 'w') as f:
            json.dump(cmd, f)

        start = time.time()
        while time.time() - start < self.timeout:
            try:
                with open(RESULT_FILE, 'r') as f:
                    result = json.load(f)
                if result.get("success") is not None:
                    return result
            except:
                pass
            time.sleep(0.2)
        return {"success": False, "error": "timeout"}

    def exec(self, code, timeout=None):
        """执行Python代码"""
        old_timeout = self.timeout
        if timeout:
            self.timeout = timeout
        result = self._send({"type": "execute", "code": code})
        self.timeout = old_timeout
        if not result["success"]:
            raise Exception(result.get("error", "Unknown error"))
        return result["data"]

    def eval(self, code, timeout=None):
        """执行代码并返回结果"""
        return self.exec(code, timeout)

    def scan_assets(self, path=None, timeout=30):
        """扫描资产"""
        paths = [path] if path else None
        result = self._send({"type": "scan", "params": {"paths": paths}})
        if result["success"]:
            return result["data"]
        raise Exception(result.get("error", "Scan failed"))

    def get_asset_info(self, asset_path):
        """获取单个资产信息"""
        code = f'''
import unreal
asset = unreal.EditorAssetLibrary.load_asset("{asset_path}")
if asset:
    info = {{"name": str(asset.get_name()), "type": type(asset).__name__}}
    if isinstance(asset, unreal.StaticMesh):
        b = asset.get_bounding_box()
        info["dimensions"] = [round(b.max.x-b.min.x,2), round(b.max.y-b.min.y,2), round(b.max.z-b.min.z,2)]
        info["materials"] = asset.get_num_materials()
        info["lods"] = asset.get_num_lods()
    result = info
else:
    result = None
'''
        return self.exec(code)

    def spawn_actor(self, asset_path, location=(0,0,0), rotation=(0,0,0)):
        """在场景中生成Actor"""
        code = f'''
import unreal
asset = unreal.EditorAssetLibrary.load_asset("{asset_path}")
if asset:
    loc = unreal.Vector({location[0]}, {location[1]}, {location[2]})
    rot = unreal.Rotator({rotation[0]}, {rotation[1]}, {rotation[2]})
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(asset, loc, rot)
    result = str(actor.get_name())
else:
    result = None
'''
        return self.exec(code)

    def get_actors(self):
        """获取场景中所有Actor"""
        code = '''
import unreal
actors = unreal.EditorLevelLibrary.get_all_level_actors()
result = [{"name": str(a.get_name()), "class": str(a.get_class().get_name())} for a in actors]
'''
        return self.eval(code)

    def delete_actor(self, actor_name):
        """删除Actor"""
        code = f'''
import unreal
actors = unreal.EditorLevelLibrary.get_all_level_actors()
for a in actors:
    if a.get_name() == "{actor_name}":
        unreal.EditorLevelLibrary.destroy_actor(a)
        result = True
        break
else:
    result = False
'''
        return self.eval(code)

    def stop(self):
        """停止远程服务"""
        return self._send({"type": "stop"})


# 全局实例
_ue = None

def get_ue():
    global _ue
    if _ue is None:
        _ue = UERemote()
    return _ue


# 命令行接口
if __name__ == "__main__":
    import sys

    ue = UERemote()

    if len(sys.argv) < 2:
        print("UE远程执行客户端")
        print("\n用法:")
        print("  python3 ue_remote.py eval <code>     - 执行代码并返回结果")
        print("  python3 ue_remote.py scan [path]     - 扫描资产")
        print("  python3 ue_remote.py info <path>     - 获取资产信息")
        print("  python3 ue_remote.py spawn <path>    - 在场景生成Actor")
        print("  python3 ue_remote.py actors          - 列出场景Actor")
        print("  python3 ue_remote.py stop            - 停止服务")
        sys.exit(1)

    cmd = sys.argv[1]

    try:
        if cmd == "eval" and len(sys.argv) > 2:
            code = " ".join(sys.argv[2:])
            result = ue.eval(code)
            print(json.dumps(result, indent=2, ensure_ascii=False))

        elif cmd == "exec" and len(sys.argv) > 2:
            code = " ".join(sys.argv[2:])
            result = ue.exec(code)
            print(json.dumps(result, indent=2, ensure_ascii=False))

        elif cmd == "scan":
            path = sys.argv[2] if len(sys.argv) > 2 else None
            assets = ue.scan_assets(path)
            print(f"扫描到 {len(assets)} 个资产")
            for a in assets[:10]:
                print(f"  {a['name']}: {a.get('dim', a.get('type'))}")
            if len(assets) > 10:
                print(f"  ... 还有 {len(assets)-10} 个")

        elif cmd == "info" and len(sys.argv) > 2:
            info = ue.get_asset_info(sys.argv[2])
            print(json.dumps(info, indent=2, ensure_ascii=False))

        elif cmd == "spawn" and len(sys.argv) > 2:
            name = ue.spawn_actor(sys.argv[2])
            print(f"已生成: {name}")

        elif cmd == "actors":
            actors = ue.get_actors()
            print(f"场景中有 {len(actors)} 个Actor")
            for a in actors[:20]:
                print(f"  {a['name']} ({a['class']})")

        elif cmd == "stop":
            ue.stop()
            print("服务已停止")

        else:
            print("未知命令或缺少参数")

    except Exception as e:
        print(f"错误: {e}")