import json
import os
from datetime import datetime
from urllib.parse import urlparse
import html
import glob

import basicStyle
import renderText
import pageCSS
import pageJS
import indexPage


def has_branches(mapping):
    """检查对话是否有分支"""
    for node_id, node in mapping.items():
        if node_id == 'root':
            continue
        children = node.get('children', [])
        if len(children) > 1:
            return True
    return False

def find_longest_conversation_path(mapping):
    """找到最长的对话路径（对话回合最多的分支）"""
    root_id = mapping.get('root', {}).get('id', 'root')

    all_paths = []

    def dfs(node_id, current_path):
        node = mapping.get(node_id)
        if not node:
            return

        current_path.append(node_id)

        children = node.get('children', [])
        if not children:
            all_paths.append(current_path.copy())
        else:
            for child_id in children:
                dfs(child_id, current_path.copy())

    root_children = mapping.get(root_id, {}).get('children', [])
    for child_id in root_children:
        dfs(child_id, [])

    if not all_paths:
        return []

    # 找到最长的路径
    longest_path = max(all_paths, key=len)
    # 如果有多个长度相同的路径，选择最后一个
    max_length = len(longest_path)
    paths_with_max_length = [p for p in all_paths if len(p) == max_length]
    if len(paths_with_max_length) > 1:
        longest_path = paths_with_max_length[-1]

    return longest_path


def process_search(search_fragments, node_id, request_counter, html_messages):
    # 处理搜索结果
    for fragment in search_fragments:
        if fragment.get('type') == 'SEARCH':
            results = fragment.get('results', [])
            if results:
                result_count = len(results)
                search_id = f"search_{node_id}_{request_counter}"

                search_html = f'<div class="search-results collapsed" id="{search_id}">'
                search_html += f'<div class="search-stats">找到 {result_count} 个相关网页</div>'
                for i, result in enumerate(results, 1):
                    url = result.get('url', '')
                    title_text = result.get('title', '无标题')
                    try:
                        parsed_url = urlparse(url)
                        domain = parsed_url.netloc.replace('www.', '')
                    except:
                        domain = url[:30]

                    search_html += f'''
                    <div class="search-result" id="citation-{i}">
                        <div class="result-index">{i}.</div>
                        <div class="result-main">
                            <div class="result-title">
                                <a href="{url}" target="_blank">{title_text}</a>
                            </div>
                            <div class="result-meta">
                                <span class="result-domain">{domain}</span>
                                <a href="{url}" target="_blank" class="result-url" title="{url}">{url[:60]}{"..." if len(url) > 60 else ""}</a>
                            </div>
                        </div>
                    </div>
                    '''
                search_html += '</div>'

                html_messages.append(f'''
                <div class="message ai-message search">
                    <div class="avatar">🔍</div>
                    <div class="bubble">
                        <div class="sender-header">
                            <span class="sender">网页搜索</span>
                            <button class="toggle-btn" data-target="{search_id}" data-state="collapsed">
                                <span class="toggle-icon">▼</span> 显示{result_count}个结果
                            </button>
                        </div>
                        {search_html}
                    </div>
                </div>
                ''')

def process_think(ai_fragments, node_id, request_counter, html_messages):
    # 处理深度思考
    for fragment in ai_fragments:
        if fragment.get('type') == 'THINK':
            frag_content = fragment.get('content', '')
            think_id = f"think_{node_id}_{request_counter}"
            html_messages.append(f'''
            <div class="message ai-message think">
                <div class="avatar">🤔</div>
                <div class="bubble">
                    <div class="sender-header">
                        <span class="sender">深度思考</span>
                        <button class="toggle-btn" data-target="{think_id}" data-state="collapsed">
                            <span class="toggle-icon">▼</span> 展开思考
                        </button>
                    </div>
                    <div class="think-content collapsed" id="{think_id}" style="display: none;">
                        {renderText.format_content(frag_content)}
                    </div>
                </div>
            </div>
            ''')


