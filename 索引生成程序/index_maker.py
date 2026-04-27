import os
import re
import json
from datetime import datetime

# ==================== 用户可修改配置 ====================
ROOT_PATH = 'example'                       # 目标根目录 (单引号不能掉，反斜杠双写)
OUTPUT_DIR = '.'                                   # 输出 index.html 的目录
IGNORE_DIRS = ['ignoreMe']                 # 忽略的文件夹名称列表
IGNORE_FILES = ['index.html']              # 忽略的特定 HTML 文件名
# ==================================================

def parse_filename(filename):
    """
    解析 HTML 文件名，返回 (显示名称, 日期)
    规则：若文件名包含 '_YYYY-MM-DD.html'，则提取日期，并将下划线替换为空格后移除末尾日期部分；
          否则返回文件名（不含扩展名）和 '未知日期'。
    """
    match = re.search(r'_(\d{4}-\d{2}-\d{2})\.html$', filename)
    if match:
        date_str = match.group(1)
        name_without_ext = filename[:-5]               # 去掉 .html
        display_name = name_without_ext.replace('_', ' ')
        # 移除末尾可能多余的日期部分（带空格）
        if display_name.endswith(' ' + date_str):
            display_name = display_name[:-(len(date_str) + 1)]
        return display_name, date_str
    else:
        name_without_ext = os.path.splitext(filename)[0]
        return name_without_ext, "未知日期"


def scan_folder(current_path, rel_path, ignore_dirs, ignore_files):
    """
    递归扫描文件夹，返回节点列表。
    current_path : 当前绝对路径
    rel_path     : 相对于根目录的路径（已使用正斜杠）
    ignore_dirs  : 忽略的文件夹名称列表
    ignore_files : 忽略的 HTML 文件名列表
    每个节点为字典，包含 type、name、path 等信息。
    """
    items = []
    try:
        entries = os.listdir(current_path)
    except PermissionError:
        return items

    for entry in entries:
        full_entry = os.path.join(current_path, entry)
        # 构建相对路径（使用正斜杠，供 HTML 使用）
        rel_entry = (os.path.join(rel_path, entry) if rel_path else entry).replace(os.sep, '/')

        if os.path.isdir(full_entry):
            if entry in ignore_dirs:
                continue
            sub_items = scan_folder(full_entry, rel_entry, ignore_dirs, ignore_files)
            if sub_items:   # 只保留包含有效子项的文件夹
                folder_node = {
                    'type': 'folder',
                    'name': entry,
                    'path': rel_entry,
                    'children': sub_items
                }
                items.append(folder_node)

        elif os.path.isfile(full_entry) and entry.lower().endswith('.html'):
            if entry in ignore_files:          # 忽略指定的文件名
                continue
            display_name, date_str = parse_filename(entry)
            file_node = {
                'type': 'file',
                'name': entry,
                'path': rel_entry,
                'display': display_name,
                'date': date_str
            }
            items.append(file_node)

    return items


def build_tree(root, ignore_dirs, ignore_files):
    """从根目录开始构建树结构"""
    return scan_folder(root, '', ignore_dirs, ignore_files)


def add_urls_to_nodes(nodes, rel_root_to_output):
    """
    为所有文件节点添加 url 字段，该字段是相对于 index.html 的路径。
    rel_root_to_output : 从 output_dir 到 root_path 的相对路径（已处理为 '/...' 或 ''）
    """
    for node in nodes:
        if node['type'] == 'file':
            if rel_root_to_output:
                node['url'] = rel_root_to_output + '/' + node['path']
            else:
                node['url'] = node['path']
        elif node['type'] == 'folder':
            add_urls_to_nodes(node['children'], rel_root_to_output)


def extract_files(nodes):
    """从树节点中提取所有文件节点（扁平列表），返回列表包含 file, display, date 字段"""
    files = []
    for node in nodes:
        if node['type'] == 'file':
            files.append({
                'file': node['url'],
                'display': node['display'],
                'date': node['date']
            })
        elif node['type'] == 'folder':
            files.extend(extract_files(node['children']))
    return files


