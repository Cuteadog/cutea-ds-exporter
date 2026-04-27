# KaTeX支持
katex_script = '''
        <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js" integrity="sha384-XjKyOOlGwcjNTAIQHIpgOno0Hl1YQqzUOEleOLALmuqehneUG+vnGctmUb0ZY0l8" crossorigin="anonymous"></script>
        <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js" integrity="sha384-+VBxd3r6XgURycqtZ117nYw44OOcIax56Z4dCRWbxyPt0Koah1uHoK0o4+/RRE05" crossorigin="anonymous"></script>
        '''

# Mermaid支持(全局变量方式,动态加载)
mermaid_script = '''
        <script>
        function loadMermaid() {
            const script = document.createElement('script');
            script.src = 'https://unpkg.zhimg.com/mermaid@11/dist/mermaid.min.js';
            script.onload = async () => {
                mermaid.initialize({
                    startOnLoad: false,
                    theme: 'default',
                    fontSize: 14,
                    securityLevel: 'loose',
                    htmlLabels: true
                });
                await renderAllMermaid();
            };
            script.onerror = () => console.error('Mermaid 库加载失败');
            document.head.appendChild(script);
        }
    
        async function renderAllMermaid() {
            const elements = document.querySelectorAll('.mermaid');
            for (let i = 0; i < elements.length; i++) {
                const el = elements[i];
                const originalText = el.textContent.trim();
                if (!originalText) continue;
    
                try {
                    const parseResult = await mermaid.parse(originalText, { suppressErrors: true });
                    if (!parseResult) throw new Error('Syntax error in text');
    
                    const id = `mermaid-${Date.now()}-${i}`;
                    const { svg } = await mermaid.render(id, originalText);
                    wrapWithControls(el, svg, originalText);
                } catch (err) {
                    handleMermaidError(el, err);
                }
            }
        }
    
        function handleMermaidError(el, err) {
            const fallbackContainer = document.createElement('div');
            fallbackContainer.className = 'mermaid-fallback-container';
    
            const errorBg = document.createElement('div');
            errorBg.className = 'mermaid-error-background';
            errorBg.innerHTML = `
                <div>
                    <span style="font-size:20px;">💣</span>
                    <div>
                        <div style="font-weight:bold;">Syntax error in text</div>
                        <div style="font-size:12px;">mermaid version 11.12.3</div>
                    </div>
                </div>
            `;
    
            const foregroundPre = document.createElement('pre');
            foregroundPre.className = 'mermaid-fallback';
            foregroundPre.textContent = el.textContent.trim();
    
            fallbackContainer.appendChild(errorBg);
            fallbackContainer.appendChild(foregroundPre);
            el.parentNode.replaceChild(fallbackContainer, el);
        }
    
        function wrapWithControls(originalElement, svgString, originalText) {
            const container = document.createElement('div');
            container.className = 'mermaid-container';
    
            // 控制栏
            const controls = document.createElement('div');
            controls.className = 'mermaid-controls';
    
            const leftGroup = document.createElement('div');
            leftGroup.className = 'control-left';
            leftGroup.innerHTML = `
                <button class="show-chart active">图表</button>
                <button class="show-code">代码</button>
            `;
    
            const rightGroup = document.createElement('div');
            rightGroup.className = 'control-right';
            rightGroup.innerHTML = `
                <button class="zoom-in" title="放大"><span class="btn-icon">+</span><span class="btn-label">放大</span></button>
                <button class="zoom-out" title="缩小"><span class="btn-icon">−</span><span class="btn-label">缩小</span></button>
                <button class="zoom-reset" title="重置"><span class="btn-icon">↺</span><span class="btn-label">重置</span></button>
            `;
    
            controls.appendChild(leftGroup);
            controls.appendChild(rightGroup);
    
            // 内容区域
            const contentArea = document.createElement('div');
            contentArea.className = 'mermaid-content-area';
    
            // SVG 包装层
            const svgWrapper = document.createElement('div');
            svgWrapper.className = 'mermaid-svg-wrapper';
            svgWrapper.innerHTML = svgString;
            const svg = svgWrapper.querySelector('svg');
            svg.removeAttribute('width');
            svg.removeAttribute('height');
            svg.style.maxWidth = '100%';
            svg.style.maxHeight = '100%';
            svg.style.display = 'block';
            svg.style.transform = 'translate(0px, 0px) scale(1)';
            svg.style.transformOrigin = '0 0';
            svg.style.cursor = 'grab';
            svg.style.userSelect = 'none';
    
            // 代码层
            const codeWrapper = document.createElement('div');
            codeWrapper.className = 'mermaid-code-wrapper';
            codeWrapper.style.display = 'none';
            const codePre = document.createElement('pre');
            codePre.className = 'mermaid-code';
            codePre.textContent = originalText;
            codeWrapper.appendChild(codePre);
    
            contentArea.appendChild(svgWrapper);
            contentArea.appendChild(codeWrapper);
    
            container.appendChild(controls);
            container.appendChild(contentArea);
    
            // 缩放与平移状态
            let scale = 1.0;
            let translateX = 0;
            let translateY = 0;
            let isDragging = false;
            let startX, startY, startTranslateX, startTranslateY;
    
            function applyTransform() {
                svg.style.transform = `translate(${translateX}px, ${translateY}px) scale(${scale})`;
            }
    
            // ---------- 鼠标拖动（电脑端） ----------
            svg.addEventListener('mousedown', (e) => {
                if (e.button !== 0) return;
                e.preventDefault();
                svg.style.cursor = 'grabbing';
                isDragging = true;
                startX = e.clientX;
                startY = e.clientY;
                startTranslateX = translateX;
                startTranslateY = translateY;
            });
    
            document.addEventListener('mousemove', (e) => {
                if (!isDragging) return;
                e.preventDefault();
                const dx = (e.clientX - startX) * 1;   // 灵敏度可调
                const dy = (e.clientY - startY) * 1;
                translateX = startTranslateX + dx;
                translateY = startTranslateY + dy;
                applyTransform();
            });
    
            document.addEventListener('mouseup', () => {
                if (isDragging) {
                    isDragging = false;
                    svg.style.cursor = 'grab';
                }
            });
    
            // ---------- 触摸手势（手机端） ----------
            let lastTouchDistance = 0;
            let lastTouchX = 0, lastTouchY = 0;
    
            svgWrapper.addEventListener('touchstart', (e) => {
                e.preventDefault();
                const touches = e.touches;
                if (touches.length === 2) {
                    const dx = touches[0].clientX - touches[1].clientX;
                    const dy = touches[0].clientY - touches[1].clientY;
                    lastTouchDistance = Math.sqrt(dx * dx + dy * dy);
                } else if (touches.length === 1) {
                    lastTouchX = touches[0].clientX - translateX;
                    lastTouchY = touches[0].clientY - translateY;
                }
            }, { passive: false });
    
            svgWrapper.addEventListener('touchmove', (e) => {
                e.preventDefault();
                const touches = e.touches;
                if (touches.length === 2) {
                    // 双指缩放
                    const dx = (touches[0].clientX - touches[1].clientX) * 1;
                    const dy = (touches[0].clientY - touches[1].clientY) * 1;
                    const distance = Math.sqrt(dx * dx + dy * dy);
                    if (lastTouchDistance > 0) {
                        const delta = distance / lastTouchDistance;
                        const newScale = scale * delta;
                        if (newScale >= 0.5 && newScale <= 3.0) {
                            const centerX = (touches[0].clientX + touches[1].clientX) / 2;
                            const centerY = (touches[0].clientY + touches[1].clientY) / 2;
                            const ratio = newScale / scale;
                            translateX = centerX - (centerX - translateX) * ratio;
                            translateY = centerY - (centerY - translateY) * ratio;
                            scale = newScale;
                            applyTransform();
                        }
                    }
                    lastTouchDistance = distance;
                } else if (touches.length === 1) {
                    // 单指拖动
                    translateX = (touches[0].clientX - lastTouchX) * 1;
                    translateY = (touches[0].clientY - lastTouchY) * 1;
                    applyTransform();
                }
            }, { passive: false });
    
            svgWrapper.addEventListener('touchend', (e) => {
                if (e.touches.length < 2) lastTouchDistance = 0;
            });
    
            // ---------- 缩放按钮 ----------
            rightGroup.querySelector('.zoom-in').addEventListener('click', () => {
                scale = Math.min(scale + 0.2, 3.0);
                applyTransform();
            });
            rightGroup.querySelector('.zoom-out').addEventListener('click', () => {
                scale = Math.max(scale - 0.2, 0.5);
                applyTransform();
            });
            rightGroup.querySelector('.zoom-reset').addEventListener('click', () => {
                scale = 1.0;
                translateX = 0;
                translateY = 0;
                applyTransform();
            });
    
            // ---------- 图表/代码切换 ----------
            const showChartBtn = leftGroup.querySelector('.show-chart');
            const showCodeBtn = leftGroup.querySelector('.show-code');
            showChartBtn.addEventListener('click', () => {
                showChartBtn.classList.add('active');
                showCodeBtn.classList.remove('active');
                svgWrapper.style.display = 'flex';
                codeWrapper.style.display = 'none';
            });
            showCodeBtn.addEventListener('click', () => {
                showCodeBtn.classList.add('active');
                showChartBtn.classList.remove('active');
                svgWrapper.style.display = 'none';
                codeWrapper.style.display = 'block';
            });
    
            originalElement.parentNode.replaceChild(container, originalElement);
        }
    
        loadMermaid();
        </script>
        '''


