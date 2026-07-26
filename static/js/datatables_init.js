(function() {
    'use strict';

    var DATA_TABLES_CONFIG = {
        pageLength: 5,
        lengthMenu: [[5, 10, 20, 50, -1], [5, 10, 20, 50, 'Todos']],
        language: {
            url: '//cdn.datatables.net/plug-ins/1.13.6/i18n/es-ES.json'
        },
        responsive: true,
        autoWidth: false,
        stateSave: true,
        stateDuration: 0,
        order: []
    };

    function isAdminTable(table) {
        return table.id === 'result_list' || table.classList.contains('datatable');
    }

    function isFrontendTable(table) {
        return table.classList.contains('table-datatable') || table.dataset.datatable !== undefined;
    }

    function initDataTables() {
        if (typeof jQuery === 'undefined' || typeof jQuery.fn.DataTable === 'undefined') return;

        document.querySelectorAll('table').forEach(function(table) {
            if (!isAdminTable(table) && !isFrontendTable(table)) return;
            if (table.dataset.datatableInited) return;
            table.dataset.datatableInited = '1';

            var config = Object.assign({}, DATA_TABLES_CONFIG);

            if (isAdminTable(table)) {
                jQuery(table).DataTable(config);
            } else {
                config.paging = true;
                config.info = true;
                config.searching = true;
                config.ordering = true;
                jQuery(table).DataTable(config);
            }
        });
    }

    function loadDataTables() {
        var link = document.createElement('link');
        link.rel = 'stylesheet';
        link.href = 'https://cdn.datatables.net/1.13.6/css/dataTables.bootstrap5.min.css';
        link.id = 'dt-css';
        if (!document.getElementById('dt-css')) document.head.appendChild(link);

        var linkResp = document.createElement('link');
        linkResp.rel = 'stylesheet';
        linkResp.href = 'https://cdn.datatables.net/responsive/2.5.0/css/responsive.bootstrap5.min.css';
        linkResp.id = 'dt-resp-css';
        if (!document.getElementById('dt-resp-css')) document.head.appendChild(linkResp);

        function loadScript(src, callback) {
            var s = document.createElement('script');
            s.src = src;
            s.onload = callback;
            s.onerror = callback;
            document.head.appendChild(s);
        }

        loadScript('https://cdn.datatables.net/1.13.6/js/jquery.dataTables.min.js', function() {
            loadScript('https://cdn.datatables.net/1.13.6/js/dataTables.bootstrap5.min.js', function() {
                loadScript('https://cdn.datatables.net/responsive/2.5.0/js/dataTables.responsive.min.js', function() {
                    loadScript('https://cdn.datatables.net/responsive/2.5.0/js/responsive.bootstrap5.min.js', function() {
                        initDataTables();
                    });
                });
            });
        });
    }

    if (document.readyState === 'complete' || document.readyState === 'interactive') {
        loadDataTables();
    } else {
        document.addEventListener('DOMContentLoaded', loadDataTables);
    }
})();