def render_tree_html(nodes, level=0):
    """
    递归生成树形 HTML。
    level 表示当前深度，用于决定顶层文件夹默认展开（expanded）。
    """
    html = ''
    for node in nodes:
        if node['type'] == 'folder':
            # 顶层文件夹默认展开，其他折叠
            expanded_class = ' expanded' if level == 0 else ''
            html += f'''
            <div class="folder-item" data-folder="{node['path']}">
                <div class="folder-header{expanded_class}">
                    <span class="folder-icon"><i class="fas fa-folder"></i></span>
                    <span class="folder-name">{node['name']}</span>
                    <span class="folder-toggle"><i class="fas fa-chevron-right"></i></span>
                </div>
                <div class="sub-items">
                    {render_tree_html(node['children'], level + 1)}
                </div>
            </div>
            '''
        else:   # 文件节点，沿用原对话样式，注意 data-file 使用 url 字段
            html += f'''
            <div class="conv-item" data-file="{node['url']}" data-title="{node['display']}" data-date="{node['date']}">
                <div class="conv-icon"><i class="fas fa-message"></i></div>
                <div class="conv-details">
                    <div class="conv-title" title="{node['display']}">{node['display']}</div>
                    <div class="conv-meta">
                        <span class="conv-date"><i class="far fa-calendar"></i> {node['date']}</span>
                    </div>
                </div>
            </div>
            '''
    return html


