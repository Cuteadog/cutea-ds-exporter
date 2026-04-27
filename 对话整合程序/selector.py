import json
import glob
import tkinter as tk
from tkinter import ttk, messagebox

def load_all_conversations():
    """
    扫描所有 .json 文件，按 id 去重（保留 updated_at 最新），并生成显示标题（同名标题附加 id 后缀）
    返回去重后的对话列表（每个对话包含原始字段 + 'display_title'）
    """
    all_conversations = []          # 原始所有对话
    file_stats = []                  # 记录每个文件的原始对话数

    for filepath in glob.glob("*.json"):
        file_conv_count = 0
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict) and 'id' in item and 'title' in item:
                            if 'updated_at' not in item:
                                item['updated_at'] = '1970-01-01T00:00:00+08:00'
                            all_conversations.append(item)
                            file_conv_count += 1
                elif isinstance(data, dict) and 'id' in data and 'title' in data:
                    if 'updated_at' not in data:
                        data['updated_at'] = '1970-01-01T00:00:00+08:00'
                    all_conversations.append(data)
                    file_conv_count += 1
            file_stats.append((filepath, file_conv_count))
        except Exception as e:
            print(f"跳过文件 {filepath}，原因：{e}")

    # 按 id 去重，保留 updated_at 最新的
    id_to_latest = {}
    for conv in all_conversations:
        cid = conv['id']
        updated = conv['updated_at']
        if cid not in id_to_latest or updated > id_to_latest[cid]['updated_at']:
            id_to_latest[cid] = conv

    total_original = len(all_conversations)
    total_unique = len(id_to_latest)
    duplicates_by_id = total_original - total_unique

    # 获取去重后的列表
    unique_convs = list(id_to_latest.values())

    # 按 updated_at 降序排序（最新的在前）
    unique_convs.sort(key=lambda x: x['updated_at'], reverse=True)

    # 处理标题重复：为每个对话生成 display_title
    title_counts = {}
    for conv in unique_convs:
        title_counts[conv['title']] = title_counts.get(conv['title'], 0) + 1

    def make_suffix(conv):
        cid = conv['id']
        suffix = cid[-4:] if len(cid) > 4 else cid
        suffix = suffix[:10]   # 限制长度
        return suffix

    for conv in unique_convs:
        if title_counts[conv['title']] == 1:
            conv['display_title'] = conv['title']
        else:
            suffix = make_suffix(conv)
            conv['display_title'] = f"{conv['title']} ({suffix})"

    # 控制台输出统计信息
    print("扫描到的对话文件：")
    for fpath, count in file_stats:
        print(f"  {fpath}: {count} 个对话")
    print(f"总计找到 {total_original} 个对话，其中相同 id 的重复数量: {duplicates_by_id}，去重后剩余 {total_unique} 个对话。")
    print(f"标题重复（不同 id）的对话数量: {sum(1 for c in title_counts.values() if c>1)} 组")
    print("\n注意事项：")
    print("  - 相同 id 的对话只保留 updated_at 最新的一个。")
    print("  - 不同 id 但标题相同的对话，在显示时会在标题后添加 id 后四位（或完整短 id）作为后缀，以作区分。")
    print("  - 对话按更新时间降序排列（最新的在上）。")
    print("  - 退出程序时，剩余未输出的对话将自动保存到 remain.json。\n")

    return unique_convs


