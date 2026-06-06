var ChartBuilder = {
  previewChart: null,

  init: function () {
    var form = document.getElementById('chartForm')
    if (!form) return

    form.addEventListener('submit', this.handleSubmit.bind(this))

    var dataInput = document.getElementById('chartData')
    var typeSelect = document.getElementById('chartType')
    var titleInput = document.getElementById('chartTitle')

    if (dataInput) {
      dataInput.addEventListener('input', this.updatePreview.bind(this))
    }
    if (typeSelect) {
      typeSelect.addEventListener('change', this.updatePreview.bind(this))
    }
    if (titleInput) {
      titleInput.addEventListener('input', this.updatePreview.bind(this))
    }
  },

  updatePreview: function () {
    var dataInput = document.getElementById('chartData')
    var typeSelect = document.getElementById('chartType')
    var titleInput = document.getElementById('chartTitle')
    var ctx = document.getElementById('previewCanvas')

    if (!ctx) return

    var rawData = dataInput.value.trim()
    var chartData = { labels: [], data: [] }

    if (rawData) {
      try {
        var parsed = JSON.parse(rawData)
        chartData.labels = parsed.labels || []
        chartData.data = parsed.data || []
      } catch (e) {
        console.warn('JSON parse error:', e)
      }
    }

    if (this.previewChart) {
      this.previewChart.destroy()
    }

    var chartType = typeSelect ? typeSelect.value : 'bar'
    var colors = [
      '#0d6efd',
      '#198754',
      '#ffc107',
      '#dc3545',
      '#0dcaf0',
      '#6f42c1',
      '#fd7e14',
      '#20c997',
      '#d63384',
      '#adb5bd',
    ]

    this.previewChart = new Chart(ctx, {
      type: chartType,
      data: {
        labels: chartData.labels,
        datasets: [
          {
            label: titleInput ? titleInput.value : '预览',
            data: chartData.data,
            backgroundColor: chartType === 'line' ? '#0d6efd' : colors,
            borderColor: '#0d6efd',
            borderWidth: 1,
            fill: chartType === 'line',
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: chartType !== 'bar' },
          title: { display: true, text: titleInput ? titleInput.value : '' },
        },
        scales:
          chartType === 'pie' ||
          chartType === 'doughnut' ||
          chartType === 'polarArea' ||
          chartType === 'radar'
            ? {}
            : {
                y: { beginAtZero: true },
                x: {},
              },
      },
    })
  },

  handleSubmit: async function (e) {
    e.preventDefault()
    var alertEl = document.getElementById('chartAlert')
    alertEl.classList.add('d-none')

    var dataInput = document.getElementById('chartData')
    var rawData = dataInput.value.trim()
    var config = { labels: [], data: [] }

    if (rawData) {
      try {
        config = JSON.parse(rawData)
      } catch (err) {
        alertEl.textContent = '数据格式错误，请输入有效的 JSON'
        alertEl.classList.remove('d-none')
        return
      }
    }

    var chartType = document.getElementById('chartType').value
    var title = document.getElementById('chartTitle').value

    config.type = chartType
    config.title = title

    var payload = {
      name: document.getElementById('chartName').value,
      description: document.getElementById('chartDesc').value,
      chart_type: chartType,
      config_json: JSON.stringify(config),
      dataset_id: document.getElementById('chartDataset').value || null,
      query_id: document.getElementById('querySelect').value || null,
      is_public: document.getElementById('chartPublic').checked,
    }

    if (payload.dataset_id === '') payload.dataset_id = null
    if (payload.query_id === '') payload.query_id = null

    try {
      var resp = await fetch('/charts/api', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      var data = await resp.json()
      if (resp.ok && data.success) {
        window.location.href = '/charts/' + data.chart.id
      } else {
        alertEl.textContent = data.detail || '创建失败'
        alertEl.classList.remove('d-none')
      }
    } catch (err) {
      alertEl.textContent = '网络错误'
      alertEl.classList.remove('d-none')
    }
  },
}

document.addEventListener('DOMContentLoaded', function () {
  ChartBuilder.init()
})
