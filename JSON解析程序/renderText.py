import re
import html
import random

def extract_code_blocks(content):
    """
    将内容中的代码块（```...```）提取出来，替换为占位符 __CODE_BLOCK_i__。
    返回处理后的内容和代码块列表，每个代码块为 (lang, code) 元组。
    """
    lines = content.split('\n')
    new_lines = []
    code_blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        # 允许行首有空格
        if line.lstrip().startswith('```'):
            # 计算前导空格
            leading_spaces = line[:len(line) - len(line.lstrip())]
            # 提取语言（如果有）
            stripped = line.lstrip()
            lang = stripped[3:].strip()
            code_lines = []
            i += 1
            # 收集代码内容，直到遇到结束的 ```
            while i < len(lines) and not lines[i].lstrip().startswith('```'):
                code_lines.append(lines[i])
                i += 1
            # 跳过结束行（如果存在）
            if i < len(lines):
                i += 1
            code = '\n'.join(code_lines)
            code_blocks.append((lang, code))
            # 占位符行保留前导空格
            new_lines.append(leading_spaces + f'__CODE_BLOCK_{len(code_blocks) - 1}__')
        else:
            new_lines.append(line)
            i += 1
    return '\n'.join(new_lines), code_blocks


def process_math_formulas(content, rand_suffix):
    """
    处理数学公式，将LaTeX格式转换为HTML显示格式。
    使用前后空白断言，避免误判描述性文本中的定界符。
    """
    # 块级公式 $$...$$，要求前后是空白或行首行尾
    content = re.sub(r'(?<!\S)\$\$(.*?)\$\$(?!\S)',
                     rf'<div class="math-block" data-math="{rand_suffix}">\\[\1\\]</div>', content, flags=re.DOTALL)
    # 块级公式 \[...\]
    content = re.sub(r'\\\[(.*?)\\]', rf'<div class="math-block" data-math="{rand_suffix}">\\[\1\\]</div>', content,
                     flags=re.DOTALL)

    # 行内公式 $...$，要求前后空白，且不跨行（不使用 DOTALL）
    content = re.sub(r'(?<!\S)\$(.*?)\$(?!\S)', rf'<span class="math-inline" data-math="{rand_suffix}">\\(\1\\)</span>',
                     content)
    # 行内公式 \(...\)
    content = re.sub(r'\\\((.*?)\\\)', rf'<span class="math-inline" data-math="{rand_suffix}">\\(\1\\)</span>', content)

    return content


def format_content(content):
    if not content:
        return ""

    # 生成随机后缀（3位十六进制）
    rand_suffix = ''.join(random.choices('0123456789abcdef', k=3))

    # ---------- 1. 保护代码块（使用逐行解析，避免被截断） ----------
    content, code_blocks = extract_code_blocks(content)

    # ---------- 2. 直接处理数学公式（生成HTML标签） ----------
    content = process_math_formulas(content, rand_suffix)

    # ---------- 3. 处理表格（将表格转换为 HTML 占位符）----------
    table_blocks = []
    lines = content.split('\n')
    result_lines = []
    i = 0
    while i < len(lines):
        line = lines[i]
        # 检测表格开始：包含 | 且下一行是分隔线
        if '|' in line and i + 1 < len(lines) and re.match(r'^\|?[\s:|-]+\|?$', lines[i + 1]):
            # 收集表格行
            table_rows = [line, lines[i + 1]]
            i += 2
            while i < len(lines) and '|' in lines[i] and not re.match(r'^\|?[\s:|-]+\|?$', lines[i]):
                table_rows.append(lines[i])
                i += 1
            # 转换为 HTML 表格（单元格内容暂不处理，后续 Markdown 会处理）
            table_html = _convert_table_to_html(table_rows, rand_suffix)
            table_blocks.append(table_html)
            result_lines.append(f'__TABLE_BLOCK_{len(table_blocks) - 1}__')
        else:
            result_lines.append(line)
            i += 1
    content = '\n'.join(result_lines)

    # ---------- 4. 处理 Markdown（生成 HTML 标签）----------
    content = process_markdown_safe(content, rand_suffix)

    # ---------- 5. 恢复表格占位符 ----------
    for i, table_html in enumerate(table_blocks):
        content = content.replace(f'__TABLE_BLOCK_{i}__', table_html)

    # ---------- 6. 恢复代码块占位符（支持 Mermaid）----------
    for i, (lang, code) in enumerate(code_blocks):
        if lang == 'mermaid':
            # Mermaid 图表使用 <pre class="mermaid"> 直接渲染
            code_html = f'<pre class="mermaid">{code}</pre>'
        else:
            # 普通代码块保持原样
            code_escaped = html.escape(code)
            lang_display = lang if lang else 'text'
            code_html = f'''
            <div class="code-block-wrapper">
                <div class="code-header">
                    <span class="code-lang">{lang_display}</span>
                    <button class="copy-code-btn">复制</button>
                </div>
                <pre><code class="language-{lang}">{code_escaped}</code></pre>
            </div>
            '''
        content = content.replace(f'__CODE_BLOCK_{i}__', code_html)

    # ---------- 7. 替换 citation 标记 ----------
    def replace_citation(match):
        num = match.group(1)
        circled = chr(9311 + int(num)) if 1 <= int(num) <= 20 else f'[{num}]'
        return f'<a href="#citation-{num}" class="citation-link">{circled}</a>'

    content = re.sub(r'\[citation:(\d+)\]', replace_citation, content)

    return content


