function drawChart(data, labels, title, type='pie', idCtx='myChart') {
    const ctx = document.getElementById(idCtx);

    let colors = [];
    for (let i = 0; i < data.length; i++) {
        if (type === 'pie' || type === 'doughnut')
            colors.push(`rgb(${parseInt(Math.random()*255)}, ${parseInt(Math.random()*255)}, ${parseInt(Math.random()*255)})`);
        else
            colors.push(i % 2 === 0 ? '#1f2937' : '#d1d5db');  // cot dam - nhat xen ke nhu mockup MH06
    }


    let options = {};
    if (type !== 'pie' && type !== 'doughnut')
        options = {
            plugins: { legend: { display: false }, title: { display: true, text: title } },
            scales: { y: { beginAtZero: true } }
        };

    new Chart(ctx, {
        type: type,
        data: {
            labels: labels,
            datasets: [{
                label: title,
                data: data,
                borderWidth: 1,
                backgroundColor: colors
            }]
        },
        options: options
    });
}
