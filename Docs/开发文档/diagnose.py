# 诊断脚本 - 找出StaticMesh扫描失败原因
import unreal

print("诊断开始...")

# 测试单个StaticMesh
test_path = "/Game/PolygonCity/Meshes/Props/SM_Prop_Cone_01"
print(f"\n测试资产: {test_path}")

try:
    # 方法1: EditorAssetLibrary
    print("\n方法1: EditorAssetLibrary.load_asset")
    asset1 = unreal.EditorAssetLibrary.load_asset(test_path)
    print(f"  结果: {type(asset1)}")
    if asset1:
        print(f"  类型检查 StaticMesh: {isinstance(asset1, unreal.StaticMesh)}")
        if isinstance(asset1, unreal.StaticMesh):
            bounds = asset1.get_bounding_box()
            print(f"  边界框: {bounds}")
except Exception as e:
    print(f"  错误: {e}")

try:
    # 方法2: 直接用包名加载
    print("\n方法2: unreal.load_asset")
    asset2 = unreal.load_asset(test_path)
    print(f"  结果: {type(asset2)}")
except Exception as e:
    print(f"  错误: {e}")

# 获取AssetRegistry信息
print("\n获取AssetRegistry信息:")
registry = unreal.AssetRegistryHelpers.get_asset_registry()
assets = registry.get_assets_by_path("/Game/PolygonCity/Meshes/Props", recursive=False)
print(f"找到 {len(assets)} 个资产")

for ad in assets[:3]:  # 只看前3个
    print(f"\n资产: {ad.asset_name}")
    print(f"  类: {ad.asset_class_path.asset_name}")
    print(f"  包: {ad.package_name}")

    # 尝试不同的加载方式
    try:
        # 用GetObjectPath
        obj_path = f"{ad.package_name}.{ad.asset_name}"
        print(f"  对象路径: {obj_path}")
        loaded = unreal.EditorAssetLibrary.load_asset(obj_path)
        print(f"  加载结果: {type(loaded)}")

        if isinstance(loaded, unreal.StaticMesh):
            bounds = loaded.get_bounding_box()
            size = bounds.max - bounds.min
            print(f"  尺寸: {size.x:.2f}, {size.y:.2f}, {size.z:.2f}")
    except Exception as e:
        print(f"  加载错误: {e}")

print("\n诊断完成")