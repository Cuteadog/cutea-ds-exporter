# notice:
# .a.b -> <div class="a b"></div>
# .a .b -> <div class="a"><div class="b"></div></div>

# message>avatar=bubble>sender=content>user-text

# 基础样式
basic_styles = '''
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
                font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
            }

            body {
                background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
                min-height: 100vh;
                padding: 20px;
                color: #333;
            }

            .container {
                max-width: 1000px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
                overflow: hidden;
                border: 1px solid #e1e8f0;
            }

            .header {
                background: linear-gradient(90deg, #4f46e5, #7c3aed);
                color: white;
                padding: 25px 30px;
                border-bottom: 1px solid rgba(255, 255, 255, 0.1);
            }

            .header h1 {
                font-size: 24px;
                font-weight: 600;
                margin-bottom: 5px;
                display: flex;
                align-items: center;
                gap: 10px;
                color: white;
            }

            .meta-info {
                display: flex;
                gap: 20px;
                font-size: 14px;
                opacity: 0.9;
                margin-top: 10px;
                flex-wrap: wrap;
            }

            .meta-item {
                display: flex;
                align-items: center;
                gap: 5px;
                background: rgba(255, 255, 255, 0.1);
                padding: 4px 10px;
                border-radius: 12px;
            }

            .conversation-container {
                display: block;
                padding: 30px;
            }

            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(10px); }
                to { opacity: 1; transform: translateY(0); }
            }

            /* message>avatar=bubble>sender=content */
            .message {
                display: flex;
                margin-bottom: 25px;
                animation: fadeIn 0.4s ease-out;
            }

            .avatar {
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
            }

            .bubble {
                background: #f8fafc;
                border-radius: 18px;
                padding: 18px;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
                border: 1px solid #e2e8f0;
                min-width: 85%;
                max-width: 85%;
            }

            .sender {
                font-weight: 600;
                font-size: 14px;
                margin-bottom: 8px;
                color: #4f46e5;
            }

            .content {
                line-height: 1.6;
                font-size: 15px;
            }

            .footer {
                padding: 20px 30px;
                text-align: center;
                color: #64748b;
                font-size: 14px;
                border-top: 1px solid #e2e8f0;
                background: #f8fafc;
            }

            .no-messages {
                text-align: center;
                padding: 40px;
                color: #94a3b8;
                font-style: italic;
            }
            
            @media (max-width: 600px) {
                body {
                    padding: 0;
                }
                ul, ol {
                    padding-left: 1em;      /* 列表缩进减半 */
                }
                li {
                    margin-bottom: 0.3em;   /* 调整列表间距 */
                }

                .container {
                    border-radius: 12px;
                }

                .header {
                    padding: 20px;
                }
                .header h1 {
                    font-size: 20px;
                }

                .meta-info {
                    gap: 8px;
                }
                .meta-item {
                    padding: 2px 8px;
                    font-size: 12px;
                }

                .conversation-container {
                    padding: 10px;
                }
                .message {
                    margin-bottom: 15px;
                }
                .avatar {
                    width: 32px;
                    height: 32px;
                    font-size: 16px;
                    margin-right: 8px;
                }
                .bubble {
                    padding: 12px;
                    min-width: 87%;
                    max-width: 87%;
                }
                .sender {
                    font-size: 13px;
                }
                .content {
                    font-size: 14px;
                }
                
                .footer {
                    padding: 15px;
                    font-size: 12px;
                }
            }
            '''

# 滚动条样式
scrollbar_styles = '''
            ::-webkit-scrollbar {
                width: 8px;
            }
        
            ::-webkit-scrollbar-track {
                background: #f1f5f9;
                border-radius: 4px;
            }
        
            ::-webkit-scrollbar-thumb {
                background: #cbd5e1;
                border-radius: 4px;
            }
        
            ::-webkit-scrollbar-thumb:hover {
                background: #94a3b8;
            }
            '''