def generate_index_page_with_tree(root_path, output_dir, ignore_dirs, ignore_files):
    """生成带树形导航的 index.html"""
    # 计算从 output_dir 到 root_path 的相对路径
    rel_root_to_output = os.path.relpath(root_path, output_dir).replace(os.sep, '/')
    if rel_root_to_output == '.':
        rel_root_to_output = ''   # 两者相同，无需前缀

    # 构建树，并为所有文件添加 url 字段
    tree = build_tree(root_path, ignore_dirs, ignore_files)
    add_urls_to_nodes(tree, rel_root_to_output)

    # 提取所有文件列表（供 JavaScript 使用，如默认选中第一项）
    all_files = extract_files(tree)

    if not tree:
        tree_html = '<div class="empty-list">当前目录下没有对话文件</div>'
    else:
        tree_html = render_tree_html(tree)

    conversation_json = json.dumps(all_files, ensure_ascii=False)
    generation_time = datetime.now().strftime("%Y-%m-%d %H:%M")

    # HTML 模板（基于原脚本，已整合树形样式和 JavaScript）
    index_html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>DeepSeek 对话库 · 树形组织</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        /* ===== 全局重置 ===== */
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Segoe UI', 'Microsoft YaHei', system-ui, sans-serif;
        }}
        body {{
            background: #f0f2f5;
            height: 100vh;
            overflow: hidden;
        }}
        .main-layout {{
            display: flex;
            height: 100%;
            padding: 16px 20px 20px 20px;
            gap: 20px;
            background: #f0f2f5;
        }}
        /* 左侧边栏 */
        .sidebar {{
            width: 320px;
            background: white;
            border-radius: 20px;
            box-shadow: 0 8px 24px rgba(0,0,0,0.04);
            display: flex;
            flex-direction: column;
            border: 1px solid #eef2f6;
            overflow: hidden;
            flex-shrink: 0;
            transition: transform 0.3s ease;
        }}
        .sidebar-top {{
            padding: 18px 20px 10px 20px;
            border-bottom: 1px solid #edf1f7;
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        .logo-icon {{
            background: linear-gradient(135deg, #4f46e5, #7c3aed);
            width: 36px;
            height: 36px;
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 20px;
        }}
        .logo-text {{
            font-weight: 600;
            font-size: 18px;
            color: #1f2a3a;
        }}
        .sidebar-header {{
            padding: 12px 20px 8px 20px;
        }}
        .sidebar-header h2 {{
            font-size: 18px;
            font-weight: 600;
            color: #1e293b;
            display: flex;
            align-items: center;
            gap: 8px;
            flex-wrap: wrap;
        }}
        .sidebar-header h2 i {{
            color: #4f46e5;
            font-size: 20px;
        }}
        .conversation-count {{
            background: #e9edf4;
            color: #334155;
            font-size: 13px;
            padding: 2px 10px;
            border-radius: 30px;
            font-weight: 400;
            white-space: nowrap;
        }}
        .badge-header {{
            background: #e8ecf3;
            color: #2c3e50;
            padding: 4px 10px;
            border-radius: 30px;
            font-size: 13px;
            font-weight: 500;
            display: inline-flex;
            align-items: center;
            gap: 6px;
            white-space: nowrap;
        }}
        .conversation-list {{
            flex: 1;
            overflow-y: auto;
            padding: 8px 12px 12px 12px;
            scrollbar-width: thin;
            scrollbar-color: #cbd5e1 #f1f5f9;
        }}
        .conversation-list::-webkit-scrollbar {{
            width: 6px;
        }}
        .conversation-list::-webkit-scrollbar-track {{
            background: #f1f5f9;
        }}
        .conversation-list::-webkit-scrollbar-thumb {{
            background: #cbd5e1;
            border-radius: 8px;
        }}
        /* 文件夹项样式 */
        .folder-item {{
            margin-bottom: 4px;
        }}
        .folder-header {{
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 10px 12px;
            background: #ffffff;
            border-radius: 12px;
            cursor: pointer;
            transition: background 0.2s;
            border: 1px solid transparent;
        }}
        .folder-header:hover {{
            background: #f8fafd;
            border-color: #d9e2ef;
        }}
        .folder-header.expanded .folder-toggle i {{
            transform: rotate(90deg);
        }}
        .folder-icon {{
            width: 32px;
            height: 32px;
            background: #eef2f6;
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #f59e0b;
            font-size: 18px;
            flex-shrink: 0;
        }}
        .folder-name {{
            flex: 1;
            font-weight: 500;
            color: #1e293b;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}
        .folder-toggle {{
            color: #64748b;
            font-size: 14px;
            transition: transform 0.2s;
        }}
        .sub-items {{
            margin-left: 20px;
            border-left: 1px dashed #d9e2ef;
            padding-left: 8px;
            display: none;
        }}
        .folder-header.expanded + .sub-items {{
            display: block;
        }}
        /* 对话项样式（沿用原样式） */
        .conv-item {{
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 12px 14px;
            margin-bottom: 4px;
            background: #ffffff;
            border-radius: 14px;
            transition: all 0.2s ease;
            border: 1px solid transparent;
            cursor: pointer;
            position: relative;
        }}
        .conv-item:hover {{
            background: #f8fafd;
            border-color: #d9e2ef;
        }}
        .conv-item.active {{
            background: #f0f4fe;
            border-color: #a5c0fa;
            box-shadow: 0 4px 12px rgba(79, 70, 229, 0.08);
        }}
        .conv-item.active::before {{
            content: '';
            position: absolute;
            left: -4px;
            width: 4px;
            height: 70%;
            background: #4f46e5;
            border-radius: 0 4px 4px 0;
            top: 15%;
        }}
        .conv-icon {{
            width: 38px;
            height: 38px;
            background: linear-gradient(145deg, #eef2f6, #ffffff);
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #4f46e5;
            font-size: 18px;
            border: 1px solid #e2e8f0;
            flex-shrink: 0;
        }}
        .conv-details {{
            flex: 1;
            min-width: 0;
        }}
        .conv-title {{
            font-weight: 600;
            font-size: 14px;
            color: #1e293b;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            margin-bottom: 2px;
        }}
        .conv-meta {{
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 11px;
            color: #64748b;
        }}
        .conv-date {{
            background: #eef2f6;
            padding: 2px 6px;
            border-radius: 30px;
            display: inline-flex;
            align-items: center;
            gap: 4px;
        }}
        .sidebar-footer {{
            padding: 16px 20px;
            border-top: 1px solid #edf1f7;
            background: #ffffff;
            font-size: 13px;
            color: #64748b;
            text-align: center;
        }}
        /* 右侧主区域 */
        .main-content {{
            flex: 1;
            background: white;
            border-radius: 20px;
            box-shadow: 0 8px 24px rgba(0,0,0,0.03);
            border: 1px solid #eef2f6;
            display: flex;
            flex-direction: column;
            overflow: hidden;
            min-width: 0;
        }}
        .content-header {{
            padding: 16px 24px;
            border-bottom: 1px solid #edf1f7;
            background: rgba(255,255,255,0.6);
            backdrop-filter: blur(2px);
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-shrink: 0;
        }}
        .current-title {{
            display: flex;
            align-items: center;
            gap: 10px;
            font-weight: 500;
            color: #1e293b;
            font-size: 16px;
        }}
        .current-title i {{
            color: #4f46e5;
            font-size: 18px;
        }}
        .current-title span {{
            max-width: 400px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}
        .external-link {{
            color: #4f46e5;
            font-size: 14px;
            display: flex;
            align-items: center;
            gap: 6px;
            text-decoration: none;
            padding: 6px 14px;
            border-radius: 30px;
            background: #f0f4fe;
            transition: 0.2s;
        }}
        .external-link:hover {{
            background: #e0e7ff;
        }}
        .conversation-view {{
            flex: 1;
            background: #ffffff;
            position: relative;
            overflow: hidden;
        }}
        #conversation-frame {{
            width: 100%;
            height: 100%;
            border: none;
            display: block;
            background: white;
        }}
        .frame-placeholder {{
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            background: #fafcff;
            color: #64748b;
            gap: 16px;
            z-index: 5;
            transition: opacity 0.2s;
        }}
        .frame-placeholder.hidden {{
            opacity: 0;
            pointer-events: none;
            z-index: -1;
        }}
        .frame-placeholder.error {{
            background: #fff3f3;
        }}
        .empty-state, .empty-list {{
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            height: 100%;
            color: #94a3b8;
            gap: 16px;
            text-align: center;
        }}
        /* 移动端专属 */
        .menu-toggle {{
            display: none;
        }}
        .sidebar-overlay {{
            display: none;
        }}
        @media (max-width: 768px) {{
            body {{
                overflow: hidden;
            }}
            .main-layout {{
                padding: 0;
                position: relative;
                height: 100%;
            }}
            .sidebar {{
                position: fixed;
                top: 0;
                left: 0;
                width: 75vw;
                max-width: 300px;
                height: 100vh;
                border-radius: 0 20px 20px 0;
                z-index: 1000;
                transform: translateX(-100%);
                transition: transform 0.3s ease;
                box-shadow: 4px 0 20px rgba(0,0,0,0.1);
            }}
            .sidebar.show {{
                transform: translateX(0);
            }}
            .sidebar-overlay {{
                display: block;
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0,0,0,0.3);
                z-index: 999;
                opacity: 0;
                visibility: hidden;
                transition: opacity 0.3s ease;
            }}
            .sidebar-overlay.show {{
                opacity: 1;
                visibility: visible;
            }}
            .main-content {{
                width: 100%;
                height: 100%;
                border-radius: 0;
                border: none;
            }}
            .content-header {{
                padding: 12px 16px;
            }}
            .menu-toggle {{
                display: inline-flex;
                align-items: center;
                justify-content: center;
                width: 40px;
                height: 40px;
                margin-right: 8px;
                font-size: 20px;
                color: #4f46e5;
                background: #f0f4fe;
                border-radius: 10px;
                cursor: pointer;
            }}
            .current-title {{
                flex: 1;
            }}
            .current-title span {{
                max-width: 50vw;
            }}
            .external-link {{
                padding: 4px 10px;
                font-size: 13px;
            }}
        }}
    </style>
</head>
<body>
    <div class="main-layout">
        <!-- 遮罩层（移动端） -->
        <div class="sidebar-overlay" id="sidebar-overlay"></div>

        <!-- 左侧边栏 -->
        <div class="sidebar" id="sidebar">
            <div class="sidebar-top">
                <div class="logo-icon"><i class="fas fa-comments"></i></div>
                <span class="logo-text">DeepSeek 对话库</span>
            </div>
            <div class="sidebar-header">
                <h2>
                    <i class="fas fa-history"></i> 对话历史
                    <span class="conversation-count">{len(all_files)}个</span>
                    <span class="badge-header"><i class="far fa-folder-open"></i> 本地存档</span>
                </h2>
            </div>
            <div class="conversation-list" id="conversation-list">
                {tree_html}
            </div>
            <div class="sidebar-footer">
                <i class="far fa-calendar-alt"></i> 生成于 {generation_time}
            </div>
        </div>

        <!-- 右侧主区域 -->
        <div class="main-content">
            <div class="content-header">
                <div class="current-title">
                    <span class="menu-toggle" id="menu-toggle"><i class="fas fa-bars"></i></span>
                    <i class="fas fa-message"></i>
                    <span id="current-conv-name">选择一个对话</span>
                </div>
                <a href="#" id="open-external" class="external-link" target="_blank">
                    <i class="fas fa-external-link-alt"></i> 独立打开
                </a>
            </div>
            <div class="conversation-view">
                <div class="frame-placeholder" id="frame-placeholder">
                    <i class="fas fa-comment-dots"></i>
                    <p>从左侧选择对话，内容将显示在这里</p>
                </div>
                <div class="frame-placeholder error" id="error-placeholder" style="display: none;">
                    <i class="fas fa-exclamation-triangle" style="color: #f97316;"></i>
                    <p>对话不存在或无法加载</p>
                </div>
                <iframe id="conversation-frame" name="convFrame" title="对话内容"></iframe>
            </div>
        </div>
    </div>

    <script>
        (function() {{
            const conversations = {conversation_json};
            const listContainer = document.getElementById('conversation-list');
            const convFrame = document.getElementById('conversation-frame');
            const placeholder = document.getElementById('frame-placeholder');
            const errorPlaceholder = document.getElementById('error-placeholder');
            const currentNameSpan = document.getElementById('current-conv-name');
            const externalLink = document.getElementById('open-external');
            const sidebar = document.getElementById('sidebar');
            const overlay = document.getElementById('sidebar-overlay');
            const menuToggle = document.getElementById('menu-toggle');

            let currentFile = '';

            // ----- 移动端抽屉控制 -----
            function closeSidebar() {{
                if (window.innerWidth <= 768 && sidebar) {{
                    sidebar.classList.remove('show');
                    if (overlay) overlay.classList.remove('show');
                }}
            }}
            function openSidebar() {{
                if (window.innerWidth <= 768 && sidebar) {{
                    sidebar.classList.add('show');
                    if (overlay) overlay.classList.add('show');
                }}
            }}
            if (menuToggle) {{
                menuToggle.addEventListener('click', (e) => {{
                    e.stopPropagation();
                    if (sidebar.classList.contains('show')) {{
                        closeSidebar();
                    }} else {{
                        openSidebar();
                    }}
                }});
            }}
            if (overlay) {{
                overlay.addEventListener('click', closeSidebar);
            }}
            window.addEventListener('resize', () => {{
                if (window.innerWidth > 768 && sidebar) {{
                    sidebar.classList.remove('show');
                    if (overlay) overlay.classList.remove('show');
                }}
            }});

            // ----- 对话选择函数 -----
            function selectConversation(file, title) {{
                if (!file) return;
                currentFile = file;
                // 移除所有高亮
                document.querySelectorAll('.conv-item').forEach(item => {{
                    item.classList.remove('active');
                }});
                // 高亮当前项
                document.querySelectorAll('.conv-item').forEach(item => {{
                    if (item.dataset.file === file) {{
                        item.classList.add('active');
                    }}
                }});
                currentNameSpan.textContent = title || '未命名对话';
                externalLink.href = file;

                placeholder.style.display = 'flex';
                placeholder.querySelector('p').textContent = '加载中...';
                placeholder.querySelector('i').className = 'fas fa-spinner fa-pulse';
                errorPlaceholder.style.display = 'none';

                convFrame.src = file + '?t=' + Date.now();

                closeSidebar();   // 移动端自动收起侧边栏
            }}

            // iframe 加载完成隐藏占位
            convFrame.addEventListener('load', function() {{
                placeholder.style.display = 'none';
                errorPlaceholder.style.display = 'none';
            }});

            // ----- 事件委托：处理文件夹展开/折叠 和 对话项点击 -----
            listContainer.addEventListener('click', (e) => {{
                // 先检查是否点击在文件夹头上
                const folderHeader = e.target.closest('.folder-header');
                if (folderHeader) {{
                    folderHeader.classList.toggle('expanded');
                    return;
                }}
                // 再检查是否点击在对话项上
                const convItem = e.target.closest('.conv-item');
                if (convItem) {{
                    const file = convItem.dataset.file;
                    const title = convItem.dataset.title;
                    if (file && file !== currentFile) {{
                        selectConversation(file, title);
                    }}
                    return;
                }}
            }});

            // 没有对话时显示空状态
            if (conversations.length === 0) {{
                document.querySelector('.conversation-view').innerHTML = `
                    <div class="empty-state">
                        <i class="far fa-folder-open"></i>
                        <p>当前目录下没有对话文件</p>
                        <span style="font-size:13px; background:#f1f4f9; padding:6px 16px; border-radius:40px;">请先运行导出程序生成 .html 对话</span>
                    </div>
                `;
                if (externalLink) externalLink.style.display = 'none';
            }} else {{
                // 默认选中第一个对话
                const first = conversations[0];
                selectConversation(first.file, first.display);
            }}

            // 外部链接阻止无选中时跳转
            externalLink.addEventListener('click', (e) => {{
                if (!currentFile) {{
                    e.preventDefault();
                    alert('没有选中的对话');
                }}
            }});
        }})();
    </script>
</body>
</html>'''

    output_path = os.path.join(output_dir, 'index.html')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(index_html)
    print(f"索引页面已生成：{output_path}")


if __name__ == '__main__':
    generate_index_page_with_tree(ROOT_PATH, OUTPUT_DIR, IGNORE_DIRS, IGNORE_FILES)