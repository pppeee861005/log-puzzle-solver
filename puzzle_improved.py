"""
Python x AI Agent - 謎團解題
正則表達式、檔案、網路、命令列參數

【專案】日誌謎團
問題：從 Apache 日誌中找出謎底網址（puzzle urls），下載圖像。

謎底網址組合方式：
  - 擷取 GET 與 HTTP 之間的網址路徑
  - 擷取日誌檔名中 '_' 後的字串，即為網域名稱
  - URL = 'http://' + 網域名稱 + 網址路徑

輸入：
  1) Apache 日誌檔案路徑
  2) 資料夾名稱（選項）：存放下載的圖像碎片、謎底圖片

輸出：
  Part A) 印出解謎所需網址，一行一個，依圖形檔名字母排序
  Part B) 網頁 index.html 呈現謎底圖片
"""

import os
import re
import sys
import urllib.request
from typing import List
from PIL import Image


def get_urls(filename: str) -> List[str]:
    """
    解析 Apache 日誌並回傳「已排序」的完整拼圖圖片網址清單。
    
    Parameters:
        filename: Apache 日誌檔案路徑
    
    Returns:
        排序後的完整 URL 清單
    
    邏輯：
      - 網域(domain)：從日誌檔名推導（例如 animal_code.google.com -> code.google.com）
      - 過濾規則：只取含 /puzzle/ 且以 .jpg 結尾的請求
      - 排序規則：
        * 若檔名樣式為 *-*-*.jpg（如 p-xxxx-yyyy.jpg），以第二段 yyyy 當排序鍵
        * 否則以 URL 的字典序排序
    """
    # 1. 從日誌檔名提取網域
    host = os.path.basename(filename)
    
    # 某些日誌命名為 'animal_code.google.com' -> 應擷取 'code.google.com'
    if '_' in host:
        host = host.split('_')[-1]
    
    # 2. 讀取日誌檔案
    try:
        with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
    except FileNotFoundError:
        print(f"錯誤：找不到日誌檔案 {filename}")
        sys.exit(1)
    except Exception as e:
        print(f"錯誤：讀取日誌檔案失敗 - {e}")
        sys.exit(1)
    
    # 3. 使用正則表達式提取 puzzle 圖片路徑
    paths = re.findall(r'GET\s+(\S*/puzzle/\S+?\.jpg)\s+HTTP', text)
    
    if not paths:
        print(f"警告：日誌中未找到 puzzle 圖片", file=sys.stderr)
    
    # 4. 去重：日誌中同一張圖可能出現多次
    urls = {f'http://{host}{p}' for p in paths}
    
    # 5. 定義排序鍵
    def sort_key(url: str) -> str:
        """
        提取排序鍵。優先取檔名中第二段（-xxxx-yyyy.jpg 的 yyyy），
        否則用整個 URL 字典序。
        """
        match = re.search(r'-([\w]+)-([\w]+)\.jpg', url)
        if match:
            return match.group(2)  # 取第二段（place 資料集用）
        return url  # 預設用整個 URL（animal 資料集用）
    
    return sorted(urls, key=sort_key)


def stitch_puzzle(dest_dir: str, num_images: int) -> str:
    """
    拼接下載的圖片碎片成完整拼圖。

    Parameters:
        dest_dir: 存放圖片的資料夾
        num_images: 圖片數量

    Returns:
        拼接後的完整圖像檔名

    邏輯：
      - 支援水平拼接（寬度 = 每張寬度 × 數量）
      - 支援垂直拼接（高度 = 每張高度 × 數量）
      - 自動偵測拼接方向
    """
    if num_images == 0:
        return None

    try:
        # 加載所有圖片
        images = []
        for i in range(num_images):
            img_path = os.path.join(dest_dir, f'img{i}.jpg')
            if os.path.exists(img_path):
                images.append(Image.open(img_path))

        if not images:
            print("警告：無法加載任何圖片進行拼接", file=sys.stderr)
            return None

        # 判斷拼接方向（根據圖片尺寸）
        first_img = images[0]
        width, height = first_img.size

        # 如果寬度 << 高度，則進行水平拼接；否則垂直拼接
        if width < height:
            # 水平拼接
            total_width = width * len(images)
            total_height = height
            puzzle = Image.new('RGB', (total_width, total_height))
            x_offset = 0
            for img in images:
                puzzle.paste(img, (x_offset, 0))
                x_offset += img.width
            print(f"  水平拼接：{total_width} × {total_height}")
        else:
            # 垂直拼接
            total_width = width
            total_height = height * len(images)
            puzzle = Image.new('RGB', (total_width, total_height))
            y_offset = 0
            for img in images:
                puzzle.paste(img, (0, y_offset))
                y_offset += img.height
            print(f"  垂直拼接：{total_width} × {total_height}")

        # 保存拼接後的圖像
        output_path = os.path.join(dest_dir, 'puzzle_complete.jpg')
        puzzle.save(output_path)
        return 'puzzle_complete.jpg'

    except Exception as e:
        print(f"✗ 拼接失敗 - {e}", file=sys.stderr)
        return None


