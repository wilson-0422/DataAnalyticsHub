document.addEventListener('DOMContentLoaded', async function () {
  await loadDashboardStats()
})

async function loadDashboardStats() {
  try {
    const [datasetsResp, chartsResp, reportsResp] = await Promise.all([
      fetch('/datasets/api/list'),
      fetch('/charts/api/list'),
      fetch('/reports/api/list'),
    ])

    const datasets = await datasetsResp.json()
    const charts = await chartsResp.json()
    const reports = await reportsResp.json()

    document.getElementById('datasetCount').textContent = datasets.datasets
      ? datasets.datasets.length
      : 0
    document.getElementById('chartCount').textContent = charts.charts
      ? charts.charts.length
      : 0
    document.getElementById('reportCount').textContent = reports.reports
      ? reports.reports.length
      : 0

    const queryHistoryResp = await fetch('/queries/api/history')
    const history = await queryHistoryResp.json()
    document.getElementById('queryCount').textContent = history.history
      ? history.history.length
      : 0
  } catch (err) {
    console.error('Failed to load dashboard stats:', err)
    document.getElementById('datasetCount').textContent = '?'
    document.getElementById('chartCount').textContent = '?'
    document.getElementById('reportCount').textContent = '?'
    document.getElementById('queryCount').textContent = '?'
  }
}
