(function() {
    'use strict';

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

    function init() {
        if (!hasSidebar()) return;
        insertSearchField();
        preserveScroll();
        preserveSidebarScroll();
        fixSidebarScroll();
    }

    if (document.readyState === 'complete' || document.readyState === 'interactive') {
        init();
    } else {
        document.addEventListener('DOMContentLoaded', init);
    }
})();
