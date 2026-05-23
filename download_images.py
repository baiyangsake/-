# -*- coding: utf-8 -*-
"""
行者无疆实践团 — 图片下载工具
运行此脚本会将所有 picsum.photos 网络图片下载到本地 images/ 文件夹，
并自动更新所有 HTML 文件中的引用路径。

使用方法：
  双击运行 或 在终端执行: python download_images.py
"""

import os, re, urllib.request, time

BASE = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE, 'images')
MAPPING_FILE = os.path.join(BASE, 'image_mapping.txt')

# 所有需要下载的图片URL（从各HTML文件中提取的去重结果）
URLS = [
    # index.html - 实践卡片
    "https://picsum.photos/seed/wn/800/500",
    "https://picsum.photos/seed/jdz/800/500",
    "https://picsum.photos/seed/wz/800/500",
    "https://picsum.photos/seed/qd/800/500",
    # index.html - 成果展示
    "https://picsum.photos/seed/h1/600/450",
    "https://picsum.photos/seed/h2/600/450",
    "https://picsum.photos/seed/h3/600/450",
    "https://picsum.photos/seed/h4/600/450",
    "https://picsum.photos/seed/h5/600/450",
    "https://picsum.photos/seed/h6/600/450",
    # index.html - 新闻
    "https://picsum.photos/seed/n1/600/400",
    "https://picsum.photos/seed/n2/600/400",
    "https://picsum.photos/seed/n3/600/400",
    # index.html - 公众号
    "https://picsum.photos/seed/w1/600/400",
    "https://picsum.photos/seed/w2/600/400",
    "https://picsum.photos/seed/w3/600/400",
    # practice.html - 实践卡片
    "https://picsum.photos/seed/wannan/800/500",
    "https://picsum.photos/seed/jingdezhen/800/500",
    "https://picsum.photos/seed/wuzhen/800/500",
    "https://picsum.photos/seed/qingdao/800/500",
    # practice.html - 更多目的地
    "https://picsum.photos/seed/suzhou/600/400",
    "https://picsum.photos/seed/luoyang/600/400",
    "https://picsum.photos/seed/chengdu/600/400",
    # results.html - 成果展示
    "https://picsum.photos/seed/heritage1/600/450",
    "https://picsum.photos/seed/heritage2/600/450",
    "https://picsum.photos/seed/heritage3/600/450",
    "https://picsum.photos/seed/heritage4/600/450",
    "https://picsum.photos/seed/heritage5/600/450",
    "https://picsum.photos/seed/heritage6/600/450",
    # heritage.html - 更多非遗
    "https://picsum.photos/seed/papercut/600/400",
    "https://picsum.photos/seed/lacquer/600/400",
    "https://picsum.photos/seed/nuo/600/400",
    # wannan.html - 每日记录
    "https://picsum.photos/seed/wannan-banner/1600/600",
    "https://picsum.photos/seed/xuan1/600/400",
    "https://picsum.photos/seed/xuan2/600/400",
    "https://picsum.photos/seed/yan1/800/400",
    "https://picsum.photos/seed/huizhou1/600/400",
    "https://picsum.photos/seed/huizhou2/600/400",
    # jingdezhen.html - 每日记录
    "https://picsum.photos/seed/jdz-banner/1600/600",
    "https://picsum.photos/seed/jdz1/600/400",
    "https://picsum.photos/seed/jdz2/600/400",
    "https://picsum.photos/seed/jdz3/800/400",
    # wuzhen.html - 每日记录
    "https://picsum.photos/seed/wuzhen-banner/1600/600",
    "https://picsum.photos/seed/lan1/600/400",
    "https://picsum.photos/seed/lan2/600/400",
    "https://picsum.photos/seed/wuzhen2/800/400",
    # qingdao.html - 每日记录
    "https://picsum.photos/seed/qd-banner/1600/600",
    "https://picsum.photos/seed/papercut1/600/400",
    "https://picsum.photos/seed/papercut2/600/400",
    "https://picsum.photos/seed/qd-sea/800/400",
    # wechat.json - 公众号封面
    "https://picsum.photos/seed/wechat1/600/400",
    "https://picsum.photos/seed/wechat2/600/400",
    "https://picsum.photos/seed/wechat3/600/400",
    # team.html - 发展历程
    "https://picsum.photos/seed/tl1/240/160",
    "https://picsum.photos/seed/tl2/240/160",
    "https://picsum.photos/seed/tl3/240/160",
    "https://picsum.photos/seed/tl4/240/160",
    "https://picsum.photos/seed/tl5/240/160",
    "https://picsum.photos/seed/tl6/240/160",
    # practice.html - 更多目的地（新增）
    "https://picsum.photos/seed/suzhou/600/400",
    "https://picsum.photos/seed/luoyang/600/400",
    "https://picsum.photos/seed/chengdu/600/400",
    # heritage.html - 更多非遗项目（新增）
    "https://picsum.photos/seed/papercut/600/400",
    "https://picsum.photos/seed/lacquer/600/400",
    "https://picsum.photos/seed/nuo/600/400",
]

