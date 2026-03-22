#!/usr/bin/env python3
"""
资产标签查询工具
按标签查找和筛选资产
"""

import json
import os
import argparse
from typing import List, Dict, Set

BASE = "/Users/dehuaibao/Documents/Unreal Projects/POLYGONCityPack 5.6/Docs/开发文档/knowledge_base/assets"
TAGS_FILE = os.path.join(BASE, "asset_tags.json")

class AssetTagQuery:
    def __init__(self):
        with open(TAGS_FILE, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
        self.assets = self.data['assets']
        self.tag_index = self.data['tag_index']
        self.tag_stats = self.data['tag_statistics']

    def list_tags(self):
        """列出所有标签"""
        print("=== 所有标签 ===")
        for tag, count in sorted(self.tag_stats.items(), key=lambda x: x[1], reverse=True):
            print(f"  {tag}: {count}")

    def find_by_tag(self, tag: str) -> List[Dict]:
        """按单个标签查找"""
        tag = tag.lower()
        if tag not in self.tag_index:
            print(f"标签 '{tag}' 不存在")
            return []

        asset_names = set(self.tag_index[tag])
        return [a for a in self.assets if a['name'] in asset_names]

    def find_by_tags(self, tags: List[str], mode: str = 'and') -> List[Dict]:
        """按多个标签查找

        Args:
            tags: 标签列表
            mode: 'and' 或 'or'，默认 'and'
        """
        tags = [t.lower() for t in tags]

        if mode == 'or':
            # 任一标签匹配
            matched_names = set()
            for tag in tags:
                if tag in self.tag_index:
                    matched_names.update(self.tag_index[tag])
        else:
            # 所有标签都必须匹配
            matched_names = None
            for tag in tags:
                if tag not in self.tag_index:
                    return []
                if matched_names is None:
                    matched_names = set(self.tag_index[tag])
                else:
                    matched_names &= set(self.tag_index[tag])

        if not matched_names:
            return []

        return [a for a in self.assets if a['name'] in matched_names]

    def find_by_size(self, size: str) -> List[Dict]:
        """按尺寸查找"""
        return self.find_by_tag(size)

    def find_by_type(self, asset_type: str) -> List[Dict]:
        """按类型查找"""
        return [a for a in self.assets if a.get('type', '').lower() == asset_type.lower()]

    def search(self, keyword: str) -> List[Dict]:
        """按名称关键词搜索"""
        keyword = keyword.lower()
        return [a for a in self.assets if keyword in a['name'].lower()]

    def get_asset_tags(self, asset_name: str) -> List[str]:
        """获取指定资产的所有标签"""
        for asset in self.assets:
            if asset['name'] == asset_name:
                return asset.get('tags', [])
        return []

    def stats(self):
        """显示统计信息"""
        print(f"总资产: {self.data['total_assets']}")
        print(f"标签数: {len(self.tag_stats)}")
        print("\n标签分布:")
        for tag, count in sorted(self.tag_stats.items(), key=lambda x: x[1], reverse=True)[:15]:
            print(f"  {tag}: {count}")


def main():
    parser = argparse.ArgumentParser(description='资产标签查询工具')
    parser.add_argument('command', choices=['tags', 'find', 'search', 'stats', 'info'],
                        help='命令: tags=列出标签, find=按标签查找, search=搜索名称, stats=统计, info=资产详情')
    parser.add_argument('args', nargs='*', help='命令参数')
    parser.add_argument('--or', dest='or_mode', action='store_true', help='OR模式 (默认AND)')

    args = parser.parse_args()
    query = AssetTagQuery()

    if args.command == 'tags':
        query.list_tags()

    elif args.command == 'find':
        if not args.args:
            print("用法: python tag_query.py find <tag1> [tag2] ...")
            return

        mode = 'or' if args.or_mode else 'and'
        results = query.find_by_tags(args.args, mode)

        print(f"找到 {len(results)} 个资产 (模式: {mode})")
        for asset in results[:20]:
            tags_str = ', '.join(asset['tags'][:5])
            print(f"  {asset['name']}: [{tags_str}]")

        if len(results) > 20:
            print(f"  ... 还有 {len(results) - 20} 个")

    elif args.command == 'search':
        if not args.args:
            print("用法: python tag_query.py search <keyword>")
            return

        results = query.search(args.args[0])
        print(f"找到 {len(results)} 个资产")
        for asset in results[:20]:
            print(f"  {asset['name']}: {asset['tags'][:5]}")

    elif args.command == 'stats':
        query.stats()

    elif args.command == 'info':
        if not args.args:
            print("用法: python tag_query.py info <asset_name>")
            return

        asset_name = args.args[0]
        tags = query.get_asset_tags(asset_name)
        if tags:
            print(f"{asset_name} 的标签: {tags}")
        else:
            print(f"未找到资产: {asset_name}")


if __name__ == "__main__":
    main()