class App:
    def __init__(self, root, conversations):
        self.root = root
        self.root.title("对话选择器")
        self.root.geometry("600x450")
        self.conversations = conversations          # 已去重、排序、添加 display_title 的对话
        self.id_to_var = {}
        self.filtered_ids = []
        self.output_counter = 1

        # 绑定窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        for conv in self.conversations:
            self.id_to_var[conv['id']] = tk.BooleanVar(value=False)

        # ---------- 顶部框架 ----------
        top_frame = ttk.Frame(root)
        top_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(top_frame, text="搜索:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(top_frame, textvariable=self.search_var)
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.search_entry.bind('<KeyRelease>', self.filter_changed)

        self.select_all_btn = ttk.Button(top_frame, text="全选当前", command=self.select_all_current)
        self.select_all_btn.pack(side=tk.LEFT, padx=2)

        self.deselect_all_btn = ttk.Button(top_frame, text="取消全选", command=self.deselect_all_current)
        self.deselect_all_btn.pack(side=tk.LEFT, padx=2)

        # ---------- 中间滚动区域 ----------
        self.canvas = tk.Canvas(root, borderwidth=0, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(root, orient=tk.VERTICAL, command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollable_frame = ttk.Frame(self.canvas)
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 鼠标滚轮绑定
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)      # Windows/macOS
        self.canvas.bind_all("<Button-4>", self._on_mousewheel)        # Linux 向上
        self.canvas.bind_all("<Button-5>", self._on_mousewheel)        # Linux 向下

        # ---------- 底部框架 ----------
        bottom_frame = ttk.Frame(root)
        bottom_frame.pack(fill=tk.X, padx=5, pady=5)

        # 左侧信息：剩余对话、已选对话
        left_info = ttk.Frame(bottom_frame)
        left_info.pack(side=tk.LEFT)

        self.remain_label = ttk.Label(left_info, text=f"剩余对话: {len(self.conversations)}")
        self.remain_label.pack(anchor='w')

        self.selected_label = ttk.Label(left_info, text="已选: 0")
        self.selected_label.pack(anchor='w', pady=(2,0))

        # 右侧按钮列
        right_frame = ttk.Frame(bottom_frame)
        right_frame.pack(side=tk.RIGHT)

        self.output_btn = ttk.Button(right_frame, text="输出选中", command=self.output_selected)
        self.output_btn.pack(pady=2)

        self.quit_btn = ttk.Button(right_frame, text="退出", command=self.on_closing)
        self.quit_btn.pack(pady=2)

        # 初始化显示
        self.filter_changed()
        self.update_selected_count()

    def _on_mousewheel(self, event):
        if event.num == 4:
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self.canvas.yview_scroll(1, "units")
        else:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def filter_changed(self, event=None):
        """根据搜索框内容过滤对话，刷新复选框"""
        search_text = self.search_var.get().lower()
        filtered = [conv for conv in self.conversations if search_text in conv['display_title'].lower()]
        self.filtered_ids = [conv['id'] for conv in filtered]
        self.refresh_display()

    def refresh_display(self):
        """清空滚动区域，重新生成当前过滤出的复选框"""
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        for idx, conv_id in enumerate(self.filtered_ids):
            conv = next(c for c in self.conversations if c['id'] == conv_id)
            var = self.id_to_var[conv_id]
            cb = ttk.Checkbutton(
                self.scrollable_frame,
                text=conv['display_title'],
                variable=var,
                command=self.update_selected_count
            )
            cb.grid(row=idx, column=0, sticky='w', padx=5, pady=2)

        self.remain_label.config(text=f"剩余对话: {len(self.conversations)}")
        self.update_selected_count()

    def update_selected_count(self):
        """计算当前所有勾选的对话数并更新标签"""
        selected = sum(1 for var in self.id_to_var.values() if var.get())
        self.selected_label.config(text=f"已选: {selected}")

    def select_all_current(self):
        """全选当前显示的对话"""
        for conv_id in self.filtered_ids:
            self.id_to_var[conv_id].set(True)
        self.update_selected_count()

    def deselect_all_current(self):
        """取消全选当前显示的对话"""
        for conv_id in self.filtered_ids:
            self.id_to_var[conv_id].set(False)
        self.update_selected_count()

    def output_selected(self):
        """输出所有被勾选的对话，并从列表中移除"""
        selected_ids = [cid for cid, var in self.id_to_var.items() if var.get()]
        if not selected_ids:
            messagebox.showinfo("提示", "没有选中任何对话")
            return

        # 构造输出数据：复制对话并移除 display_title 字段
        selected_data = []
        for conv in self.conversations:
            if conv['id'] in selected_ids:
                clean_conv = conv.copy()
                clean_conv.pop('display_title', None)
                selected_data.append(clean_conv)

        filename = f"integrate{self.output_counter:02d}.json"
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(selected_data, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("成功", f"已输出 {len(selected_data)} 个对话到 {filename}")
        except Exception as e:
            messagebox.showerror("错误", f"写入文件失败：{e}")
            return

        # 移除已输出的对话
        self.conversations = [c for c in self.conversations if c['id'] not in selected_ids]
        for cid in selected_ids:
            del self.id_to_var[cid]

        self.output_counter += 1
        self.search_var.set("")
        self.filter_changed()
        self.update_selected_count()

        if not self.conversations:
            messagebox.showinfo("完成", "所有对话已处理完毕")
            self.output_btn.config(state=tk.DISABLED)
            self.select_all_btn.config(state=tk.DISABLED)
            self.deselect_all_btn.config(state=tk.DISABLED)

    def save_remaining(self):
        """将剩余对话保存到 remain.json（移除 display_title 字段）"""
        if not self.conversations:
            return  # 无剩余对话，不保存文件

        clean_list = []
        for conv in self.conversations:
            clean_conv = conv.copy()
            clean_conv.pop('display_title', None)
            clean_list.append(clean_conv)

        try:
            with open("remain.json", 'w', encoding='utf-8') as f:
                json.dump(clean_list, f, ensure_ascii=False, indent=2)
            print(f"剩余 {len(clean_list)} 个对话已保存到 remain.json")
        except Exception as e:
            print(f"保存 remain.json 失败：{e}")

    def on_closing(self):
        """窗口关闭时的处理：保存剩余对话并退出"""
        self.save_remaining()
        self.root.destroy()


def main():
    root = tk.Tk()
    conversations = load_all_conversations()
    if not conversations:
        print("当前目录下没有找到任何有效的对话 JSON 文件。")
        return
    app = App(root, conversations)
    root.mainloop()


if __name__ == "__main__":
    main()