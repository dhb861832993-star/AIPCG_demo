# 知识库资产结构说明
# 生成时间: 2026-03-22

## 文件结构

```
assets/
├── asset_inventory.yaml     # 资产汇总清单 (YAML格式，人工可读)
├── asset_details.json       # 资产详细信息 (JSON格式，程序处理)
├── asset_tags.json          # 资产标签索引 (含标签统计和索引)
├── tags_config.yaml         # 标签系统配置 (定义标签和匹配规则)
└── README.md               # 本文件
```

## 文件说明

### asset_inventory.yaml
资产汇总清单，按类别组织，包含：
- 项目统计信息
- 按目录分类的资产列表
- 各类别的尺寸范围

### asset_details.json
资产详细信息，每个资产包含：
- name: 资产名称
- path: UE资产路径
- type: 资产类型 (StaticMesh/SkeletalMesh等)
- dimensions: 尺寸 [x, y, z]
- materials: 材质数量
- lods: LOD数量

### asset_tags.json
资产标签数据，包含：
- total_assets: 总资产数
- tag_statistics: 标签统计
- tag_index: 标签索引 (标签 -> 资产名列表)
- assets: 带标签的资产列表

### tags_config.yaml
标签系统配置，定义：
- 标签分类 (功能类型、位置区域、尺寸类别等)
- 自动匹配规则 (关键词、前缀、后缀)
- 手动标签 (特殊资产)

## 标签分类

| 分类 | 说明 | 示例标签 |
|------|------|----------|
| 功能类型 | 资产功能用途 | door, window, stairs, roof |
| 位置区域 | 适合放置位置 | indoor, outdoor, rooftop |
| 建筑类型 | 建筑相关分类 | apartment, shop, office |
| 尺寸类别 | 按尺寸分类 | small, medium, large, xlarge |
| 模块化 | 组合特性 | stackable, corner, straight |

## 使用方法

### 查询工具
```bash
# 列出所有标签
python3 tag_query.py tags

# 按标签查找 (AND模式)
python3 tag_query.py find door building

# 按标签查找 (OR模式)
python3 tag_query.py find door window --or

# 按名称搜索
python3 tag_query.py search Apartment

# 查看统计
python3 tag_query.py stats
```

### Python API
```python
from tag_query import AssetTagQuery

query = AssetTagQuery()

# 按标签查找
assets = query.find_by_tags(['door', 'building'])

# 按名称搜索
assets = query.search('Apartment')

# 获取资产标签
tags = query.get_asset_tags('SM_Prop_Cone_01')
```

## 待完善功能

- [ ] 资产组合预设 (presets/)
- [ ] 使用频率统计 (statistics/)
- [ ] 性能数据 (顶点数、面数)
- [ ] 资产依赖关系