# 消息样式
request_styles = '''
            .user-message {
                flex-direction: row-reverse;
            }
            
            .user-message .avatar {
                background: linear-gradient(135deg, #3b82f6, #1d4ed8);
                margin-left: 15px;
                margin-right: 0;
            }
            
            .user-bubble {
                background: linear-gradient(135deg, #3b82f6, #1d4ed8);
                border-radius: 18px;
                padding: 18px;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
                border: 1px solid #e2e8f0;
                min-width: 0;
                max-width: 85%;
                color: white;
                border-top-right-radius: 5px;
            }
            
            .user-message .sender {
                color: rgba(255, 255, 255, 0.9);
            }
            
            .message-time {
                color: #d8e5ed;
                font-size: 12px;
                font-weight: normal;
                margin-left: 8px;
                opacity: 0.8;
            }
            
            .user-message .content {
                color: rgba(255, 255, 255, 0.95);
                word-wrap: break-word;
            }

            .user-text {
                margin-bottom: 12px;
            }
            
            /* files>header>item>icon=info>name(info无样式) */
            .user-files {
                margin-top: 15px;
                border-top: 1px dashed rgba(255, 255, 255, 0.3);
                padding-top: 15px;
            }

            .user-message .files-header {
                color: rgba(255, 255, 255, 0.8);
                font-size: 13px;
                margin-bottom: 10px;
                opacity: 0.9;
            }
            
            .file-item {
                display: flex;
                align-items: center;
                padding: 10px;
                background: rgba(255, 255, 255, 0.1);
                border-radius: 8px;
                margin-bottom: 8px;
                border: 1px solid rgba(255, 255, 255, 0.2);
            }

            .file-item:last-child {
                margin-bottom: 0;
            }

            .file-icon {
                font-size: 20px;
                margin-right: 12px;
                opacity: 0.9;
            }

            .user-message .file-name {
                color: rgba(255, 255, 255, 0.95);
                font-weight: 500;
            }
            
            @media (max-width: 600px) {
                .user-message .avatar {
                    margin-left: 8px;
                }
                .user-bubble {
                    padding: 12px;
                    min-width: 0;
                    max-width: 87%;
                }
                
                .file-item {
                    padding: 8px;
                }
                .file-icon {
                    font-size: 18px;
                    margin-right: 8px;
                }
                .file-name {
                    font-size: 13px;
                }
            }
            '''
s_and_t_styles = '''
            /* 添加一个容器来确保内容不会超出 */
            .think-content > *, .search-results > * {
                max-width: 100%;
                overflow-wrap: break-word;
            }

            .think .avatar {
                background: linear-gradient(135deg, #6b7280, #4b5563);
            }
            .search .avatar {
                background: linear-gradient(135deg, #10b981, #059669);
            }

            .sender-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                min-height: 24px;
            }
            .sender-header .sender {
                color: #6b7280;
            }
            .toggle-btn {
                transition: all 0.2s;       /* 监听事件 */
                cursor: pointer;
                background: rgba(124, 58, 237, 0.1);
                color: #7c3aed;
                border: 1px solid rgba(124, 58, 237, 0.3);
                padding: 4px 14px;
                border-radius: 12px;
                font-size: 12px;
                display: flex;
                gap: 5px;
                justify-content: center;    /* 内容水平居中 */
                white-space: nowrap;        /* 防止文字换行 */
                box-sizing: border-box;     /* 确保padding不改变宽度 */
            }
            .toggle-btn:hover {
                background: rgba(124, 58, 237, 0.2);
            }

            .think-content, .search-results {
                transition: all 0.3s ease-out;
                overflow: hidden;
                overflow-wrap: break-word;
                max-width: 100%;
            }
            .think-content.collapsed, .search-results.collapsed {
                display: none;
            }
            .think-content.expanded, .search-results.expanded {
                display: block;
            }

            .think-content {
                line-height: 1.6;
                background: #f1f5f9;
                border-radius: 10px;
                padding: 15px;
                margin-top: 10px;
                font-size: 14px;
                color: #475569;
                border-left: 4px solid #94a3b8;
                max-height: none !important;
            }

            .search-stats {
                font-size: 13px;
                color: #64748b;
                margin-bottom: 10px;
                padding-bottom: 8px;
                border-bottom: 1px solid #e2e8f0;
            }
            .search-result {
                display: flex;
                padding: 12px 0;
                border-bottom: 1px solid #f1f5f9;
            }
            .search-result:last-child {
                border-bottom: none;
            }
            .result-index {
                font-size: 14px;
                color: #94a3b8;
                margin-right: 12px;
                min-width: 20px;
                font-weight: 600;
            }
            .result-main {
                flex: 1;
            }
            .result-title {
                margin-bottom: 6px;
            }
            .result-title a {
                color: #1d4ed8;
                text-decoration: none;
                font-weight: 600;
                font-size: 15px;
                line-height: 1.4;
            }
            .result-title a:hover {
                text-decoration: underline;
            }
            .result-meta {
                display: flex;
                align-items: center;
                gap: 10px;
                font-size: 12px;
            }
            .result-domain {
                background: #e0e7ff;
                color: #4f46e5;
                padding: 2px 8px;
                border-radius: 10px;
                font-weight: 500;
            }
            .result-url {
                color: #64748b;
                text-decoration: none;
                font-family: monospace;
                max-width: 300px;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
            }
            .result-url:hover {
                color: #1d4ed8;
                text-decoration: underline;
            }
            
            .citation-link {
                text-decoration: none;
                color: #6b7280;
                font-weight: bold;
                margin: 0 2px;
            }
            .citation-link:hover {
                text-decoration: underline;
            }
            
            @media (max-width: 600px) {
                .sender-header {
                    flex-direction: row;
                    justify-content: space-between;
                    align-items: center;
                    gap: 8px;
                }
                .toggle-btn {
                    min-width: auto;
                    padding: 2px 8px;
                    font-size: 11px;
                }

                .think-content {
                    padding: 12px;
                    font-size: 13px;
                }

                .result-index {
                    margin-bottom: 4px;
                }
                .result-meta {
                    flex-wrap: wrap;
                }
                .result-url {
                    max-width: 100%;
                    white-space: normal;
                    word-break: break-all;
                }
            }
            '''