def url_to_filename(url):
    """将URL转换为本地文件名"""
    # 提取 seed 名称作为文件名
    m = re.search(r'seed/([^/]+)', url)
    seed = m.group(1) if m else 'img'
    # 提取尺寸
    dim = url.split('/')[-2] + 'x' + url.split('/')[-1]
    # 文件扩展名
    ext = '.jpg'
    return f"{seed}_{dim}{ext}"

def download(url, dest):
    """下载单张图片"""
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        req = urllib.request.Request(url, headers=headers)
        data = urllib.request.urlopen(req, timeout=30).read()
        with open(dest, 'wb') as f:
            f.write(data)
        return True
    except Exception as e:
        print(f"  [失败] {url} -> {e}")
        return False

def update_html_files(mapping):
    """更新所有HTML文件中的图片引用"""
    html_dir = BASE
    count = 0
    for fname in os.listdir(html_dir):
        if not fname.endswith('.html'): continue
        fpath = os.path.join(html_dir, fname)
        with open(fpath, 'r', encoding='utf-8') as f:
            content = f.read()
        original = content
        for old_url, new_path in mapping.items():
            content = content.replace(old_url, new_path)
        if content != original:
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1
            print(f"  已更新: {fname}")
    return count

def main():
    print("=" * 50)
    print("  行者无疆实践团 — 图片下载工具")
    print("=" * 50)

    # 创建 images 目录
    os.makedirs(IMG_DIR, exist_ok=True)
    print(f"\n图片将保存到: {IMG_DIR}\n")

    # 去重
    unique_urls = list(dict.fromkeys(URLS))
    print(f"共发现 {len(unique_urls)} 张图片需要下载\n")

    # 构建映射
    url_mapping = {}
    mapping_lines = []

    success = 0
    fail = 0

    for i, url in enumerate(unique_urls, 1):
        fname = url_to_filename(url)
        dest = os.path.join(IMG_DIR, fname)
        local_path = f"images/{fname}"

        if os.path.exists(dest) and os.path.getsize(dest) > 0:
            print(f"[{i}/{len(unique_urls)}] 已存在: {fname}")
            url_mapping[url] = local_path
            success += 1
        else:
            print(f"[{i}/{len(unique_urls)}] 下载: {fname}", end=' ... ')
            if download(url, dest):
                print("OK")
                url_mapping[url] = local_path
                success += 1
            else:
                print("")
                fail += 1
            time.sleep(0.3)  # 避免请求过快

    # 保存映射文件
    with open(MAPPING_FILE, 'w', encoding='utf-8') as f:
        for old_url, new_path in url_mapping.items():
            f.write(f"{old_url} -> {new_path}\n")

    print(f"\n下载完成: 成功 {success}, 失败 {fail}")

    # 更新HTML文件
    if url_mapping:
        print("\n正在更新HTML文件中的图片引用...")
        updated = update_html_files(url_mapping)
        print(f"共更新 {updated} 个HTML文件")

    print("\n" + "=" * 50)
    print("  全部完成！请刷新浏览器查看效果")
    print("=" * 50)

if __name__ == '__main__':
    main()