def download_pics(pic_urls: List[str], dest_dir: str) -> None:
    """
    下載圖片到指定資料夾並產生 index.html。
    
    Parameters:
        pic_urls: 已排序的圖片 URL 清單
        dest_dir: 存放圖片的目標資料夾
    
    功能：
      - 下載命名：img0, img1, ...，順序為拼接順序
      - User-Agent：指定 'puzzle-useragent' 以避免伺服器拒絕
      - index.html：以 <img> 順序引入圖片，開啟即可看到完整拼圖
    """
    # 1. 建立目標資料夾
    try:
        os.makedirs(dest_dir, exist_ok=True)
    except Exception as e:
        print(f"錯誤：無法建立資料夾 {dest_dir} - {e}")
        sys.exit(1)
    
    # 2. 下載圖片
    local_names = []
    for i, url in enumerate(pic_urls):
        local_path = os.path.join(dest_dir, f'img{i}')
        
        try:
            # 指定 User-Agent 以避免被伺服器拒絕
            req = urllib.request.Request(
                url, 
                headers={'User-Agent': 'puzzle-useragent'}
            )
            
            with urllib.request.urlopen(req, timeout=10) as resp:
                with open(local_path, 'wb') as out:
                    out.write(resp.read())
            
            local_names.append(os.path.basename(local_path))
            print(f"✓ 已下載 [{i+1}/{len(pic_urls)}] {url}")
            
        except urllib.error.HTTPError as e:
            print(f"✗ HTTP 錯誤 [{i}] {url} - {e.code}", file=sys.stderr)
        except urllib.error.URLError as e:
            print(f"✗ URL 錯誤 [{i}] {url} - {e.reason}", file=sys.stderr)
        except Exception as e:
            print(f"✗ 下載失敗 [{i}] {url} - {e}", file=sys.stderr)
    
    if not local_names:
        print("警告：無任何圖片成功下載", file=sys.stderr)
        return

    # 3. 拼接圖片碎片
    print("\n🧩 正在拼接圖片...")
    puzzle_img = stitch_puzzle(dest_dir, len(local_names))

    # 4. 生成 index.html
    index_path = os.path.join(dest_dir, 'index.html')
    try:
        with open(index_path, 'w', encoding='utf-8') as idx:
            idx.write('<!DOCTYPE html>\n')
            idx.write('<html>\n<head>\n')
            idx.write('  <meta charset="utf-8">\n')
            idx.write('  <title>謎團拼圖</title>\n')
            idx.write('  <style>body { margin: 0; padding: 0; }</style>\n')
            idx.write('</head>\n<body>\n')

            # 如果拼接成功，顯示完整拼圖；否則顯示所有小圖片
            if puzzle_img:
                idx.write(f'  <img src="{puzzle_img}" style="display:block; width:auto; height:auto;">\n')
            else:
                for name in local_names:
                    idx.write(f'  <img src="{name}" style="display:block; width:auto; height:auto;">\n')

            idx.write('</body>\n</html>\n')

        print(f"✓ 已生成 {index_path}")
    except Exception as e:
        print(f"✗ 生成 index.html 失敗 - {e}", file=sys.stderr)


def main():
    """
    主函式：解析命令列引數並執行謎團解題流程。
    
    用法：
        python puzzle.py 日誌檔
        python puzzle.py --todir 資料夾 日誌檔
    """
    args = sys.argv[1:]
    
    if not args:
        print('用法: python puzzle.py [--todir 資料夾] 日誌檔')
        print('範例:')
        print('  python puzzle.py animal_code.google.com')
        print('  python puzzle.py --todir output/ place_code.google.com')
        sys.exit(1)
    
    # 解析 --todir 選項
    todir = ''
    if args[0] == '--todir':
        if len(args) < 3:
            print('錯誤：--todir 需要指定資料夾和日誌檔案')
            sys.exit(1)
        todir = args[1]
        del args[0:2]
    
    # 取得日誌檔案路徑
    logfile = args[0]
    
    # 解析日誌並取得 URL
    print(f"📖 正在解析日誌檔案：{logfile}")
    pic_urls = get_urls(logfile)
    
    print(f"✓ 找到 {len(pic_urls)} 張謎圖\n")
    
    # 如果指定了目標資料夾，下載圖片；否則只印出 URL
    if todir:
        print(f"📥 正在下載圖片到 {todir}/...\n")
        download_pics(pic_urls, todir)
    else:
        print("📋 謎圖 URL 清單（按順序）：\n")
        for i, url in enumerate(pic_urls, 1):
            print(f"{i:3d}. {url}")


if __name__ == '__main__':
    main()