# 数学公式和Markdown样式
math_styles = '''
            .math-inline {
                font-size: 1.1em;
                background-color: #f8f9fa;
                padding: 2px 4px;
                border-radius: 4px;
                border: 1px solid #dee2e6;
                font-family: "KaTeX_Math", "Times New Roman", serif;
            }
            
            .math-block {
                max-width: 100%;
                text-align: center;
                margin: 1.5em 0;
                padding: 1em;
                background-color: #f8f9fa;
                border-radius: 8px;
                border: 1px solid #dee2e6;
                overflow-x: auto;
            }
            
            .katex-display {
                margin: 1em 0 !important;
                padding: 0.5em !important;
                overflow-x: auto;
            }
            
            pre {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 6px;
                padding: 1em;
                overflow-x: auto;
                font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
                font-size: 0.9em;
                white-space: pre;
                max-width: 100%;
            }
            
            code {
                background-color: #f8f9fa;
                padding: 2px 0px;
                border-radius: 4px;
                font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
                font-size: 0.9em;
                border: 1px solid #e9ecef;
            }
            
            blockquote {
                border-left: 4px solid #4f46e5;
                padding-left: 1em;
                margin: 1em 0;
                color: #6b7280;
                font-style: italic;
                background-color: #f9fafb;
                padding: 1em;
                border-radius: 0 8px 8px 0;
                word-wrap: break-word;
                white-space: normal;
            }
            
            h1, h2, h3, h4, h5, h6 {
                color: #1f2937;
                margin-top: 1.5em;
                margin-bottom: 0.5em;
                font-weight: 600;
            }
            
            h1 { font-size: 1.8em; border-bottom: 2px solid #e5e7eb; padding-bottom: 0.3em; }
            h2 { font-size: 1.5em; border-bottom: 1px solid #e5e7eb; padding-bottom: 0.2em; }
            h3 { font-size: 1.3em; }
            h4 { font-size: 1.1em; }
            h5 { font-size: 1em; }
            h6 { font-size: 0.9em; }
            
            ul, ol {
                padding-left: 2em;
                margin: 1em 0;
                white-space: normal;
            }
            
            li {
                margin-bottom: 0.5em;
                line-height: 1.6;
                white-space: normal;
            }
            
            strong {
                color: #1e40af;
                font-weight: 600;
            }
            
            em {
                color: #7c3aed;
                font-style: italic;
            }
            
            del {
                color: #9ca3af;
                text-decoration: line-through;
            }
            
            p {
                margin-bottom: 1em;
                line-height: 1.6;
            }
            
            .content h1, .content h2, .content h3 {
                margin-top: 1em;
            }
            
            .table-container {
                max-width: 100%;
                overflow-x: auto;
                margin: 15px 0;
                border-radius: 8px;
                border: 1px solid #e2e8f0;
            }
            
            .modern-table {
                width: 100%;
                border-collapse: collapse;
                font-size: 14px;
            }
            
            .modern-table th {
                background: #f8fafc;
                padding: 12px 15px;
                text-align: left;
                font-weight: 600;
                color: #334155;
                border-bottom: 2px solid #e2e8f0;
            }
            
            .modern-table td {
                padding: 12px 15px;
                border-bottom: 1px solid #f1f5f9;
                color: #475569;
            }
            
            .modern-table tr:hover {
                background: #f8fafc;
            }
            
            .modern-table tr:last-child td {
                border-bottom: none;
            }

            @media (max-width: 600px) {
                .modern-table th,
                .modern-table td {
                    padding: 8px 10px;
                    font-size: 12px;
                }


                .math-block {
                    padding: 0.8em;
                    font-size: 0.9em;
                }

                .math-inline {
                    font-size: 1em;
                }

                pre {
                    font-size: 0.8em;
                    padding: 0.8em;
                }
            }
            '''

