import { wsUrl } from './api'

export function createSessionSocket(sid, { onOpen, onClose, onMessage }) {
  let ws = null
  let closedByUs = false
  try {
    ws = new WebSocket(wsUrl(`/ws/sessions/${encodeURIComponent(sid)}`))
  } catch (e) {
    onClose && onClose()
    return { close() {} }
  }
  ws.onopen = () => {
    if (!closedByUs) onOpen && onOpen()
  }
  ws.onmessage = (ev) => {
    if (closedByUs) return
    try {
      const msg = JSON.parse(ev.data)
      onMessage && onMessage(msg)
    } catch (e) {
      // ignore malformed frame
    }
  }
  ws.onclose = () => {
    if (!closedByUs) onClose && onClose()
  }
  ws.onerror = () => {}
  return {
    send(text) {
      try {
        if (!closedByUs && ws && ws.readyState === 1) ws.send(text)
      } catch {}
    },
    close() {
      closedByUs = true
      try {
        ws.onopen = null
        ws.onmessage = null
        ws.onclose = null
        ws.close()
      } catch {}
    },
  }
}

export function createScreenSocket(serial, { onOpen, onClose, onFrame, onError }) {
  let ws = null
  let closedByUs = false
  const q = serial ? `?serial=${encodeURIComponent(serial)}` : ''
  try {
    ws = new WebSocket(wsUrl(`/ws/screen${q}`))
    ws.binaryType = 'blob'
  } catch (e) {
    onClose && onClose()
    return { close() {} }
  }
  ws.onopen = () => {
    if (!closedByUs) onOpen && onOpen()
  }
  ws.onmessage = (ev) => {
    if (closedByUs) return
    if (ev.data instanceof Blob) {
      onFrame && onFrame(ev.data)
    } else if (typeof ev.data === 'string') {
      try {
        const msg = JSON.parse(ev.data)
        if (msg && msg.type === 'screen_error') {
          onError && onError(msg.message || '未检测到 ADB 设备或截图失败')
        }
      } catch {}
    }
  }
  ws.onclose = () => {
    if (!closedByUs) onClose && onClose()
  }
  ws.onerror = () => {}
  return {
    send(text) {
      try {
        if (!closedByUs && ws && ws.readyState === 1) ws.send(text)
      } catch {}
    },
    close() {
      closedByUs = true
      try {
        ws.onopen = null
        ws.onmessage = null
        ws.onclose = null
        ws.close()
      } catch {}
    },
  }
}
