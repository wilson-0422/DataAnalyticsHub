var QueryBuilder = {
  init: function () {
    var executeBtn = document.getElementById('executeBtn')
    var saveBtn = document.getElementById('saveBtn')
    var clearBtn = document.getElementById('clearBtn')
    var datasetSelect = document.getElementById('datasetSelect')
    var confirmSaveBtn = document.getElementById('confirmSaveBtn')
    var sqlInput = document.getElementById('sqlInput')

    if (executeBtn) {
      executeBtn.addEventListener('click', this.executeQuery.bind(this))
    }
    if (saveBtn) {
      saveBtn.addEventListener('click', this.showSaveModal.bind(this))
    }
    if (clearBtn) {
      clearBtn.addEventListener('click', function () {
        if (sqlInput) sqlInput.value = ''
        document.getElementById('resultTable').innerHTML =
          '<div class="text-center py-5 text-muted"><i class="bi bi-arrow-up fs-1"></i><p>在上方输入 SQL 查询并执行</p></div>'
        document.getElementById('rowCount').textContent = ''
        document.getElementById('execTime').textContent = ''
        document.getElementById('resultError').classList.add('d-none')
      })
    }
    if (datasetSelect) {
      datasetSelect.addEventListener('change', this.loadSchema.bind(this))
    }
    if (confirmSaveBtn) {
      confirmSaveBtn.addEventListener('click', this.saveQuery.bind(this))
    }

    this.loadQueryHistory()
  },

  executeQuery: async function () {
    var sqlInput = document.getElementById('sqlInput')
    var sql = sqlInput.value.trim()
    if (!sql) {
      alert('请输入 SQL 查询语句')
      return
    }

    var btn = document.getElementById('executeBtn')
    btn.disabled = true
    btn.innerHTML =
      '<span class="spinner-border spinner-border-sm"></span> 执行中...'

    var datasetSelect = document.getElementById('datasetSelect')
    var datasetId = datasetSelect ? datasetSelect.value : null
    if (datasetId === '') datasetId = null

    try {
      var resp = await fetch('/queries/execute', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          sql_text: sql,
          dataset_id: datasetId ? parseInt(datasetId) : null,
        }),
      })
      var result = await resp.json()
      this.renderResult(result)
      this.loadQueryHistory()
    } catch (err) {
      this.showError('网络错误: ' + err.message)
    } finally {
      btn.disabled = false
      btn.innerHTML = '<i class="bi bi-play-fill"></i> 执行查询'
    }
  },

  renderResult: function (result) {
    var resultTable = document.getElementById('resultTable')
    var resultError = document.getElementById('resultError')
    var rowCount = document.getElementById('rowCount')
    var execTime = document.getElementById('execTime')

    execTime.textContent = result.execution_time_ms
      ? '执行耗时: ' + result.execution_time_ms + 'ms'
      : ''

    if (result.status === 'error') {
      resultError.textContent = result.error_message || '查询执行失败'
      resultError.classList.remove('d-none')
      resultTable.innerHTML =
        '<div class="text-center py-4 text-muted">查询执行出错</div>'
      rowCount.textContent = ''
      return
    }

    resultError.classList.add('d-none')
    rowCount.textContent =
      result.row_count !== undefined ? '共 ' + result.row_count + ' 行' : ''

    if (!result.columns || result.columns.length === 0) {
      resultTable.innerHTML =
        '<div class="text-center py-4 text-muted">查询执行成功（无返回数据）</div>'
      return
    }

    var html =
      '<table class="table table-hover table-striped mb-0"><thead class="table-dark"><tr><th>#</th>'
    result.columns.forEach(
      function (col) {
        html += '<th>' + this.escapeHtml(col) + '</th>'
      }.bind(this),
    )
    html += '</tr></thead><tbody>'

    if (result.rows && result.rows.length > 0) {
      result.rows.forEach(
        function (row, idx) {
          html += '<tr><td>' + (idx + 1) + '</td>'
          result.columns.forEach(
            function (col) {
              var val =
                row[col] !== null && row[col] !== undefined ? row[col] : ''
              html += '<td>' + this.escapeHtml(String(val)) + '</td>'
            }.bind(this),
          )
          html += '</tr>'
        }.bind(this),
      )
    } else {
      html +=
        '<tr><td colspan="' +
        (result.columns.length + 1) +
        '" class="text-center text-muted">无数据</td></tr>'
    }

    html += '</tbody></table>'
    resultTable.innerHTML = html
  },

  showError: function (msg) {
    var resultError = document.getElementById('resultError')
    resultError.textContent = msg
    resultError.classList.remove('d-none')
  },

  escapeHtml: function (str) {
    var div = document.createElement('div')
    div.textContent = str
    return div.innerHTML
  },

  showSaveModal: function () {
    var sqlInput = document.getElementById('sqlInput')
    if (!sqlInput.value.trim()) {
      alert('请先输入查询语句')
      return
    }
    var modal = new bootstrap.Modal(document.getElementById('saveQueryModal'))
    modal.show()
  },

  saveQuery: async function () {
    var sqlInput = document.getElementById('sqlInput')
    var alertEl = document.getElementById('saveAlert')
    alertEl.classList.add('d-none')

    var name = document.getElementById('queryName').value.trim()
    if (!name) {
      alertEl.textContent = '请输入查询名称'
      alertEl.classList.remove('d-none')
      return
    }

    var datasetSelect = document.getElementById('datasetSelect')
    var datasetId = datasetSelect ? datasetSelect.value : null
    if (datasetId === '') datasetId = null

    try {
      var resp = await fetch('/queries/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: name,
          description: document.getElementById('queryDesc').value,
          sql_text: sqlInput.value,
          dataset_id: datasetId ? parseInt(datasetId) : null,
          is_public: document.getElementById('queryPublic').checked,
        }),
      })
      var data = await resp.json()
      if (resp.ok && data.success) {
        var modal = bootstrap.Modal.getInstance(
          document.getElementById('saveQueryModal'),
        )
        modal.hide()
        window.location.reload()
      } else {
        alertEl.textContent = data.detail || '保存失败'
        alertEl.classList.remove('d-none')
      }
    } catch (err) {
      alertEl.textContent = '网络错误'
      alertEl.classList.remove('d-none')
    }
  },

  loadSchema: async function () {
    var datasetSelect = document.getElementById('datasetSelect')
    var datasetId = datasetSelect.value
    if (!datasetId) {
      document.getElementById('schemaRef').textContent =
        '选择数据集后显示表结构'
      document.getElementById('tableSchema').innerHTML = ''
      return
    }

    try {
      var resp = await fetch('/queries/api/schema/' + datasetId)
      var schema = await resp.json()
      var schemaRef = document.getElementById('schemaRef')
      schemaRef.innerHTML =
        '<strong>表名:</strong> ' +
        schema.table_name +
        ' | <strong>列:</strong> ' +
        schema.columns.join(', ') +
        ' | <strong>行数:</strong> ' +
        schema.row_count

      var tableSchema = document.getElementById('tableSchema')
      var html = '<ul class="list-unstyled">'
      schema.columns.forEach(function (col) {
        html += '<li><code>' + col + '</code></li>'
      })
      html += '</ul>'
      tableSchema.innerHTML = html
    } catch (err) {
      console.error('Schema load error:', err)
    }
  },

  loadQueryHistory: async function () {
    var historyEl = document.getElementById('queryHistory')
    if (!historyEl) return

    try {
      var resp = await fetch('/queries/api/history')
      var data = await resp.json()
      var history = data.history || []

      if (history.length === 0) {
        historyEl.innerHTML =
          '<div class="text-center py-3 text-muted">暂无查询历史</div>'
        return
      }

      var html = ''
      history.slice(0, 10).forEach(
        function (h) {
          var statusIcon =
            h.status === 'success'
              ? '<i class="bi bi-check-circle text-success"></i>'
              : '<i class="bi bi-x-circle text-danger"></i>'
          html +=
            '<div class="list-group-item">' +
            '<div class="d-flex justify-content-between">' +
            '<small class="text-muted">' +
            statusIcon +
            ' ' +
            (h.execution_time_ms || 0) +
            'ms | ' +
            (h.row_count || 0) +
            '行</small>' +
            '</div>' +
            '<small class="text-truncate d-block">' +
            this.escapeHtml(h.sql_text.substring(0, 80)) +
            '</small>' +
            '</div>'
        }.bind(this),
      )
      historyEl.innerHTML = html
    } catch (err) {
      console.error('History load error:', err)
    }
  },
}

document.addEventListener('DOMContentLoaded', function () {
  QueryBuilder.init()
})