def process_inline_markdown(text, rand_suffix):
    """
    处理内联 Markdown 语法：粗体、斜体、删除线、行内代码。
    保护占位符（__XXX__）不被误处理。
    """
    # 保护数学公式标签
    math_tag_pattern = rf'<(span|div)\s+[^>]*data-math="{rand_suffix}"[^>]*>.*?</\1>'
    math_placeholders = {}

    def save_math(m):
        tag = m.group(0)
        ph = f"__MATH_TAG_{len(math_placeholders)}__"
        math_placeholders[ph] = tag
        return ph

    text = re.sub(math_tag_pattern, save_math, text, flags=re.DOTALL)

    # 保护特定 HTML 标签（<br>）
    html_tag_placeholders = {}

    def save_html_tag(m):
        tag = m.group(0)
        ph = f"__HTML_TAG_{len(html_tag_placeholders)}__"
        html_tag_placeholders[ph] = tag
        return ph

    text = re.sub(r'<br\s*/?>', save_html_tag, text, flags=re.IGNORECASE)

    # 转义剩余部分
    text = html.escape(text)

    # 恢复特定 HTML 标签
    for ph, tag in html_tag_placeholders.items():
        text = text.replace(ph, tag)

    # 恢复数学公式标签
    for ph, tag in math_placeholders.items():
        text = text.replace(ph, tag)

    # 保护占位符
    placeholders = {}

    def save_placeholder(match):
        ph = match.group(0)
        idx = len(placeholders)
        placeholders[f'##PH{idx}##'] = ph
        return f'##PH{idx}##'

    text = re.sub(r'__[A-Z_]+_\d+__', save_placeholder, text)

    # 粗体 **text** 和 __text__（仅英文）
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'__([a-zA-Z0-9\s]+?)__', r'<strong>\1</strong>', text)
    # 斜体 *text* 和 _text_（仅英文），边界检查：前面不能是单词字符，后面不能是单词字符
    text = re.sub(r'(?<!\w)\*(.+?)\*(?!\w)', r'<em>\1</em>', text)
    text = re.sub(r'(?<!\w)_([a-zA-Z0-9\s]+?)_(?!\w)', r'<em>\1</em>', text)
    # 删除线
    text = re.sub(r'~~(.+?)~~', r'<del>\1</del>', text)

    # 行内代码
    def replace_inline_code(match):
        code = match.group(1)
        return f'<code>{code}</code>'

    text = re.sub(r'`([^`\n]+?)`', replace_inline_code, text)

    # 恢复占位符
    for ph, original in placeholders.items():
        text = text.replace(ph, original)

    return text


