export async function call(method, params = {}) {
  const path = method.includes('.') ? method : `pr_evaluation.api.${method}`
  const res = await fetch(`/api/method/${path}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Accept: 'application/json',
      'X-Frappe-CSRF-Token': window.csrf_token || '',
    },
    body: JSON.stringify(params),
    credentials: 'same-origin',
  })
  let body = {}
  try {
    body = await res.json()
  } catch (e) {
    /* non-JSON error page */
  }
  if (!res.ok) {
    if (res.status === 403 && /login|session|csrf/i.test(body.exc_type || ''))
      window.location.href = '/login?redirect-to=' + encodeURIComponent(location.pathname)
    throw new Error(serverMessage(body) || `Server error (${res.status})`)
  }
  return body.message
}

function strip(html) {
  const d = document.createElement('div')
  d.innerHTML = html
  return d.textContent || ''
}

function serverMessage(body) {
  try {
    const msgs = JSON.parse(body._server_messages || '[]')
    const text = msgs.map((m) => strip(JSON.parse(m).message)).join(' — ')
    if (text) return text
  } catch (e) {
    /* ignore */
  }
  return body.exception ? strip(body.exception.split(':').slice(1).join(':')) : ''
}
