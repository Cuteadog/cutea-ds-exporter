# ds对话提取5.4.py（分支增强版）
# 功能：将DeepSeek对话JSON导出为带分支切换的动态HTML页面

import json
import os
from datetime import datetime
from urllib.parse import urlparse
import html
import glob

from basicStyle import user_avatar, ai_avatar

# ---------- 原有辅助函数保持不变 ----------
from basicStyle import clean_filename

from basicStyle import parse_timestamp

# 以下七个函数是渲染文本的核心，完全保留原代码
from renderText import format_content

# ---------- 分支相关辅助函数 ----------
from SingleLine import has_branches

def get_latest_path_from_root(nodes, root_children):
    if not root_children:
        return []
    best_path = []
    best_last_time = ""
    for start_id in root_children:
        path = []
        cur = start_id
        while cur:
            path.append(cur)
            node = nodes.get(cur)
            if not node or not node.get('children'):
                break
            # 选择子节点中时间戳最大的（字符串按字典序比较 ISO 时间）
            children = node['children']
            latest_child = max(children, key=lambda cid: nodes.get(cid, {}).get('timestamp', ''))
            cur = latest_child
        last_time = nodes.get(path[-1], {}).get('timestamp', '')
        if last_time > best_last_time:
            best_last_time = last_time
            best_path = path
    return best_path