def generate_html_for_conversation(conv, index):
    """为单个对话生成HTML"""
    title = conv.get('title', f'对话_{index}')
    inserted_at = conv.get('inserted_at', '')
    date = basicStyle.parse_timestamp(inserted_at, 1)

    clean_title = basicStyle.clean_filename(title)
    filename = f"{clean_title}_{date}.html"

    mapping = conv.get('mapping', {})
    has_branch = has_branches(mapping)
    main_path = find_longest_conversation_path(mapping)

    if not main_path:
        root_id = mapping.get('root', {}).get('id', 'root')
        root_children = mapping.get(root_id, {}).get('children', [])
        if root_children:
            main_path = root_children
        else:
            main_path = []

    html_messages = []
    user_messages = []  # 用于存储用户消息的ID和预览文本
    request_counter = 0 # 只统计提问次数

    for node_id in main_path:
        node = mapping.get(node_id, {})
        message_data = node.get('message', {})

        if not message_data:
            continue

        fragments = message_data.get('fragments', [])
        files = message_data.get('files', [])
        model = message_data.get('model', '')   # TODO:模型类型变量是否保留

        user_fragments = []
        ai_fragments = []
        search_fragments = []

        for fragment in fragments:
            frag_type = fragment.get('type', '')
            if frag_type == 'REQUEST':
                user_fragments.append(fragment)
            elif frag_type in ('THINK', 'RESPONSE'):
                ai_fragments.append(fragment)
            elif frag_type == 'SEARCH':
                search_fragments.append(fragment)

        # 处理用户消息
        if user_fragments or files:
            user_content_html = []

            for fragment in user_fragments:
                if fragment.get('type') == 'REQUEST':
                    content = fragment.get('content', '')
                    if content:
                        user_content_html.append(f'<div class="user-text">{basicStyle.basic_content_format(content)}</div>')

            if files:
                files_html = '<div class="user-files">'
                files_html += '<div class="files-header">📎 附件：</div>'
                for file in files:
                    file_name = file.get('file_name', '未命名文件')
                    file_id = file.get('id', '')

                    is_image = file_name.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'))
                    file_icon = "🖼️" if is_image else "📄"

                    files_html += f'''
                    <div class="file-item">
                        <div class="file-icon">{file_icon}</div>
                        <div class="file-info" id="{file_id}">
                            <div class="file-name">{file_name}</div>
                        </div>
                    </div>
                    '''
                files_html += '</div>'
                user_content_html.append(files_html)

            if user_content_html:
                user_message_time = basicStyle.parse_timestamp(message_data.get('inserted_at', ''), 2)

                # 生成唯一ID用于跳转
                user_msg_id = f"user-msg-{request_counter}"
                # 提取纯文本预览（取前30个字符）
                user_text_preview = ""
                for fragment in user_fragments:
                    if fragment.get('type') == 'REQUEST':
                        user_text_preview += fragment.get('content', '') + " "
                user_text_preview = user_text_preview.strip()
                preview = (user_text_preview[:30] + '...') if len(user_text_preview) > 30 else user_text_preview
                preview_escaped = html.escape(preview)
                user_messages.append({"id": user_msg_id, "text": preview_escaped})

                html_messages.append(f'''
                <div class="message user-message" id="{user_msg_id}">
                    <div class="avatar">{basicStyle.user_avatar}</div>
                    <div class="user-bubble no-math">
                        <div class="sender">用户 <span class="message-time">{user_message_time}</span></div>
                        <div class="content">{''.join(user_content_html)}</div>
                    </div>
                </div>
                ''')
                request_counter += 1

        process_search(search_fragments, node_id, request_counter, html_messages)

        process_think(ai_fragments, node_id, request_counter, html_messages)

        # 处理AI回复
        for fragment in ai_fragments:
            if fragment.get('type') == 'RESPONSE':
                frag_content = fragment.get('content', '')
                html_messages.append(f'''
                <div class="message ai-message">
                    <div class="avatar">{basicStyle.ai_avatar}</div>
                    <div class="bubble">
                        <div class="sender">DeepSeek</div>
                        <div class="content">{renderText.format_content(frag_content)}</div>
                    </div>
                </div>
                ''')

    # 完整的HTML结构
    html_content = f'''<!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{html.escape(title)}</title>
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css" integrity="sha384-n8MVd4RsNIU0tAv4ct0nTaAbDJwPJzDEaqSD1odI+WdtXRGWt2kTvGFasHpSy3SV" crossorigin="anonymous">
        <style>
            {pageCSS.basic_styles}
            {pageCSS.scrollbar_styles}
            {pageCSS.request_styles}
            {pageCSS.s_and_t_styles}

            /* 数学公式和Markdown样式 */
            {pageCSS.math_styles}
            /* 代码块样式 */
            {pageCSS.code_block_styles}
            /* Mermaid样式 */
            {pageCSS.mermaid_styles}
            /* 侧边栏 */
            {pageCSS.sidebar_styles}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1><i class="fas fa-comments"></i> {html.escape(title)}</h1>
                <div class="meta-info">
                    <div class="meta-item">
                        <i class="far fa-calendar"></i>
                        <span>{date}</span>
                    </div>
                    <div class="meta-item">
                        <i class="far fa-clock"></i>
                        <span>{inserted_at.split('T')[1][:8] if 'T' in inserted_at else '未知时间'}</span>
                    </div>
                    <div class="meta-item" style="display: inline-block; width: 200px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                        <i class="fas fa-hashtag"></i>
                        <span title="{conv.get('id', '')}">{conv.get('id', '')}</span>
                    </div>
                    <div class="meta-item">
                        <i class="fas fa-route"></i>
                        <span>{"最长" if has_branch else "唯一"}路径:{request_counter}次提问</span>
                    </div>
                </div>
            </div>

            <div class="conversation-container">
                {''.join(html_messages) if html_messages else '<p class="no-messages">暂无对话内容</p>'}
            </div>

            <!-- 右侧提问列表侧边栏 -->
            <div class="sidebar-toggle" id="sidebarToggle">❮</div>
            <div class="question-sidebar" id="questionSidebar">
                <div class="sidebar-header">
                    <span>提问列表</span>
                    <button class="close-sidebar" id="closeSidebar">✕</button>
                </div>
                <div class="sidebar-content" id="sidebarContent"></div>
            </div>

            <div class="footer">
                <p>生成于 {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} | DeepSeek对话导出工具</p>
            </div>
        </div>

        {pageJS.katex_script}
        {pageJS.mermaid_script}
        <script>
        window.userMessages = { json.dumps(user_messages) };
        {pageJS.toggle_btn_js}
        {pageJS.fontawesome_js}
        {pageJS.sidebar_js}
        {pageJS.katex_js}
        {pageJS.copy_js}
        // 所有功能在 DOM 加载完成后初始化
        document.addEventListener('DOMContentLoaded', function() {{
            initToggleButtons();
            initExternalLinks();
            initMathRendering();
            initCopyButtons();
        }});
        </script>
    </body>
    </html>'''

    return filename, html_content


def export_conversations(json_file_path, output_dir="exported_conversations"):
    """导出所有对话为HTML文件"""
    os.makedirs(output_dir, exist_ok=True)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            conversations = json.load(f)
    except Exception as e:
        print(f"读取JSON文件失败: {e}")
        return

    print(f"找到 {len(conversations)} 个对话")

    exported_files = []
    for i, conv in enumerate(conversations):
        try:
            filename, html_content = generate_html_for_conversation(conv, i + 1)
            filepath = os.path.join(output_dir, filename)

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html_content)

            exported_files.append(filename)
            print(f"已生成: {filename}")
        except Exception as e:
            print(f"处理对话 {i + 1} 时出错: {e}")

    indexPage.generate_index_page(exported_files, output_dir)

    print(f"\n完成! 已导出 {len(exported_files)} 个对话到 '{output_dir}' 目录")
    print(f"索引文件: {os.path.join(output_dir, 'index.html')}")


if __name__ == "__main__":
    json_files = glob.glob("*.json")
    if not json_files:
        print("错误: 当前目录下没有找到JSON文件")
    else:
        json_file = json_files[0]
        export_conversations(json_file)

    print("\n感谢使用！")