def process_markdown_safe(text, rand_suffix):
    """
    将 Markdown 语法转换为 HTML 标签，同时转义用户输入内容，防止 XSS。
    占位符（__XXX__）会被临时保护，避免被误匹配。
    """
    placeholder_pattern = re.compile(r'^(##PH\d+##|__[A-Z_]+_\d+__)$')

    # 保护数学公式标签（转义前）
    math_tag_pattern = rf'<(span|div)\s+[^>]*data-math="{rand_suffix}"[^>]*>.*?</\1>'
    math_placeholders = {}

    def save_math(m):
        tag = m.group(0)
        ph = f"__MATH_TAG_{len(math_placeholders)}__"
        math_placeholders[ph] = tag
        return ph

    text = re.sub(math_tag_pattern, save_math, text, flags=re.DOTALL)

    # 保护行首的引用标记
    quote_placeholder = '__QUOTE_MARK__'
    lines = text.split('\n')
    new_lines = []
    for line in lines:
        if line.startswith('> '):
            new_lines.append(quote_placeholder + line[1:])
        else:
            new_lines.append(line)
    text = '\n'.join(new_lines)

    # 转义剩余部分
    text = html.escape(text)

    # 恢复行首的引用标记
    text = text.replace(quote_placeholder, '>')

    # 恢复数学公式标签
    for ph, tag in math_placeholders.items():
        text = text.replace(ph, tag)

    # 保护其他占位符（代码块、表格等）
    placeholders = {}

    def save_placeholder(match):
        ph = match.group(0)
        idx = len(placeholders)
        placeholders[f'##PH{idx}##'] = ph
        return f'##PH{idx}##'

    text = re.sub(r'__[A-Z_]+_\d+__', save_placeholder, text)

    # ---------- 第二次保护数学公式标签（防止块级渲染拆分）----------
    math_placeholders2 = {}

    def save_math2(m):
        tag = m.group(0)
        ph = f"__MATH_TAG2_{len(math_placeholders2)}__"
        math_placeholders2[ph] = tag
        return ph

    text = re.sub(math_tag_pattern, save_math2, text, flags=re.DOTALL)

    # ---------- 块级渲染 ----------
    lines = text.split('\n')
    result = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line:
            i += 1
            continue

        # 标题
        if line.startswith('# '):
            content = process_inline_markdown(html.unescape(line[2:]), rand_suffix)
            result.append(f'<h1>{content}</h1>')
            i += 1
        elif line.startswith('## '):
            content = process_inline_markdown(html.unescape(line[3:]), rand_suffix)
            result.append(f'<h2>{content}</h2>')
            i += 1
        elif line.startswith('### '):
            content = process_inline_markdown(html.unescape(line[4:]), rand_suffix)
            result.append(f'<h3>{content}</h3>')
            i += 1
        elif line.startswith('#### '):
            content = process_inline_markdown(html.unescape(line[5:]), rand_suffix)
            result.append(f'<h4>{content}</h4>')
            i += 1
        elif line.startswith('##### '):
            content = process_inline_markdown(html.unescape(line[6:]), rand_suffix)
            result.append(f'<h5>{content}</h5>')
            i += 1
        elif line.startswith('###### '):
            content = process_inline_markdown(html.unescape(line[7:]), rand_suffix)
            result.append(f'<h6>{content}</h6>')
            i += 1

        # 引用块
        elif line.startswith('> '):
            quote_lines = []
            # 收集所有属于引用块的行（包括可能存在的空行）
            while i < len(lines) and (lines[i].startswith('> ') or lines[i].strip() == ''):
                if lines[i].startswith('> '):
                    # 去掉行首的 '> ' 前缀，保留原始内容（尚未内联渲染）
                    # 反转义已转义的内容，避免递归时二次转义
                    quote_lines.append(html.unescape(lines[i][2:]))
                else:
                    # 空行保留
                    quote_lines.append('')
                i += 1
            # 将收集到的行组合成文本
            quote_text = '\n'.join(quote_lines)
            # 递归调用 format_content 进行完整渲染（包括代码块、数学公式等）
            quote_html = format_content(quote_text)
            result.append(f'<blockquote>{quote_html}</blockquote>')

        # 列表
        elif re.match(r'^([*\-]|\d+\.)\s', line.lstrip()):
            list_lines = []
            # 收集当前行
            list_lines.append(html.unescape(line))
            i += 1
            # 继续收集后续行，直到遇到空行且下一行不是列表相关行
            while i < len(lines):
                current = lines[i]
                stripped = current.lstrip()
                # 空行处理
                if current.strip() == '':
                    list_lines.append(html.unescape(current))
                    i += 1
                    # 检查下一行是否仍属于列表
                    if i < len(lines):
                        next_line = lines[i]
                        next_stripped = next_line.lstrip()
                        if (re.match(r'^([*\-]|\d+\.)\s', next_stripped) or
                                next_line.strip().startswith('> ') or
                                placeholder_pattern.match(next_line.strip())):
                            continue  # 下一行属于列表，继续收集
                        else:
                            break  # 列表结束
                    else:
                        break
                # 列表标记行、引用行或占位符行
                elif (re.match(r'^([*\-]|\d+\.)\s', stripped) or
                      current.strip().startswith('> ') or
                      placeholder_pattern.match(current.strip())):
                    list_lines.append(html.unescape(current))
                    i += 1
                else:
                    # 普通文本行（列表项内容）
                    list_lines.append(html.unescape(current))
                    i += 1
                    # 继续收集，不跳出
            # 将整个列表块交给 process_lists 处理
            list_html = process_lists('\n'.join(list_lines), rand_suffix)
            result.append(list_html)
            continue  # 跳过外层循环的 i += 1

        # 普通段落
        else:
            para_lines = [line]
            i += 1
            while i < len(lines) and lines[i].strip() and not re.match(r'^(#|>|[*\-]|\d+\.\s)', lines[i].lstrip()):
                para_lines.append(lines[i].rstrip())
                i += 1
            para_text = ' '.join(para_lines)
            para_html = process_inline_markdown(html.unescape(para_text), rand_suffix)
            result.append(f'<p>{para_html}</p>')

    text = '\n'.join(result)

    # 恢复第二次保护的数学标签
    for ph, tag in math_placeholders2.items():
        text = text.replace(ph, tag)

    # 恢复其他占位符
    for ph, original in placeholders.items():
        text = text.replace(ph, original)

    return text