# ---------- 核心生成函数 ----------
def generate_html_for_conversation(conv, index):
    """为单个对话生成动态HTML（支持分支切换）"""
    title = conv.get('title', f'对话_{index}')
    inserted_at = conv.get('inserted_at', '')
    date = parse_timestamp(inserted_at, 1)
    clean_title = clean_filename(title)
    filename = f"{clean_title}_{date}.html"
    mapping = conv.get('mapping', {})

    # ---------- 构建节点数据 ----------
    nodes = {}
    root_children = mapping.get('root', {}).get('children', [])

    def render_node_messages(node_id, message):
        """返回该节点所有消息气泡的HTML列表"""
        fragments = message.get('fragments', [])
        files = message.get('files', [])
        model = message.get('model', '')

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

        msgs = []  # 存放该节点的所有消息HTML

        # 工具函数：格式化用户消息内容（保留原逻辑）
        def format_request_content(text):
            if not text:
                return ""
            text = text.replace('\n', '___NEWLINE___')
            text = text.replace('\t', '___TAB___')
            text = html.escape(text)
            text = text.replace('___NEWLINE___', '<br>')
            text = text.replace('___TAB___', '&nbsp;&nbsp;&nbsp;&nbsp;')
            return text

        def format_message_time(timestamp_str):
            try:
                if '+' in timestamp_str:
                    timestamp_str = timestamp_str.split('+')[0]
                dt = datetime.fromisoformat(timestamp_str)
                return dt.strftime("%m-%d %H:%M")
            except:
                return ""

        # ---------- 用户消息 ----------
        if user_fragments or files:
            user_content_html = []
            for fragment in user_fragments:
                if fragment.get('type') == 'REQUEST':
                    content = fragment.get('content', '')
                    if content:
                        user_content_html.append(f'<div class="user-text">{format_request_content(content)}</div>')
            if files:
                files_html = '<div class="user-files">'
                files_html += '<div class="files-header">📎 附件：</div>'
                for file in files:
                    file_name = file.get('file_name', '未命名文件')
                    file_id = file.get('id', '')
                    if file_name.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp')):
                        files_html += f'''
                        <div class="file-item image-file">
                            <div class="file-icon">🖼️</div>
                            <div class="file-info">
                                <div class="file-name">{file_name}</div>
                                <div class="file-preview">[图片文件]</div>
                            </div>
                        </div>
                        '''
                    else:
                        files_html += f'''
                        <div class="file-item">
                            <div class="file-icon">📄</div>
                            <div class="file-info">
                                <div class="file-name">{file_name}</div>
                            </div>
                        </div>
                        '''
                files_html += '</div>'
                user_content_html.append(files_html)

            if user_content_html:
                user_message_time = format_message_time(message.get('inserted_at', ''))
                user_msg_id = f"user-msg-{node_id}"  # 使用节点id
                # 提取预览（侧边栏用）
                preview_text = ""
                for fragment in user_fragments:
                    if fragment.get('type') == 'REQUEST':
                        preview_text += fragment.get('content', '') + " "
                preview_text = preview_text.strip()
                preview = (preview_text[:30] + '...') if len(preview_text) > 30 else preview_text
                # 保存预览到节点数据（稍后统一处理）TODO
                # 但这里先返回HTML，预览在外部提取
                msgs.append(f'''
                <div class="message user-message" data-node-id="{node_id}" id="{user_msg_id}">
                    <div class="avatar">{user_avatar}</div>
                    <div class="user-bubble no-math">
                        <div class="sender">用户 <span class="message-time">{user_message_time}</span></div>
                        <div class="content">{''.join(user_content_html)}</div>
                    </div>
                </div>
                ''')

        # ---------- 搜索结果 ----------
        for fragment in search_fragments:
            if fragment.get('type') == 'SEARCH':
                results = fragment.get('results', [])
                if results:
                    result_count = len(results)
                    search_id = f"search-{node_id}"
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
                    msgs.append(f'''
                    <div class="message ai-message search" data-node-id="{node_id}">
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

        # ---------- 深度思考 ----------
        for fragment in ai_fragments:
            if fragment.get('type') == 'THINK':
                frag_content = fragment.get('content', '')
                think_id = f"think-{node_id}"

                # debug
                try:
                    formatted = format_content(frag_content)
                except Exception as e:
                    print(f"format_content 出错: {e} (节点 {node_id})")
                    formatted = frag_content  # 降级显示原始内容

                msgs.append(f'''
                <div class="message ai-message think" data-node-id="{node_id}">
                    <div class="avatar">🤔</div>
                    <div class="bubble">
                        <div class="sender-header">
                            <span class="sender">深度思考</span>
                            <button class="toggle-btn" data-target="{think_id}" data-state="collapsed">
                                <span class="toggle-icon">▼</span> 展开思考
                            </button>
                        </div>
                        <div class="think-content collapsed" id="{think_id}" style="display: none;">
                            {formatted}
                        </div>
                    </div>
                </div>
                ''')

        # ---------- AI回复 ----------
        for fragment in ai_fragments:
            if fragment.get('type') == 'RESPONSE':
                frag_content = fragment.get('content', '')

                # debug
                try:
                    formatted = format_content(frag_content)
                except Exception as e:
                    print(f"format_content 出错: {e} (节点 {node_id})")
                    formatted = frag_content  # 降级显示原始内容

                msgs.append(f'''
                <div class="message ai-message" data-node-id="{node_id}">
                    <div class="avatar">{ai_avatar}</div>
                    <div class="bubble">
                        <div class="sender">DeepSeek</div>
                        <div class="content">{formatted}</div>
                    </div>
                </div>
                ''')

        return msgs

    # 遍历所有节点，收集数据
    for node_id, node in mapping.items():
        if node_id == 'root':
            continue
        parent = node.get('parent')
        children = node.get('children', [])
        message = node.get('message')
        if message:
            rendered_msgs = render_node_messages(node_id, message)
            # 提取用户预览
            preview = ''
            is_user = False
            for frag in message.get('fragments', []):
                if frag.get('type') == 'REQUEST':
                    content = frag.get('content', '')
                    preview = (content[:30] + '...') if len(content) > 30 else content
                    is_user = True
                    break
            inserted_at = message.get('inserted_at', '')
            nodes[node_id] = {
                'id': node_id,
                'parent': parent,
                'children': children,
                'rendered': rendered_msgs,
                'preview': html.escape(preview),
                'is_user': is_user,
                'timestamp': inserted_at
            }
        else:
            # 没有消息的节点（理论上不存在，但以防万一）
            nodes[node_id] = {
                'id': node_id,
                'parent': parent,
                'children': children,
                'rendered': [],
                'preview': '',
                'is_user': False,
                'timestamp': ''
            }

    # 找到最新路径作为初始路径
    initial_path = get_latest_path_from_root(nodes, root_children)

    # 准备嵌入HTML的数据
    nodes_json = json.dumps(nodes, ensure_ascii=False)
    root_children_json = json.dumps(root_children)
    initial_path_json = json.dumps(initial_path)

    # ---------- 生成HTML模板（保留所有样式，添加分支控件样式） ----------
    # 原有样式代码保持不变，只需在适当位置插入分支控件样式
    branch_control_style = '''
    .branch-control {
        position: absolute;
        top: 5px;
        right: 10px;
        background: rgba(255,255,255,0.9);
        border: 1px solid #ddd;
        border-radius: 12px;
        padding: 2px 8px;
        font-size: 12px;
        display: flex;
        gap: 5px;
        z-index: 10;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }
    .branch-control button {
        background: none;
        border: none;
        cursor: pointer;
        color: #4f46e5;
        font-weight: bold;
        padding: 0 4px;
        font-size: 14px;
        line-height: 1;
    }
    .branch-control button.disabled {
        color: #ccc;
        cursor: not-allowed;
    }
    .branch-control span {
        color: #333;
        font-weight: 500;
    }
    .message .bubble, .message .user-bubble {
        position: relative;
    }
    '''

    # 将分支控件样式合并到原有样式中
    # 原代码中样式是嵌入在<style>标签内的，我们需要在适当位置插入branch_control_style
    # 为简化，我们可以在最终的HTML中直接追加

    # 以下生成HTML，主体结构与原代码类似，但对话容器改为动态渲染
    # 同时保留KaTeX、Mermaid等脚本

    # 复用原代码中的各类样式和脚本变量（katex_css, katex_js, mermaid_script, mermaid_styles, math_styles, code_block_styles）
    # 为了节省篇幅，这里省略了这些变量的具体内容（同原代码），实际使用时需完整复制
    # 注意：原代码中这些变量定义在generate_html_for_conversation内部，我们需要将它们提取出来
    # 但为了简洁，我们假设这些变量已经定义（同原代码）

    # 这里简写，实际使用时请保留原代码中所有样式和脚本定义
    katex_css = '''<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css" integrity="sha384-n8MVd4RsNIU0tAv4ct0nTaAbDJwPJzDEaqSD1odI+WdtXRGWt2kTvGFasHpSy3SV" crossorigin="anonymous">'''
    katex_js = '''
        <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js" integrity="sha384-XjKyOOlGwcjNTAIQHIpgOno0Hl1YQqzUOEleOLALmuqehneUG+vnGctmUb0ZY0l8" crossorigin="anonymous"></script>
        <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js" integrity="sha384-+VBxd3r6XgURycqtZ117nYw44OOcIax56Z4dCRWbxyPt0Koah1uHoK0o4+/RRE05" crossorigin="anonymous"></script>
        '''
    from pageJS import mermaid_script
    from pageCSS import mermaid_styles
    from pageCSS import math_styles
    from pageCSS import code_block_styles

    # 构建HTML
    html_content = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(title)}</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    {katex_css}
    <style>
        /* 原有所有样式（从原代码复制） */
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
        }}
        body {{
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            min-height: 100vh;
            padding: 20px;
            color: #333;
        }}
        .container {{
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
            overflow: hidden;
            border: 1px solid #e1e8f0;
        }}
        .header {{
            background: linear-gradient(90deg, #4f46e5, #7c3aed);
            color: white;
            padding: 25px 30px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }}
        .header h1 {{
            font-size: 24px;
            font-weight: 600;
            margin-bottom: 5px;
            display: flex;
            align-items: center;
            gap: 10px;
            color: white;
        }}
        .meta-info {{
            display: flex;
            gap: 20px;
            font-size: 14px;
            opacity: 0.9;
            margin-top: 10px;
            flex-wrap: wrap;
        }}
        .meta-item {{
            display: flex;
            align-items: center;
            gap: 5px;
            background: rgba(255, 255, 255, 0.1);
            padding: 4px 10px;
            border-radius: 12px;
        }}
        .conversation-container {{
            display: block;
            padding: 30px;
        }}
        .message {{
            display: flex;
            margin-bottom: 25px;
            animation: fadeIn 0.4s ease-out;
        }}
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(10px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        .avatar {{
            width: 40px;
            height: 40px;
            border-radius: 50%;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;
            margin-right: 15px;
            flex-shrink: 0;
            text-shadow: 0 0 2px rgba(0,0,0,0.5);
        }}
        .user-message .avatar {{
            background: linear-gradient(135deg, #3b82f6, #1d4ed8);
        }}
        .think .avatar {{
            background: linear-gradient(135deg, #6b7280, #4b5563);
        }}
        .search .avatar {{
            background: linear-gradient(135deg, #10b981, #059669);
        }}
        .bubble {{
            background: #f8fafc;
            border-radius: 18px;
            padding: 18px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
            border: 1px solid #e2e8f0;
            min-width: 85%;
            max-width: 85%;
            position: relative;
        }}
        .user-bubble {{
            background: #f8fafc;
            border-radius: 18px;
            padding: 18px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
            border: 1px solid #e2e8f0;
            min-width: 0;
            max-width: 85%;
            position: relative;
        }}
        .user-message {{
            flex-direction: row-reverse;
        }}
        .user-message .avatar {{
            margin-right: 0;
            margin-left: 15px;
        }}
        .user-message .user-bubble {{
            background: linear-gradient(135deg, #3b82f6, #1d4ed8);
            color: white;
            border-top-right-radius: 5px;
        }}
        .sender {{
            font-weight: 600;
            font-size: 14px;
            margin-bottom: 8px;
            color: #4f46e5;
        }}
        .user-message .sender {{
            color: rgba(255, 255, 255, 0.9);
        }}
        .think .sender, .search .sender {{
            color: #6b7280;
        }}
        .sender-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
            min-height: 24px;
        }}
        .sender-header .sender {{
            margin-bottom: 0;
        }}
        .toggle-btn {{
            background: rgba(124, 58, 237, 0.1);
            color: #7c3aed;
            border: 1px solid rgba(124, 58, 237, 0.3);
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            cursor: pointer;
            display: flex;
            gap: 5px;
            transition: all 0.2s;
            align-items: center;
            justify-content: center;
            min-width: 100px;
            white-space: nowrap;
            box-sizing: border-box;
        }}
        .toggle-btn:hover {{
            background: rgba(124, 58, 237, 0.2);
        }}
        .toggle-btn .toggle-icon {{
            font-size: 10px;
            transition: transform 0.3s;
        }}
        .content {{
            line-height: 1.6;
            font-size: 15px;
        }}
        .user-message .content {{
            color: rgba(255, 255, 255, 0.95);
            word-wrap: break-word;
        }}
        .user-text {{
            margin-bottom: 12px;
        }}
        .user-files {{
            margin-top: 15px;
            border-top: 1px dashed rgba(255, 255, 255, 0.3);
            padding-top: 15px;
        }}
        .user-message .files-header {{
            color: rgba(255, 255, 255, 0.8);
            font-size: 13px;
            margin-bottom: 10px;
            opacity: 0.9;
        }}
        .file-item {{
            display: flex;
            align-items: center;
            padding: 10px;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 8px;
            margin-bottom: 8px;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }}
        .file-item:last-child {{
            margin-bottom: 0;
        }}
        .file-icon {{
            font-size: 20px;
            margin-right: 12px;
            opacity: 0.9;
        }}
        .user-message .file-name {{
            color: rgba(255, 255, 255, 0.95);
            font-weight: 500;
        }}
        .user-message .file-preview {{
            font-size: 12px;
            color: rgba(255, 255, 255, 0.7);
            margin-top: 2px;
        }}
        .think-content, .search-results {{
            overflow: hidden;
            transition: all 0.3s ease-out;
            word-wrap: break-word;
            overflow-wrap: break-word;
            max-width: 100%;
        }}
        .think-content > *, .search-results > * {{
            max-width: 100%;
            overflow-wrap: break-word;
        }}
        .think-content.collapsed, .search-results.collapsed {{
            display: none;
        }}
        .think-content.expanded, .search-results.expanded {{
            display: block;
        }}
        .think-content {{
            line-height: 1.6;
            background: #f1f5f9;
            border-radius: 10px;
            padding: 15px;
            margin-top: 10px;
            font-size: 14px;
            color: #475569;
            border-left: 4px solid #94a3b8;
            max-height: none !important;
        }}
        .search-stats {{
            font-size: 13px;
            color: #64748b;
            margin-bottom: 10px;
            padding-bottom: 8px;
            border-bottom: 1px solid #e2e8f0;
        }}
        .search-result {{
            display: flex;
            padding: 12px 0;
            border-bottom: 1px solid #f1f5f9;
        }}
        .search-result:last-child {{
            border-bottom: none;
        }}
        .citation-link {{
            text-decoration: none;
            color: #6b7280;
            font-weight: bold;
            margin: 0 2px;
        }}
        .citation-link:hover {{
            text-decoration: underline;
        }}
        .result-index {{
            font-size: 14px;
            color: #94a3b8;
            margin-right: 12px;
            min-width: 20px;
            font-weight: 600;
        }}
        .result-main {{
            flex: 1;
        }}
        .result-title {{
            margin-bottom: 6px;
        }}
        .result-title a {{
            color: #1d4ed8;
            text-decoration: none;
            font-weight: 600;
            font-size: 15px;
            line-height: 1.4;
        }}
        .result-title a:hover {{
            text-decoration: underline;
        }}
        .result-meta {{
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 12px;
        }}
        .result-domain {{
            background: #e0e7ff;
            color: #4f46e5;
            padding: 2px 8px;
            border-radius: 10px;
            font-weight: 500;
        }}
        .result-url {{
            color: #64748b;
            text-decoration: none;
            font-family: monospace;
            max-width: 300px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}
        .result-url:hover {{
            color: #1d4ed8;
            text-decoration: underline;
        }}
        .footer {{
            padding: 20px 30px;
            text-align: center;
            color: #64748b;
            font-size: 14px;
            border-top: 1px solid #e2e8f0;
            background: #f8fafc;
        }}
        .no-messages {{
            text-align: center;
            padding: 40px;
            color: #94a3b8;
            font-style: italic;
        }}
        .path-info {{
            background: #f0f9ff;
            border-radius: 12px;
            padding: 15px;
            margin-bottom: 25px;
            border: 1px solid #e0f2fe;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .path-info-text {{
            font-size: 14px;
            color: #0369a1;
        }}
        .path-length {{
            background: #e0f2fe;
            color: #0369a1;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: 600;
        }}
        .message-time {{
            color: #d8e5ed;
            font-size: 12px;
            font-weight: normal;
            margin-left: 8px;
            opacity: 0.8;
        }}
        .sidebar-toggle {{
            opacity: 0.8;
            position: fixed;
            right: 0;
            top: 50%;
            transform: translateY(-50%);
            width: 36px;
            height: 60px;
            background: #4f46e5;
            color: white;
            border-radius: 18px 0 0 18px;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            font-size: 24px;
            font-weight: bold;
            box-shadow: -2px 2px 10px rgba(0,0,0,0.2);
            z-index: 1000;
            transition: right 0.3s;
        }}
        .sidebar-toggle:hover {{
            background: #7c3aed;
        }}
        .question-sidebar {{
            position: fixed;
            right: -30%;
            top: 0;
            width: 30%;
            height: 100%;
            background: white;
            box-shadow: -2px 0 10px rgba(0,0,0,0.1);
            z-index: 1001;
            transition: right 0.3s ease;
            display: flex;
            flex-direction: column;
            border-left: 1px solid #e2e8f0;
        }}
        .question-sidebar.open {{
            right: 0;
        }}
        .sidebar-header {{
            padding: 16px;
            background: #f8fafc;
            border-bottom: 1px solid #e2e8f0;
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-weight: 600;
        }}
        .sidebar-header button {{
            background: none;
            border: none;
            font-size: 18px;
            cursor: pointer;
            color: #64748b;
        }}
        .sidebar-header button:hover {{
            color: #334155;
        }}
        .sidebar-content {{
            flex: 1;
            overflow-y: auto;
            padding: 12px;
        }}
        .sidebar-item {{
            padding: 12px;
            margin-bottom: 8px;
            background: #f8fafc;
            border-radius: 8px;
            cursor: pointer;
            transition: background 0.2s;
            border: 1px solid #e2e8f0;
            word-break: break-word;
        }}
        .sidebar-item:hover {{
            background: #e2e8f0;
        }}
        {math_styles}
        {code_block_styles}
        {mermaid_styles}
        /* 分支控件样式 */
        {branch_control_style}
        ::-webkit-scrollbar {{
            width: 8px;
        }}
        ::-webkit-scrollbar-track {{
            background: #f1f5f9;
            border-radius: 4px;
        }}
        ::-webkit-scrollbar-thumb {{
            background: #cbd5e1;
            border-radius: 4px;
        }}
        ::-webkit-scrollbar-thumb:hover {{
            background: #94a3b8;
        }}
        @media (max-width: 600px) {{
            body {{
                padding: 0;
            }}
            ul, ol {{
                padding-left: 1em;
            }}
            li {{
                margin-bottom: 0.3em;
            }}
            .container {{
                border-radius: 12px;
            }}
            .header {{
                padding: 20px;
            }}
            .header h1 {{
                font-size: 20px;
            }}
            .meta-info {{
                gap: 8px;
            }}
            .meta-item {{
                padding: 2px 8px;
                font-size: 12px;
            }}
            .conversation-container {{
                padding: 10px;
            }}
            .message {{
                margin-bottom: 15px;
            }}
            .avatar {{
                width: 32px;
                height: 32px;
                font-size: 16px;
                margin-right: 8px;
            }}
            .user-message .avatar {{
                margin-left: 8px;
                margin-right: 0;
            }}
            .bubble {{
                padding: 12px;
                min-width: 87%;
                max-width: 87%;
            }}
            .user-bubble {{
                padding: 12px;
                min-width: 0;
                max-width: 87%;
            }}
            .sender {{
                font-size: 13px;
            }}
            .sender-header {{
                flex-direction: row;
                justify-content: space-between;
                align-items: center;
                gap: 8px;
            }}
            .toggle-btn {{
                min-width: auto;
                padding: 2px 8px;
                font-size: 11px;
            }}
            .content {{
                font-size: 14px;
            }}
            .file-item {{
                padding: 8px;
            }}
            .file-icon {{
                font-size: 18px;
                margin-right: 8px;
            }}
            .file-name {{
                font-size: 13px;
            }}
            .file-preview {{
                font-size: 11px;
            }}
            .think-content {{
                padding: 12px;
                font-size: 13px;
            }}
            .result-index {{
                margin-bottom: 4px;
            }}
            .result-meta {{
                flex-wrap: wrap;
            }}
            .result-url {{
                max-width: 100%;
                white-space: normal;
                word-break: break-all;
            }}
            .modern-table th,
            .modern-table td {{
                padding: 8px 10px;
                font-size: 12px;
            }}
            .question-sidebar {{
                width: 80%;
                right: -80%;
            }}
            .sidebar-toggle {{
                width: 30px;
                height: 50px;
                font-size: 20px;
            }}
            .math-block {{
                padding: 0.8em;
                font-size: 0.9em;
            }}
            .math-inline {{
                font-size: 1em;
            }}
            pre {{
                font-size: 0.8em;
                padding: 0.8em;
            }}
            .footer {{
                padding: 15px;
                font-size: 12px;
            }}
            .path-info {{
                flex-direction: column;
                align-items: flex-start;
                gap: 8px;
            }}
        }}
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
                <div class="meta-item" style="max-width: 400px; overflow: hidden;">
                    <i class="fas fa-hashtag"></i>
                    <span title="{conv.get('id', '')}">{conv.get('id', '')}</span>
                </div>
                {f'<div class="meta-item"><i class="fas fa-route"></i><span>对话分支</span></div>' if has_branches(mapping) else ''}
            </div>
        </div>

        <div class="conversation-container" id="conversation-container">
            <!-- 动态填充 -->
            <div class="no-messages" id="loading-placeholder">加载中...</div>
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
            <p>生成于 {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} | DeepSeek对话导出工具（分支增强版）</p>
        </div>
    </div>

    {katex_js}
    {mermaid_script}

    <script>
        // ---------- 嵌入数据 ----------
        var conversationNodes = {nodes_json};
        var rootChildren = {root_children_json};
        var initialPath = {initial_path_json};

        // ---------- 辅助函数 ----------
        function findLatestPathFromNode(startNodeId) {{
            var path = [startNodeId];
            var current = startNodeId;
            while (true) {{
                var node = conversationNodes[current];
                if (!node || !node.children || node.children.length === 0) break;
                // 选择时间戳最新的子节点
                var children = node.children;
                var latestChild = children[0];
                var latestTime = conversationNodes[latestChild].timestamp;
                for (var i = 1; i < children.length; i++) {{
                    var child = children[i];
                    var time = conversationNodes[child].timestamp;
                    if (time > latestTime) {{
                        latestChild = child;
                        latestTime = time;
                    }}
                }}
                path.push(latestChild);
                current = latestChild;
            }}
            return path;
        }}

        function getParentNodeId(nodeId) {{
            return conversationNodes[nodeId] ? conversationNodes[nodeId].parent : null;
        }}

        function getNodeIndexInParent(nodeId) {{
            var parentId = getParentNodeId(nodeId);
            if (!parentId) {{
                // 根的直接孩子，从rootChildren中找
                return rootChildren.indexOf(nodeId);
            }}
            var parent = conversationNodes[parentId];
            if (parent && parent.children) {{
                return parent.children.indexOf(nodeId);
            }}
            return -1;
        }}

        // ---------- 渲染当前路径 ----------
        function renderPath(path) {{
            var container = document.getElementById('conversation-container');
            container.innerHTML = ''; // 清空

            if (!path || path.length === 0) {{
                container.innerHTML = '<p class="no-messages">暂无对话内容</p>';
                updateSidebar([]);
                return;
            }}

            // 依次插入每个节点的消息
            path.forEach(function(nodeId) {{
                var node = conversationNodes[nodeId];
                if (node && node.rendered) {{
                    node.rendered.forEach(function(html) {{
                        container.insertAdjacentHTML('beforeend', html);
                    }});
                }}
            }});

            // 更新侧边栏
            updateSidebar(path);

            // 添加分支控件
            addBranchControls(path);

            // 重新渲染数学公式
            if (typeof renderMathInElement !== 'undefined') {{
                renderMathInElement(document.body, {{
                    delimiters: [
                        {{left: '\\\\(', right: '\\\\)', display: false}},
                        {{left: '\\\\[', right: '\\\\]', display: true}},
                        {{left: '$$', right: '$$', display: true}},
                        {{left: '$', right: '$', display: false}}
                    ],
                    ignoredClasses: ['no-math'],
                    throwOnError: false,
                    strict: false
                }});
            }}

            // 重新渲染Mermaid
            if (typeof renderAllMermaid === 'function') {{
                renderAllMermaid();
            }}
        }}

        // ---------- 添加分支切换控件 ----------
        function addBranchControls(path) {{
            path.forEach(function(nodeId, index) {{
                var node = conversationNodes[nodeId];
                if (!node) return;
                var parentId = getParentNodeId(nodeId);
                var childrenList = parentId ? (conversationNodes[parentId] ? conversationNodes[parentId].children : null) : rootChildren;
                if (childrenList && childrenList.length > 1) {{
                    // 当前节点在父节点中的位置
                    var currentIdx = childrenList.indexOf(nodeId);
                    var total = childrenList.length;
                    if (currentIdx === -1) return; // 异常

                    // 找到该节点的第一个消息气泡
                    var firstMsg = document.querySelector(`.message[data-node-id="${{nodeId}}"]`);
                    if (!firstMsg) return;
                    var bubble = firstMsg.querySelector('.bubble, .user-bubble');
                    if (!bubble) return;

                    // 创建控件
                    var control = document.createElement('div');
                    control.className = 'branch-control';

                    // 左箭头
                    var leftBtn = document.createElement('button');
                    leftBtn.innerHTML = '←';
                    leftBtn.className = currentIdx === 0 ? 'disabled' : '';
                    leftBtn.disabled = currentIdx === 0;
                    leftBtn.addEventListener('click', function(e) {{
                        e.stopPropagation();
                        if (currentIdx === 0) return;
                        var newChildId = childrenList[currentIdx - 1];
                        // 新路径 = 前缀 + 从新节点开始的最新路径
                        var prefix = path.slice(0, index); // 不包含当前节点？应该包含当前节点之前的，但不包含当前节点？当前节点将被替换
                        // 实际上应该保留当前节点之前的节点，然后从当前节点的父节点切换到新分支，当前节点及其之后被替换
                        // 当前节点在路径中的位置是index，我们需要保留path[0..index-1]，然后加上新节点及其后续
                        var newPath = path.slice(0, index); // 前缀（不含当前节点）
                        newPath.push(newChildId);
                        var following = findLatestPathFromNode(newChildId);
                        // 如果following包含起始节点（已加），需去除重复
                        if (following[0] === newChildId) {{
                            following = following.slice(1);
                        }}
                        newPath = newPath.concat(following);
                        renderPath(newPath);
                    }});

                    // 当前序号显示
                    var span = document.createElement('span');
                    span.textContent = `${{currentIdx+1}}/${{total}}`;

                    // 右箭头
                    var rightBtn = document.createElement('button');
                    rightBtn.innerHTML = '→';
                    rightBtn.className = currentIdx === total-1 ? 'disabled' : '';
                    rightBtn.disabled = currentIdx === total-1;
                    rightBtn.addEventListener('click', function(e) {{
                        e.stopPropagation();
                        if (currentIdx === total-1) return;
                        var newChildId = childrenList[currentIdx + 1];
                        var newPath = path.slice(0, index);
                        newPath.push(newChildId);
                        var following = findLatestPathFromNode(newChildId);
                        if (following[0] === newChildId) {{
                            following = following.slice(1);
                        }}
                        newPath = newPath.concat(following);
                        renderPath(newPath);
                    }});

                    control.appendChild(leftBtn);
                    control.appendChild(span);
                    control.appendChild(rightBtn);
                    bubble.appendChild(control);
                }}
            }});
        }}

        // ---------- 更新侧边栏 ----------
        function updateSidebar(path) {{
            var sidebarContent = document.getElementById('sidebarContent');
            if (!sidebarContent) return;
            var userMessages = [];
            path.forEach(function(nodeId) {{
                var node = conversationNodes[nodeId];
                if (node && node.is_user && node.preview) {{
                    userMessages.push({{id: 'user-msg-' + nodeId, text: node.preview}});
                }}
            }});
            if (userMessages.length === 0) {{
                sidebarContent.innerHTML = '<p style="color:#999; text-align:center;">暂无用户提问</p>';
            }} else {{
                var html = '';
                userMessages.forEach(function(item) {{
                    html += `<div class="sidebar-item" data-id="${{item.id}}">${{item.text}}</div>`;
                }});
                sidebarContent.innerHTML = html;
                // 绑定点击滚动
                sidebarContent.querySelectorAll('.sidebar-item').forEach(function(item) {{
                    item.addEventListener('click', function() {{
                        var id = this.getAttribute('data-id');
                        var target = document.getElementById(id);
                        if (target) {{
                            target.scrollIntoView({{behavior: 'smooth', block: 'center'}});
                            target.style.transition = 'background 0.3s';
                            target.style.background = '#fef9c3';
                            setTimeout(function() {{
                                target.style.background = '';
                            }}, 1000);
                        }}
                        // 移动端自动关闭侧边栏
                        if (window.innerWidth <= 768) {{
                            document.getElementById('questionSidebar').classList.remove('open');
                        }}
                    }});
                }});
            }}
        }}

        // ---------- 事件委托处理折叠按钮和代码复制 ----------
        document.addEventListener('click', function(e) {{
            // 折叠按钮
            var toggleBtn = e.target.closest('.toggle-btn');
            if (toggleBtn) {{
                var targetId = toggleBtn.getAttribute('data-target');
                var target = document.getElementById(targetId);
                var currentState = toggleBtn.getAttribute('data-state');
                if (currentState === 'collapsed') {{
                    target.classList.remove('collapsed');
                    target.classList.add('expanded');
                    target.style.display = 'block';
                    toggleBtn.setAttribute('data-state', 'expanded');
                    toggleBtn.querySelector('.toggle-icon').style.transform = 'rotate(180deg)';
                    if (targetId.startsWith('think')) {{
                        toggleBtn.innerHTML = '<span class="toggle-icon">▲</span> 收起思考';
                    }} else if (targetId.startsWith('search')) {{
                        toggleBtn.innerHTML = '<span class="toggle-icon">▲</span> 收起结果';
                    }}
                }} else {{
                    target.classList.remove('expanded');
                    target.classList.add('collapsed');
                    target.style.display = 'none';
                    toggleBtn.setAttribute('data-state', 'collapsed');
                    toggleBtn.querySelector('.toggle-icon').style.transform = 'rotate(0deg)';
                    if (targetId.startsWith('think')) {{
                        toggleBtn.innerHTML = '<span class="toggle-icon">▼</span> 展开思考';
                    }} else if (targetId.startsWith('search')) {{
                        var resultCount = target.querySelectorAll('.search-result').length;
                        toggleBtn.innerHTML = '<span class="toggle-icon">▼</span> 显示' + resultCount + '个结果';
                    }}
                }}
                return;
            }}

            // 代码复制按钮
            var copyBtn = e.target.closest('.copy-code-btn');
            if (copyBtn) {{
                e.stopPropagation();
                var wrapper = copyBtn.closest('.code-block-wrapper');
                if (!wrapper) return;
                var codeElement = wrapper.querySelector('code');
                var code = codeElement.textContent;
                navigator.clipboard.writeText(code).then(function() {{
                    var originalText = copyBtn.textContent;
                    copyBtn.textContent = '✓ 已复制';
                    setTimeout(function() {{
                        copyBtn.textContent = originalText;
                    }}, 2000);
                }}).catch(function(err) {{
                    console.error('复制失败:', err);
                    alert('复制失败，请手动选择代码后按 Ctrl+C');
                }});
                return;
            }}
        }});

        // ---------- 侧边栏开关 ----------
        document.addEventListener('DOMContentLoaded', function() {{
            var toggleBtn = document.getElementById('sidebarToggle');
            var sidebar = document.getElementById('questionSidebar');
            var closeBtn = document.getElementById('closeSidebar');
            if (toggleBtn && sidebar && closeBtn) {{
                toggleBtn.addEventListener('click', function() {{
                    sidebar.classList.toggle('open');
                }});
                closeBtn.addEventListener('click', function() {{
                    sidebar.classList.remove('open');
                }});
                document.addEventListener('click', function(e) {{
                    if (!sidebar.contains(e.target) && !toggleBtn.contains(e.target) && sidebar.classList.contains('open')) {{
                        sidebar.classList.remove('open');
                    }}
                }});
            }}

            // 初始渲染
            if (initialPath && initialPath.length > 0) {{
                renderPath(initialPath);
            }} else {{
                document.getElementById('conversation-container').innerHTML = '<p class="no-messages">暂无对话内容</p>';
            }}
        }});
    </script>
</body>
</html>'''

    return filename, html_content


# ---------- 导出函数（同原代码） ----------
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
    generate_index_page(exported_files, output_dir)
    print(f"\n完成! 已导出 {len(exported_files)} 个对话到 '{output_dir}' 目录")
    print(f"索引文件: {os.path.join(output_dir, 'index.html')}")


from indexPage import generate_index_page


if __name__ == "__main__":
    json_files = glob.glob("*.json")
    if not json_files:
        print("错误: 当前目录下没有找到JSON文件")
    else:
        json_file = json_files[0]
        export_conversations(json_file)
    print("\n分支增强版说明:")
    print("• 每个对话页面支持动态分支切换，在多分支节点右上角显示 < a/b > 按钮")
    print("• 默认打开最新消息所在分支")
    print("• 切换分支时下方内容实时更新，侧边栏提问列表同步变化")
    print("• 保留原有所有功能：数学公式、代码块、表格、Mermaid、搜索折叠等")