# 初始化折叠按钮
toggle_btn_js = '''
        function initToggleButtons() {
            document.querySelectorAll('.toggle-btn').forEach(btn => {
                btn.addEventListener('click', function() {
                    const targetId = this.getAttribute('data-target');
                    const target = document.getElementById(targetId);
                    const currentState = this.getAttribute('data-state');
        
                    if (currentState === 'collapsed') {
                        target.classList.remove('collapsed');
                        target.classList.add('expanded');
                        target.style.display = 'block';
                        this.setAttribute('data-state', 'expanded');
                        this.querySelector('.toggle-icon').style.transform = 'rotate(180deg)';
        
                        // 更新按钮文本
                        if (targetId.startsWith('think')) {
                            this.innerHTML = '<span class="toggle-icon">▲</span> 收起思考';
                        } else if (targetId.startsWith('search')) {
                            this.innerHTML = '<span class="toggle-icon">▲</span> 收起结果';
                        }
                    } else {
                        target.classList.remove('expanded');
                        target.classList.add('collapsed');
                        target.style.display = 'none';
                        this.setAttribute('data-state', 'collapsed');
                        this.querySelector('.toggle-icon').style.transform = 'rotate(0deg)';

                        // 更新按钮文本
                        if (targetId.startsWith('think')) {
                            this.innerHTML = '<span class="toggle-icon">▼</span> 展开思考';
                        } else if (targetId.startsWith('search')) {
                            const resultCount = target.querySelectorAll('.search-result').length;
                            this.innerHTML = '<span class="toggle-icon">▼</span> 显示' + resultCount + '个结果';
                        }
                    }
                });
            });
        }
        '''