# 代码块样式
code_block_styles = '''
            /* 代码块包装器 */
            .code-block-wrapper {
                margin: 1.5em 0;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                overflow: hidden;
                background: #f8fafc;
            }
            
            /* 代码块顶栏 */
            .code-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                padding: 6px 12px;
                background: #f1f5f9;
                border-bottom: 1px solid #e2e8f0;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 0.9em;
            }
            
            .code-lang {
                color: #334155;
                font-weight: 500;
                text-transform: lowercase;
            }
            
            .copy-code-btn {
                transition: background 0.2s;
                cursor: pointer;
                background: transparent;
                border: none;
                color: #4f46e5;
                font-size: 0.9em;
                padding: 4px 12px;
                border-radius: 4px;
            }
            .copy-code-btn:hover {
                background: #e2e8f0;
            }
            
            /* 代码块专用 pre 样式 */
            .code-block-wrapper pre {
                margin: 0;
                border: none;
                border-radius: 0;
                background: transparent;
            }
            
            /* 适配移动端 */
            @media (max-width: 600px) {
                .code-header {
                    padding: 4px 8px;
                    font-size: 0.8em;
                }
                .copy-code-btn {
                    padding: 2px 8px;
                }
            }
            '''

# Mermaid样式
mermaid_styles = '''
            /* 隐藏 Mermaid 自动生成的错误元素 */
            div[id^="dmermaid-"] {
                width: 0;
                height: 0;
                overflow: hidden;
                opacity: 0;
                pointer-events: none;
            }
            
            /* 图表容器 */
            .mermaid-container {
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                margin: 1.5em 0;
                background: #f8fafc;
                width: 100%;
                height: 500px;
                display: flex;
                flex-direction: column;
            }
            
            /* 控制栏 */
            .mermaid-controls {
                padding: 8px 12px;
                background: #f1f5f9;
                border-bottom: 1px solid #e2e8f0;
                display: flex;
                justify-content: space-between;
                align-items: center;
                flex-shrink: 0;
            }
            
            .control-left, .control-right {
                display: flex;
                gap: 8px;
            }
            
            .mermaid-controls button {
                cursor: pointer;
                padding: 4px 12px;
                font-size: 12px;
                border: 1px solid #cbd5e1;
                background: white;
                border-radius: 4px;
            }
            
            .mermaid-controls button:hover {
                background: #e2e8f0;
            }
            
            .mermaid-controls button.active {
                background: #3b82f6;
                color: white;
                border-color: #2563eb;
            }
            
            /* 内容区域（占据剩余空间） */
            .mermaid-content-area {
                flex: 1;
                display: flex;
                min-height: 0;
            }
            
            /* SVG 包装层：支持触摸手势和滚动 */
            .mermaid-svg-wrapper {
                flex: 1;
                overflow: auto;
                padding: 16px;
                display: flex;
                justify-content: center;
                align-items: center;
                background: white;
                touch-action: none;        /* 阻止浏览器手势干扰 */
            }
            
            .mermaid-svg-wrapper svg {
                transition: transform 0.2s ease;
                cursor: grab;
                user-select: none;
                width: auto !important;
                height: auto !important;
                display: block;
                max-width: 100%;
                max-height: 100%;
                transform-origin: 0 0;
            }
            
            .mermaid-svg-wrapper svg:active {
                cursor: grabbing;
            }
            
            /* 代码包装层 */
            .mermaid-code-wrapper {
                flex: 1;
                overflow: auto;
                background: white;
                padding: 16px;
                display: none;
            }
            
            .mermaid-code {
                margin: 0;
                font-family: 'SF Mono', Monaco, 'Cascadia Code', 'Roboto Mono', monospace;
                font-size: 14px;
                line-height: 1.5;
                white-space: pre-wrap;
                word-break: break-word;
                color: #1e293b;
            }
            
            /* 错误叠加容器 */
            .mermaid-fallback-container {
                position: relative;
                margin: 1.5em 0;
                border-radius: 4px;
                overflow: hidden;
            }
            
            .mermaid-error-background {
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                pointer-events: none;
                opacity: 0.3;
                display: flex;
                align-items: center;
                justify-content: center;
            }
            
            .mermaid-error-background > div {
                display: flex;
                align-items: center;
                gap: 8px;
                padding: 10px;
                background: #ffeeee;
                border: 1px solid #ffaaaa;
                border-radius: 4px;
                font-family: sans-serif;
            }
            
            .mermaid-fallback {
                position: relative;
                background: rgba(255, 255, 255, 0.9);
                border: 1px solid #ccc;
                padding: 10px;
                font-family: monospace;
                white-space: pre-wrap;
                text-align: left;
                font-size: 14px;
                border-radius: 4px;
                margin: 0;
                z-index: 1;
            }
            
            /* 移动端适配 */
            @media (max-width: 600px) {
                .mermaid-container {
                    height: 400px;  /* 固定高度 */
                }
            
                /* 隐藏按钮文字，只显示图标 */
                .mermaid-controls .btn-label {
                    display: none;
                }
            
                /* 调整按钮间距和内边距 */
                .mermaid-controls button {
                    padding: 4px 8px;
                    font-size: 14px;
                }
            
                .control-right {
                    gap: 4px;
                }
            
                /* 重置图标稍微调大一点 */
                .zoom-reset .btn-icon {
                    font-size: 16px;
                    line-height: 1;
                }
            }
            '''

