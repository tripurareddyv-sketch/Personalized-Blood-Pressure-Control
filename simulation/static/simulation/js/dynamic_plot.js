document.addEventListener('DOMContentLoaded', function () {
  const form = document.getElementById('simulateForm');

  form.addEventListener('submit', function (e) {
    e.preventDefault();

    const formData = new FormData(form);

    fetch('/simulate/', {
      method: 'POST',
      body: formData,
      headers: {
        'X-CSRFToken': getCookie('csrftoken')
      }
    })
      .then(response => {
        if (!response.ok) {
          // Extract error from server response and throw it
          return response.json().then(data => {
            throw new Error(data.error || 'Simulation failed.');
          });
        }
        return response.json();
      })
      .then(data => {
        // Show the plot section
        document.getElementById('plot-section').style.display = 'block';

        // Render plots
        Plotly.newPlot('mapPlot', data.map_plot.data, data.map_plot.layout);
        Plotly.newPlot('infusionPlot', data.infusion_plot.data, data.infusion_plot.layout);
        Plotly.newPlot('errorPlot', data.error_plot.data, data.error_plot.layout);

        // Render summary card
        renderSummary(data.summary);

        Promise.all([
        Plotly.toImage('mapPlot', { format: 'png', height: 400, width: 600 }),
        Plotly.toImage('infusionPlot', { format: 'png', height: 400, width: 600 }),
        Plotly.toImage('errorPlot', { format: 'png', height: 400, width: 600 })
        ]).then(([mapImg, infusionImg, errorImg]) => {
        fetch('/store_plots/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
          },
          body: JSON.stringify({
            map_plot: mapImg,
            infusion_plot: infusionImg,
            error_plot: errorImg
           })
          });
        });
      })
      .catch(error => {
        // Show user-friendly error message
        alert("Simulation failed:\n" + error.message);
      });
  });

  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
      const cookies = document.cookie.split(';');
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        if (cookie.substring(0, name.length + 1) === (name + '=')) {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }
});

function renderSummary(summary) {
  const summaryDiv = document.getElementById("summary-content");
  let html = "<ul class='list-group'>";

  for (const [key, value] of Object.entries(summary)) {
    html += `<li class='list-group-item d-flex justify-content-between align-items-center'>
                ${key}
                <span class='badge bg-success'>${value}</span>
             </li>`;
  }

  html += "</ul>";
  summaryDiv.innerHTML = html;
  document.getElementById("summary-card").style.display = "block";
}