# 为外部链接添加 FontAwesome 图标
fontawesome_js = '''
        function initExternalLinks() {
            document.querySelectorAll('a[target="_blank"]').forEach(link => {
                if (!link.innerHTML.includes('<i class="fas fa-external-link-alt"></i>')) {
                    link.innerHTML += ' <i class="fas fa-external-link-alt" style="font-size:10px; opacity:0.6;"></i>';
                }
            });
        }
        '''

# 初始化侧边栏（依赖 window.userMessages）
# 使用 IIFE 封装，避免全局污染
sidebar_js = '''
		(function() {
		    // 获取 DOM 元素
		    const toggleBtn = document.getElementById('sidebarToggle');
		    const sidebar = document.getElementById('questionSidebar');
		    const closeBtn = document.getElementById('closeSidebar');
		    const contentDiv = document.getElementById('sidebarContent');
		
		    // 如果必要元素不存在，直接退出（避免报错）
		    if (!toggleBtn || !sidebar || !closeBtn || !contentDiv) return;
		
		    /**
		     * 构建侧边栏内容（只负责生成 HTML）
		     */
		    function buildSidebar() {
		        if (!window.userMessages || !window.userMessages.length) {
		            contentDiv.innerHTML = '<p style="color:#999; text-align:center;">暂无用户提问</p>';
		            return;
		        }
		
		        const itemsHtml = window.userMessages.map(item => 
		            `<div class="sidebar-item" data-id="${item.id}">${item.text}</div>`
		        ).join('');
		
		        contentDiv.innerHTML = itemsHtml;
		    }
		
		    /**
		     * 处理侧边栏项的点击（通过事件委托）
		     */
		    function handleSidebarItemClick(e) {
		        const target = e.target.closest('.sidebar-item');
		        if (!target) return;
		
		        const id = target.getAttribute('data-id');
		        const element = document.getElementById(id);
		        if (element) {
		            element.scrollIntoView({ behavior: 'smooth', block: 'center' });
		            // 高亮闪烁
		            element.style.transition = 'background 0.3s';
		            element.style.background = '#fef9c3';
		            setTimeout(() => {
		                element.style.background = '';
		            }, 1000);
		        }
		
		        // 在小屏幕上点击后自动关闭侧边栏
		        if (window.innerWidth <= 768) {
		            sidebar.classList.remove('open');
		        }
		    }
		
		    /**
		     * 打开侧边栏时构建内容
		     */
		    function openSidebar() {
		        sidebar.classList.add('open');
		        buildSidebar(); // 每次打开时重新构建（确保数据最新）
		    }
		
		    /**
		     * 关闭侧边栏
		     */
		    function closeSidebar() {
		        sidebar.classList.remove('open');
		    }
		
		    // 绑定事件（只绑定一次）
		    toggleBtn.addEventListener('click', openSidebar);
		    closeBtn.addEventListener('click', closeSidebar);
		    contentDiv.addEventListener('click', handleSidebarItemClick);
		
		    // 点击侧边栏外部关闭
		    document.addEventListener('click', (e) => {
		        if (!sidebar.contains(e.target) && !toggleBtn.contains(e.target) && sidebar.classList.contains('open')) {
		            closeSidebar();
		        }
		    });
		})();
		'''