# 提问侧边栏样式
sidebar_styles = '''
            .sidebar-toggle {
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
            }
            .sidebar-toggle:hover {
                background: #7c3aed;
            }
            
            .question-sidebar {
                transition: right 0.3s ease;
                position: fixed;
                right: -30%;  /* 初始隐藏 */
                top: 0;
                width: 30%;
                height: 100%;
                background: white;
                box-shadow: -2px 0 10px rgba(0,0,0,0.1);
                z-index: 1001;
                display: flex;
                flex-direction: column;
                border-left: 1px solid #e2e8f0;
            }
            .question-sidebar.open {
                right: 0;
            }
        
            .sidebar-header {
                padding: 16px;
                background: #f8fafc;
                border-bottom: 1px solid #e2e8f0;
                display: flex;
                justify-content: space-between;
                align-items: center;
                font-weight: 600;
            }
            .sidebar-header button {
                cursor: pointer;
                background: none;
                border: none;
                font-size: 18px;
                color: #64748b;
            }
            .sidebar-header button:hover {
                color: #334155;
            }
        
            .sidebar-content {
                flex: 1;
                overflow-y: auto;
                padding: 12px;
            }
        
            .sidebar-item {
                transition: background 0.2s;
                cursor: pointer;
                padding: 12px;
                margin-bottom: 8px;
                background: #f8fafc;
                border-radius: 8px;
                border: 1px solid #e2e8f0;
                word-break: break-word;
            }
            .sidebar-item:hover {
                background: #e2e8f0;
            }
            
            @media (max-width: 600px) {
                .question-sidebar {
                    width: 80%;
                    right: -80%;
                }
                .sidebar-toggle {
                    width: 30px;
                    height: 50px;
                    font-size: 20px;
                }
            }
            '''


all_styles = basic_styles + scrollbar_styles + sidebar_styles + request_styles + s_and_t_styles + math_styles + code_block_styles + mermaid_styles