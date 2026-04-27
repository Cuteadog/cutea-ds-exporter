import re
import os
import json


def generate_index_page(files, output_dir):
    """生成双栏索引页面（PC/移动自适应，移动端抽屉导航）"""
    from datetime import datetime

    # 构建对话列表数据
    conversations = []
    for file in files:
        match = re.search(r'_(\d{4}-\d{2}-\d{2})\.html$', file)
        date_str = match.group(1) if match else "未知日期"
        name_without_ext = os.path.splitext(file)[0]
        display_name = name_without_ext.replace('_', ' ')
        if display_name.endswith(' ' + date_str):
            display_name = display_name[:-(len(date_str) + 1)]
        conversations.append({
            'file': file,
            'display': display_name,
            'date': date_str
        })

    conversations.sort(key=lambda x: x['date'], reverse=True)

    conversation_items = ''
    for conv in conversations:
        conversation_items += f'''
            <div class="conv-item" data-file="{conv['file']}" data-title="{conv['display']}" data-date="{conv['date']}">
                <div class="conv-icon"><i class="fas fa-message"></i></div>
                <div class="conv-details">
                    <div class="conv-title" title="{conv['display']}">{conv['display']}</div>
                    <div class="conv-meta">
                        <span class="conv-date"><i class="far fa-calendar"></i> {conv['date']}</span>
                    </div>
                </div>
            </div>
        '''

    conversation_json = json.dumps(conversations, ensure_ascii=False)
    generation_time = datetime.now().strftime("%Y-%m-%d %H:%M")

    index_html = f'''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>DeepSeek对话库</title>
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

        /* ===== PC端主布局 ===== */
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

        .conv-item {{
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 14px 16px;
            margin-bottom: 6px;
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
            width: 42px;
            height: 42px;
            background: linear-gradient(145deg, #eef2f6, #ffffff);
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #4f46e5;
            font-size: 20px;
            border: 1px solid #e2e8f0;
            flex-shrink: 0;
        }}

        .conv-details {{
            flex: 1;
            min-width: 0;
        }}

        .conv-title {{
            font-weight: 600;
            font-size: 15px;
            color: #1e293b;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            margin-bottom: 4px;
        }}

        .conv-meta {{
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 12px;
            color: #64748b;
        }}

        .conv-date {{
            background: #eef2f6;
            padding: 2px 8px;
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

        .empty-state {{
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            height: 100%;
            color: #94a3b8;
            gap: 16px;
        }}

        /* 移动端专属元素（默认隐藏） */
        .menu-toggle {{
            display: none;
        }}
        .sidebar-overlay {{
            display: none;
        }}

        /* ===== 移动端样式 ===== */
        @media (max-width: 768px) {{
            body {{
                overflow: hidden;
            }}
            .main-layout {{
                padding: 0;
                position: relative;
                height: 100%;
            }}
            /* 左侧边栏改为抽屉 */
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
            .sidebar-header h2 {{
                gap: 6px; 
            }}
            .sidebar-header h2 span {{
                gap: 2px;   /* 缩小导航栏顶部间距 */
            }}
            .sidebar-header h2 i {{
                font-size: 18px;    /* 对话历史图标大小 */
            }}
            /* 确保父容器宽度最大化利用 */
            .sidebar-header {{
                padding: 12px 12px 8px 12px;    /* 减小左右内边距以释放宽度 */
            }}
            /* 遮罩层 */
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
            /* 右侧主区域占满全屏 */
            .main-content {{
                width: 100%;
                height: 100%;
                border-radius: 0;
                border: none;
            }}
            .content-header {{
                padding: 12px 16px;
            }}
            /* 显示汉堡菜单按钮 */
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
            /* 调整徽章和计数大小，确保一行显示 */
            .badge-header {{
                font-size: 11px;
                padding: 2px 4px;
            }}
            .badge-header i {{
                font-size: 8px;
                margin-right: 2px;
            }}
            .conversation-count {{
                font-size: 11px;
                padding: 2px 4px;
            }}
            /* 隐藏PC端的一些元素 */
            .sidebar-top .logo-text {{
                font-size: 16px;
            }}
        }}
    </style>
</head>
<body>
    <div class="main-layout">
        <!-- 遮罩层（移动端） -->
        <div class="sidebar-overlay" id="sidebar-overlay"></div>

        <!-- 左侧边栏（PC常显，移动抽屉） -->
        <div class="sidebar" id="sidebar">
            <div class="sidebar-top">
                <div class="logo-icon"><i class="fas fa-comments"></i></div>
                <span class="logo-text">DeepSeek 对话库</span>
            </div>
            <div class="sidebar-header">
                <h2>
                    <i class="fas fa-history"></i> 对话历史
                    <span class="conversation-count">{len(conversations)}个</span>
                    <span class="badge-header"><i class="far fa-folder-open"></i> 本地存档</span>
                </h2>
            </div>
            <div class="conversation-list" id="conversation-list">
                {conversation_items}
            </div>
            <div class="sidebar-footer">
                <i class="far fa-calendar-alt"></i> 生成于 {generation_time}
            </div>
        </div>

        <!-- 右侧主区域 -->
        <div class="main-content">
            <div class="content-header">
                <div class="current-title">
                    <!-- 汉堡菜单按钮（移动端） -->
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

            // 移动端关闭抽屉的函数
            function closeSidebar() {{
                if (window.innerWidth <= 768 && sidebar) {{
                    sidebar.classList.remove('show');
                    if (overlay) overlay.classList.remove('show');
                }}
            }}

            // 打开抽屉（移动端）
            function openSidebar() {{
                if (window.innerWidth <= 768 && sidebar) {{
                    sidebar.classList.add('show');
                    if (overlay) overlay.classList.add('show');
                }}
            }}

            // 菜单按钮点击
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

            // 遮罩点击关闭抽屉
            if (overlay) {{
                overlay.addEventListener('click', closeSidebar);
            }}

            // 窗口大小变化时，如果变为PC端，确保侧边栏显示正常（移除移动端类）
            window.addEventListener('resize', () => {{
                if (window.innerWidth > 768 && sidebar) {{
                    sidebar.classList.remove('show');
                    if (overlay) overlay.classList.remove('show');
                }}
            }});

            if (conversations.length === 0) {{
                document.querySelector('.conversation-view').innerHTML = `
                    <div class="empty-state">
                        <i class="far fa-folder-open"></i>
                        <p>当前目录下没有对话文件</p>
                        <span style="font-size:13px; background:#f1f4f9; padding:6px 16px; border-radius:40px;">请先运行导出程序生成 .html 对话</span>
                    </div>
                `;
                if (externalLink) externalLink.style.display = 'none';
                return;
            }}

            function renderList() {{
                let htmlStr = '';
                conversations.forEach(conv => {{
                    const activeClass = (conv.file === currentFile) ? 'active' : '';
                    htmlStr += `
                        <div class="conv-item ${{activeClass}}" data-file="${{conv.file}}" data-title="${{conv.display}}" data-date="${{conv.date}}">
                            <div class="conv-icon"><i class="fas fa-message"></i></div>
                            <div class="conv-details">
                                <div class="conv-title" title="${{conv.display}}">${{conv.display}}</div>
                                <div class="conv-meta">
                                    <span class="conv-date"><i class="far fa-calendar"></i> ${{conv.date}}</span>
                                </div>
                            </div>
                        </div>
                    `;
                }});
                listContainer.innerHTML = htmlStr;
            }}

            function selectConversation(file, title) {{
                if (!file) return;
                currentFile = file;
                document.querySelectorAll('.conv-item').forEach(item => {{
                    item.classList.toggle('active', item.dataset.file === file);
                }});
                currentNameSpan.textContent = title || '未命名对话';
                externalLink.href = file;

                placeholder.style.display = 'flex';
                placeholder.querySelector('p').textContent = '加载中...';
                placeholder.querySelector('i').className = 'fas fa-spinner fa-pulse';
                errorPlaceholder.style.display = 'none';

                convFrame.src = file + '?t=' + Date.now();

                // 移动端选择后自动关闭抽屉
                closeSidebar();
            }}

            convFrame.addEventListener('load', function() {{
                placeholder.style.display = 'none';
                errorPlaceholder.style.display = 'none';
            }});

            listContainer.addEventListener('click', (e) => {{
                const item = e.target.closest('.conv-item');
                if (!item) return;
                const file = item.dataset.file;
                const title = item.dataset.title;
                if (file && file !== currentFile) {{
                    selectConversation(file, title);
                }}
            }});

            if (conversations.length > 0) {{
                selectConversation(conversations[0].file, conversations[0].display);
            }}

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

    with open(os.path.join(output_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(index_html)