(function() {
    'use strict';

    /* ─── Sidebar Search ─────────────────────────────────────────────── */

    function hasSidebar() {
        return !!(document.querySelector('.sidebar-wrapper') || document.getElementById('jazzy-sidebar'));
    }

    function insertSearchField() {
        var sidebar = document.querySelector('.sidebar-wrapper');
        if (!sidebar) return;
        var existing = document.getElementById('menu-search');
        if (existing) return;
        var searchDiv = document.createElement('div');
        searchDiv.id = 'menu-search-container';
        searchDiv.style.cssText = 'padding: 8px 12px; border-bottom: 1px solid #dee2e6;';
        searchDiv.innerHTML = '<input type="text" id="menu-search" placeholder="🔍 Buscar en menú..." style="width:100%;border-radius:20px;border:2px solid #ffc107;padding:6px 12px;font-size:13px;background:#fff8e1;color:#212529;outline:none;">';
        sidebar.insertBefore(searchDiv, sidebar.firstChild);
        var searchInput = document.getElementById('menu-search');
        if (searchInput) {
            searchInput.addEventListener('input', function() {
                var term = this.value.toLowerCase().trim();
                var items = document.querySelectorAll('#jazzy-navigation > .nav-item, #jazzy-navigation > .nav-header');
                items.forEach(function(item) {
                    var text = item.textContent.toLowerCase();
                    item.style.display = (!term || text.includes(term)) ? '' : 'none';
                });
            });
        }
    }

    /* ─── Scroll preservation ────────────────────────────────────────── */

    function preserveScroll() {
        var forms = document.querySelectorAll('#changelist-form, #changelist-search');
        forms.forEach(function(f) {
            if (f && !f.dataset.scrollSaved) {
                f.dataset.scrollSaved = '1';
                f.addEventListener('submit', function() {
                    sessionStorage.setItem('admin_scroll', window.scrollY);
                });
            }
        });
        var saved = sessionStorage.getItem('admin_scroll');
        if (saved) { window.scrollTo(0, parseInt(saved, 10)); sessionStorage.removeItem('admin_scroll'); }
    }

    function preserveSidebarScroll() {
        var sidebar = document.querySelector('.sidebar-wrapper');
        if (!sidebar) return;
        var links = sidebar.querySelectorAll('a.nav-link');
        links.forEach(function(link) {
            if (!link.dataset.sidebarSaved) {
                link.dataset.sidebarSaved = '1';
                link.addEventListener('click', function() {
                    sessionStorage.setItem('admin_sidebar_scroll', sidebar.scrollTop);
                });
            }
        });
        var saved = sessionStorage.getItem('admin_sidebar_scroll');
        if (saved) {
            var restore = function() { sidebar.scrollTop = parseInt(saved, 10); };
            if (document.readyState === 'complete') restore();
            else window.addEventListener('load', restore);
            sessionStorage.removeItem('admin_sidebar_scroll');
        }
    }

    function fixSidebarScroll() {
        var sidebar = document.querySelector('.sidebar-wrapper');
        if (sidebar) {
            sidebar.style.overflowY = 'auto';
            sidebar.style.maxHeight = 'calc(100vh - 60px)';
            sidebar.style.scrollBehavior = 'smooth';
        }
    }

    /* ─── DataTables ─────────────────────────────────────────────────── */

    var DT_CONFIG = {
        pageLength: 5,
        lengthMenu: [[5, 10, 20, 50, -1], [5, 10, 20, 50, 'Todos']],
        language: { url: '//cdn.datatables.net/plug-ins/1.13.6/i18n/es-ES.json' },
        responsive: true,
        autoWidth: false,
        stateSave: true,
        stateDuration: 0,
        order: []
    };

    function initDataTables() {
        if (typeof jQuery === 'undefined' || typeof jQuery.fn.DataTable === 'undefined') return;
        document.querySelectorAll('table').forEach(function(table) {
            if (table.dataset.datatableInited) return;

            var isAdmin = table.id === 'result_list';
            var isListTable = table.classList.contains('table-hover') || table.closest('.table-responsive');
            var isDetailTable = table.closest('.card-body') && !table.closest('.table-responsive');
            if (!isAdmin && !isListTable) return;
            if (isDetailTable) return;
            if (table.rows.length <= 1) return;

            table.dataset.datatableInited = '1';
            jQuery(table).DataTable(Object.assign({}, DT_CONFIG));
        });
    }

    function loadDataTables() {
        if (typeof jQuery === 'undefined') { setTimeout(loadDataTables, 100); return; }
        if (typeof jQuery.fn.DataTable !== 'undefined') { initDataTables(); return; }
        if (document.getElementById('dt-css')) { return; }

        var link = document.createElement('link');
        link.rel = 'stylesheet';
        link.href = 'https://cdn.datatables.net/1.13.6/css/dataTables.bootstrap5.min.css';
        link.id = 'dt-css';
        document.head.appendChild(link);
        var linkR = document.createElement('link');
        linkR.rel = 'stylesheet';
        linkR.href = 'https://cdn.datatables.net/responsive/2.5.0/css/responsive.bootstrap5.min.css';
        linkR.id = 'dt-resp-css';
        document.head.appendChild(linkR);

        var scripts = [
            'https://cdn.datatables.net/1.13.6/js/jquery.dataTables.min.js',
            'https://cdn.datatables.net/1.13.6/js/dataTables.bootstrap5.min.js',
            'https://cdn.datatables.net/responsive/2.5.0/js/dataTables.responsive.min.js',
            'https://cdn.datatables.net/responsive/2.5.0/js/responsive.bootstrap5.min.js'
        ];

        function loadNext(i) {
            if (i >= scripts.length) { initDataTables(); return; }
            var s = document.createElement('script');
            s.src = scripts[i];
            s.onload = function() { loadNext(i + 1); };
            s.onerror = function() { loadNext(i + 1); };
            document.body.appendChild(s);
        }
        loadNext(0);
    }

    /* ─── Init ───────────────────────────────────────────────────────── */

    function init() {
        if (hasSidebar()) {
            insertSearchField();
            preserveScroll();
            preserveSidebarScroll();
            fixSidebarScroll();
        }
        loadDataTables();
    }

    try {
        window.onbeforeunload = null;
        if (window.jQuery) {
            jQuery(window).off('beforeunload');
            jQuery(document).off('beforeunload');
        }
    } catch(e) {}

    if (document.readyState === 'complete' || document.readyState === 'interactive') init();
    else document.addEventListener('DOMContentLoaded', init);
})();
