import json
import os
import sys
import zipfile
import tempfile
import shutil
from glob import glob

def main():
    # 文件命名规则
    save_prefix = "save_"
    updates_file = "updates.json"
    log_file = "log.txt"

    # 获取所有 ZIP 文件
    zip_files = glob("*.zip")
    if not zip_files:
        print("错误：未找到任何 .zip 文件", file=sys.stderr)
        sys.exit(1)

    print(f"发现 {len(zip_files)} 个 ZIP 文件：{', '.join(zip_files)}")

    # 全局数据
    all_updates = []          # 用于合并到 updates.json
    all_new_conversations = [] # 用于找出最新对话
    update_details = {}       # 记录每个 ZIP 的处理详情 {zip_name: (phone_last4, added, modified)}

    # 创建临时目录
    temp_dir = tempfile.mkdtemp()
    try:
        for zip_file in zip_files:
            print(f"\n处理 ZIP 文件：{zip_file}")
            try:
                with zipfile.ZipFile(zip_file, 'r') as zf:
                    zf.extractall(temp_dir)
            except Exception as e:
                print(f"  解压失败：{e}", file=sys.stderr)
                continue

            # 检查必需文件
            user_path = os.path.join(temp_dir, "user.json")
            conv_path = os.path.join(temp_dir, "conversations.json")
            if not os.path.exists(user_path) or not os.path.exists(conv_path):
                print(f"  缺少 user.json 或 conversations.json，跳过", file=sys.stderr)
                shutil.rmtree(temp_dir, ignore_errors=True)
                os.makedirs(temp_dir, exist_ok=True)
                continue

            # 读取用户信息，获取手机号后四位
            try:
                with open(user_path, 'r', encoding='utf-8') as f:
                    user_data = json.load(f)
                mobile = user_data.get("mobile", {})
                mobile_number = mobile.get("mobile_number")
                if not mobile_number:
                    print(f"  user.json 中未找到 mobile_number，跳过", file=sys.stderr)
                    continue
                phone_last4 = mobile_number[-4:]
                print(f"  手机号后四位：{phone_last4}")
            except Exception as e:
                print(f"  读取 user.json 失败：{e}，跳过", file=sys.stderr)
                continue

            # 读取新对话数据
            try:
                with open(conv_path, 'r', encoding='utf-8') as f:
                    new_data = json.load(f)
                all_new_conversations.extend(new_data)
            except Exception as e:
                print(f"  读取 conversations.json 失败：{e}，跳过", file=sys.stderr)
                continue

            # 确定旧文件路径
            old_file = f"{save_prefix}{phone_last4}.json"
            if not os.path.exists(old_file):
                # 旧文件不存在：直接写入新数据，所有对话视为新增
                with open(old_file, 'w', encoding='utf-8') as f:
                    json.dump(new_data, f, ensure_ascii=False, separators=(',', ':'))
                print(f"  创建新备份文件 {old_file}，共 {len(new_data)} 条对话")
                added = new_data[:]      # 全部新增
                modified = []
                updates = added + modified
                all_updates.extend(updates)
                update_details[zip_file] = (phone_last4, added, modified)
                continue

            # 旧文件存在：比较并合并
            try:
                with open(old_file, 'r', encoding='utf-8') as f:
                    old_data = json.load(f)
            except Exception as e:
                print(f"  读取旧文件 {old_file} 失败：{e}，跳过", file=sys.stderr)
                continue

            # 建立旧数据 id 索引
            old_map = {item['id']: item for item in old_data}

            added = []
            modified = []
            for item in new_data:
                item_id = item['id']
                if item_id not in old_map:
                    added.append(item)
                else:
                    old_item = old_map[item_id]
                    if old_item.get('title') != item.get('title') or old_item.get('updated_at') != item.get('updated_at'):
                        modified.append(item)

            updates = added + modified
            all_updates.extend(updates)

            # 合并新旧数据（新数据覆盖旧数据，保留旧数据中独有的）
            merged_map = old_map.copy()
            for item in new_data:
                merged_map[item['id']] = item

            # 写回旧文件
            with open(old_file, 'w', encoding='utf-8') as f:
                json.dump(list(merged_map.values()), f, ensure_ascii=False, separators=(',', ':'))
            print(f"  更新备份文件 {old_file}，新增 {len(added)} 条，修改 {len(modified)} 条")

            update_details[zip_file] = (phone_last4, added, modified)

    finally:
        # 清理临时目录
        shutil.rmtree(temp_dir, ignore_errors=True)

    # 更新 updates.json
    updates_data = []
    if os.path.exists(updates_file):
        try:
            with open(updates_file, 'r', encoding='utf-8') as f:
                updates_data = json.load(f)
        except json.JSONDecodeError:
            print(f"updates.json 解析错误，将重新创建", file=sys.stderr)
            updates_data = []
    else:
        print("updates.json 不存在，将创建新文件")

    # 按 id 合并
    updates_map = {item['id']: item for item in updates_data}
    for item in all_updates:
        updates_map[item['id']] = item

    with open(updates_file, 'w', encoding='utf-8') as f:
        json.dump(list(updates_map.values()), f, ensure_ascii=False, separators=(',', ':'))
    print(f"\n已更新 {updates_file}，共合并 {len(all_updates)} 条新增/修改对话")

    # 生成 log.txt
    log_lines = []
    for zip_file, (phone_last4, added, modified) in update_details.items():
        log_lines.append(f"[ZIP 文件] {zip_file}")
        log_lines.append(f"  [手机号后四位] {phone_last4}")
        log_lines.append(f"  [新增对话] 数量：{len(added)}")
        for item in added:
            log_lines.append(f"    - {item['title']}")
        log_lines.append(f"  [修改对话] 数量：{len(modified)}")
        for item in modified:
            log_lines.append(f"    - {item['title']}")
        log_lines.append("")  # 空行分隔

    # 找出最新对话（在所有新对话中）
    if all_new_conversations:
        newest = max(all_new_conversations, key=lambda x: x['updated_at'])
        date_str = newest['updated_at'][:10]
        title = newest['title']
        # 尝试找到该对话所属的 ZIP 文件
        src_zip = "未知"
        for zip_file, (_, added, modified) in update_details.items():
            if any(item['id'] == newest['id'] for item in added + modified):
                src_zip = zip_file
                break
        log_lines.append(f"[最新对话] 来自 {src_zip}")
        log_lines.append(f"  [日期] {date_str}")
        log_lines.append(f"  [标题] {title}")
    else:
        log_lines.append("[最新对话] 无有效对话数据")

    if not all_updates:
        log_lines.append("[备注] 无新增或修改的对话。")

    with open(log_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(log_lines))
    print(f"\n已生成 {log_file}")

if __name__ == "__main__":
    main()