def process_lists(text, rand_suffix):
    """
    将 Markdown 列表（无序/有序）转换为嵌套的 HTML 列表。
    支持缩进嵌套，正确处理列表项内部的引用块和段落。
    """
    lines = text.split('\n')
    stack = []  # 栈元素: (list_type, indent_level, items_content)
    output = []
    i = 0
    placeholder_pattern = re.compile(r'^(##PH\d+##|__[A-Z_]+_\d+__)$')
    while i < len(lines):
        line = lines[i]
        stripped = line.lstrip()
        indent = len(line) - len(stripped)

        # 空行处理：如果在列表中，添加段落分隔标记
        if not line.strip():
            if stack:
                # 在最后一个列表项内容中添加一个空行标记，后续处理为段落分隔
                stack[-1][2][-1] += '\n\n'
            else:
                output.append('')
            i += 1
            continue

        ul_match = re.match(r'^([*\-])\s+(.*)', stripped)
        ol_match = re.match(r'^(\d+)\.\s+(.*)', stripped)
        quote_match = re.match(r'^>\s+(.*)', stripped) if not (ul_match or ol_match) else None

        if ul_match or ol_match:
            # 列表行
            list_type = 'ul' if ul_match else 'ol'
            content = ul_match.group(2) if ul_match else ol_match.group(2)
            # 对内容进行内联渲染
            content = process_inline_markdown(content, rand_suffix)

            # 关闭所有缩进大于当前行的列表（严格大于，同级不关闭）
            while stack and indent < stack[-1][1]:
                top_type, top_level, top_items = stack.pop()
                # 闭合列表项
                items_html = []
                for item in top_items:
                    if item.startswith('<li>') and not item.endswith('</li>'):
                        item += '</li>'
                    items_html.append(item)
                list_html = f'<{top_type}>{"".join(items_html)}</{top_type}>'
                if stack:
                    # 将生成的列表 HTML 附加到父列表的最后一个项中
                    stack[-1][2][-1] += list_html
                else:
                    output.append(list_html)

            if not stack:
                # 新顶级列表
                stack.append((list_type, indent, [f'<li>{content}']))
            elif indent > stack[-1][1]:
                # 子列表（新嵌套级别）
                stack.append((list_type, indent, [f'<li>{content}']))
            elif indent == stack[-1][1]:
                # 同级列表项
                stack[-1][2].append(f'<li>{content}')
            i += 1

        elif quote_match and stack:
            # 引用块嵌套在列表中
            quote_lines = []
            # 收集连续的引用行
            while i < len(lines):
                line2 = lines[i]
                stripped2 = line2.lstrip()
                if line2.strip().startswith('>'):
                    quote_lines.append(stripped2[1:].strip())  # 去掉 '>' 和空格
                    i += 1
                else:
                    break
            quote_content = '<br>'.join(quote_lines)
            quote_html = f'<blockquote>{quote_content}</blockquote>'
            # 附加到当前列表项的最后一个项
            stack[-1][2][-1] += quote_html
            continue  # 跳过 i 自增（已在循环内处理）


        elif stack:
            # 检查是否是占位符行（代码块、表格等）
            stripped_line = line.strip()
            if placeholder_pattern.match(stripped_line):
                # 占位符行直接添加到当前列表项内容中（不加 <p>）
                stack[-1][2][-1] += line + '\n'
                i += 1
                continue
            # 普通文本行（段落），收集连续的非空行（遇到占位符则停止）
            para_lines = [line]
            i += 1
            while i < len(lines) and lines[i].strip() and not re.match(r'^([*\-]|\d+\.|>)\s', lines[i].lstrip()):
                # 如果遇到占位符，停止收集（让占位符在下次循环中单独处理）
                if placeholder_pattern.match(lines[i].strip()):
                    break
                para_lines.append(lines[i])
                i += 1
            para_text = ' '.join(para_lines)
            para_html = f'<p>{process_inline_markdown(para_text, rand_suffix)}</p>'
            stack[-1][2][-1] += para_html
            continue

        else:
            # 不在列表中，普通行
            output.append(line)
            i += 1

    # 处理结束后，关闭所有剩余列表
    while stack:
        top_type, top_level, top_items = stack.pop()
        items_html = []
        for item in top_items:
            if item.startswith('<li>') and not item.endswith('</li>'):
                item += '</li>'
            items_html.append(item)
        list_html = f'<{top_type}>{"".join(items_html)}</{top_type}>'
        if stack:
            stack[-1][2][-1] += list_html
        else:
            output.append(list_html)

    return '\n'.join(output)


