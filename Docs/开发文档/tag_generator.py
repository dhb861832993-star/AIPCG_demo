#!/usr/bin/env python3
"""
资产标签生成器
扫描资产并根据配置自动分配标签
"""

import json
import re
import os
import yaml

BASE = "/Users/dehuaibao/Documents/Unreal Projects/POLYGONCityPack 5.6/Docs/开发文档/knowledge_base/assets"
TAGS_CONFIG = os.path.join(BASE, "tags_config.yaml")
ASSET_DETAILS = os.path.join(BASE, "asset_details.json")
OUTPUT_FILE = os.path.join(BASE, "asset_tags.json")

def load_config():
    """加载标签配置"""
    with open(TAGS_CONFIG, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def load_assets():
    """加载资产详情"""
    with open(ASSET_DETAILS, 'r', encoding='utf-8') as f:
        return json.load(f)

def match_keywords(name, keywords):
    """检查名称是否匹配关键词

    支持两种匹配模式:
    - 普通关键词: 子串匹配
    - _开头的关键词: 精确匹配单词边界 (如 "_Tree" 匹配 "SM_Env_Tree_01" 但不匹配 "SM_Street_01")
    """
    name_lower = name.lower()
    for kw in keywords:
        kw_lower = kw.lower()
        if kw.startswith("_"):
            # 精确匹配: 关键词必须作为独立单词出现
            # 检查是否在名称中作为 _Word_ 或 _Word 结尾出现
            pattern = kw_lower.replace("_", "_")
            if pattern in name_lower:
                return True
        else:
            # 普通子串匹配
            if kw_lower in name_lower:
                return True
    return False

def get_max_dim(asset):
    """获取资产最大尺寸"""
    if "dimensions" in asset:
        dims = asset["dimensions"]
        if isinstance(dims, dict):
            return max(dims.get("x", 0), dims.get("y", 0), dims.get("z", 0))
        elif isinstance(dims, list) and len(dims) >= 3:
            return max(dims)
    return 0

def auto_tag_asset(asset, config):
    """为单个资产生成标签"""
    name = asset.get("name", "")
    tags = set()

    # 1. 处理分类标签
    for category in config.get("categories", []):
        for tag_info in category.get("tags", []):
            keywords = tag_info.get("keywords", [])
            if match_keywords(name, keywords):
                tags.add(tag_info["id"])

    # 2. 处理自动规则
    for rule in config.get("auto_rules", []):
        # 前缀匹配
        if "prefix" in rule:
            if name.startswith(rule["prefix"]):
                tags.update(rule["tags"])

        # 后缀匹配
        if "suffix" in rule:
            if name.endswith(rule["suffix"]):
                tags.update(rule["tags"])

        # 名称模式匹配
        if "name_pattern" in rule:
            pattern = rule["name_pattern"].replace("*", ".*")
            if re.match(pattern, name):
                tags.update(rule["tags"])

    # 3. 处理尺寸规则
    max_dim = get_max_dim(asset)
    for category in config.get("categories", []):
        if category.get("id") == "size":
            for rule in category.get("rules", []):
                condition = rule.get("condition", "")
                try:
                    if eval(condition):
                        tags.add(rule["id"])
                except:
                    pass

    # 4. 添加类型标签
    asset_type = asset.get("type", asset.get("class", ""))
    if asset_type:
        tags.add(asset_type.lower())

    return sorted(list(tags))

def generate_tagged_assets():
    """生成带标签的资产清单"""
    print("加载配置...")
    config = load_config()

    print("加载资产...")
    assets = load_assets()

    print(f"处理 {len(assets)} 个资产...")

    tagged_assets = []
    tag_stats = {}

    for asset in assets:
        tags = auto_tag_asset(asset, config)

        tagged_asset = {
            "name": asset.get("name"),
            "path": asset.get("path"),
            "type": asset.get("type", asset.get("class")),
            "tags": tags,
            "dimensions": asset.get("dimensions")
        }

        tagged_assets.append(tagged_asset)

        # 统计标签
        for tag in tags:
            tag_stats[tag] = tag_stats.get(tag, 0) + 1

    # 按标签索引
    tag_index = {}
    for asset in tagged_assets:
        for tag in asset["tags"]:
            if tag not in tag_index:
                tag_index[tag] = []
            tag_index[tag].append(asset["name"])

    # 输出结果
    output = {
        "generated_at": "2026-03-22",
        "total_assets": len(tagged_assets),
        "tag_statistics": dict(sorted(tag_stats.items(), key=lambda x: x[1], reverse=True)),
        "tag_index": tag_index,
        "assets": tagged_assets
    }

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\n生成完成!")
    print(f"总资产: {len(tagged_assets)}")
    print(f"标签数: {len(tag_stats)}")
    print(f"\n热门标签:")
    for tag, count in sorted(tag_stats.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {tag}: {count}")

    print(f"\n保存到: {OUTPUT_FILE}")

if __name__ == "__main__":
    generate_tagged_assets()