# 初始化 KaTeX 渲染（如果可用）
katex_js = '''
        function initMathRendering() {
            if (typeof renderMathInElement !== 'undefined') {
                renderMathInElement(document.body, {
                    delimiters: [
                        { left: '\\\\(', right: '\\\\)', display: false },
                        { left: '\\\\[', right: '\\\\]', display: true },
                        { left: '$$', right: '$$', display: true },
                        { left: '$', right: '$', display: false }
                    ],
                    ignoredClasses: ['no-math'],    // 忽略带有 no-math 类的元素
                    throwOnError: false,
                    strict: false
                });
            }
        }
        '''

# 初始化代码复制按钮
copy_js = '''
        function initCopyButtons() {
            document.querySelectorAll('.copy-code-btn').forEach(btn => {
                btn.addEventListener('click', function(e) {
                    e.stopPropagation();
                    const wrapper = this.closest('.code-block-wrapper');
                    if (!wrapper) return;
                    const codeElement = wrapper.querySelector('code');
                    const code = codeElement.textContent; // 自动解码 HTML 实体
        
                    // 使用 Clipboard API 复制
                    navigator.clipboard.writeText(code).then(() => {
                        const originalText = this.textContent;
                        this.textContent = '✓ 已复制';
                        setTimeout(() => {
                            this.textContent = originalText;
                        }, 2000);
                    }).catch(err => {
                        console.error('复制失败:', err);
                        alert('复制失败，请手动选择代码后按 Ctrl+C');
                    });
                });
            });
        }
        '''