def _convert_table_to_html(rows, rand_suffix):
    """将表格行列表转换为 HTML 表格，保留空单元格，并对单元格内容进行内联处理"""
    if len(rows) < 2:
        return ''
    header_line = rows[0].strip()
    separator_line = rows[1].strip()
    body_lines = [row.strip() for row in rows[2:]]

    def split_row(row):
        # 去除首尾的 |，然后按 | 分割，保留空单元格
        row = row.strip()
        if row.startswith('|'):
            row = row[1:]
        if row.endswith('|'):
            row = row[:-1]
        cells = [cell.strip() for cell in row.split('|')]
        return cells

    headers = split_row(header_line)
    # 解析对齐方式
    align_cells = split_row(separator_line)
    alignments = []
    for cell in align_cells:
        cell = cell.strip()
        if cell.startswith(':') and cell.endswith(':'):
            alignments.append('center')
        elif cell.endswith(':'):
            alignments.append('right')
        else:
            alignments.append('left')
    # 对齐方式数量与表头一致
    while len(alignments) < len(headers):
        alignments.append('left')

    table_html = '<div class="table-container"><table class="modern-table"><thead><tr>'
    for i, h in enumerate(headers):
        align = alignments[i] if i < len(alignments) else 'left'
        # 对表头内容进行内联处理
        h_processed = process_inline_markdown(html.unescape(h), rand_suffix)
        table_html += f'<th style="text-align: {align}">{h_processed}</th>'
    table_html += '</tr></thead><tbody>'

    for row in body_lines:
        cells = split_row(row)
        # 补齐到与表头相同长度
        while len(cells) < len(headers):
            cells.append('')
        table_html += '<tr>'
        for i, cell in enumerate(cells[:len(headers)]):
            align = alignments[i] if i < len(alignments) else 'left'
            # 对单元格内容进行内联处理
            cell_processed = process_inline_markdown(html.unescape(cell), rand_suffix)
            table_html += f'<td style="text-align: {align}">{cell_processed}</td>'
        table_html += '</tr>'
    table_html += '</tbody></table></div>'
    return table_html