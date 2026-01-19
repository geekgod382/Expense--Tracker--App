(function() {
    var chartData = window.expenseChartData || {};
    var totals = Array.isArray(chartData.totals) ? chartData.totals : [];
    var categories = Array.isArray(chartData.categories) ? chartData.categories : [];

    if (!totals.length || !categories.length) {
        return; // nothing to plot
    }

    var data = [{
        type: "pie",
        values: totals,
        labels: categories,
        textinfo: "label+value+percent",
        textposition: "outside",
        automargin: true
    }];

    var layout = {
        margin: {t:0, b:0, l:0, r:0},
        showlegend: true
    };

    if (document.getElementById('piechart')) {
        Plotly.newPlot('piechart', data, layout);
    }
})();

function downloadPDF() {
    const button = document.getElementById('downloadBtn');
    if (button) button.style.display = 'none';

    // Hide the entire Actions column (header + cells)
    const actionsHeader = document.querySelector(
        '#expenseTable thead th.actions-col'
    );
    const actionsCells = document.querySelectorAll(
        '#expenseTable tbody td.actions-col-cell'
    );

    if (actionsHeader) actionsHeader.style.display = 'none';
    actionsCells.forEach(td => { td.style.display = 'none'; });

    const element = document.getElementById('expenseTable');
    const opt = {
        margin:       0.5,
        filename:     'expense.pdf',
        image:        { type: 'jpeg', quality: 0.98 },
        html2canvas:  { scale: 2 },
        jsPDF:        { unit: 'in', format: 'letter', orientation: 'portrait' }
    };

    html2pdf().set(opt).from(element).save().then(() => {
        // Restore after PDF is generated
        if (button) button.style.display = 'inline-block';
        if (actionsHeader) actionsHeader.style.display = 'table-cell';
        actionsCells.forEach(td => { td.style.display = 'table-cell'; });
    }).catch((err) => {
        if (button) button.style.display = 'inline-block';
        if (actionsHeader) actionsHeader.style.display = 'table-cell';
        actionsCells.forEach(td => { td.style.display = 'table-cell'; });
        console.error('Error generating PDF:', err);
        alert('Failed to generate PDF. See console for details.');
    });
}