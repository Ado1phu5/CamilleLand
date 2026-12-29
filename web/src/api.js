async function request(method, url, body) {
  const opts = {
    method,
    headers: {},
  }
  if (body !== undefined) {
    opts.headers['Content-Type'] = 'application/json'
    opts.body = JSON.stringify(body)
  }
  let res
  try {
    res = await fetch(url, opts)
  } catch (e) {
    throw new Error('无法连接后端服务，请确认 18765 端口服务已启动')
  }
  const text = await res.text()
  let data = null
  if (text) {
    try {
      data = JSON.parse(text)
    } catch {
      data = text
    }
  }
  if (!res.ok) {
    const detail = data && typeof data === 'object' && data.detail ? data.detail : null
    throw new Error(typeof detail === 'string' ? detail : `请求失败 (HTTP ${res.status})`)
  }
  return data
}

export const get = (url) => request('GET', url)
export const post = (url, body = {}) => request('POST', url, body)
export const put = (url, body = {}) => request('PUT', url, body)
export const del = (url) => request('DELETE', url)

export async function upload(url, file) {
  const fd = new FormData()
  fd.append('file', file)
  const res = await fetch(url, { method: 'POST', body: fd })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(data.detail || `上传失败 (HTTP ${res.status})`)
  return data
}

export function wsUrl(path) {
  const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  return `${proto}//${window.location.host}${path}`
}
