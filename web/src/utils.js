export function pad(n, w = 2) {
  return String(n).padStart(w, '0')
}

export function formatHMS(tsMs) {
  if (!tsMs) return '--:--:--'
  const d = new Date(Number(tsMs))
  return `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

export function formatHMSms(tsMs) {
  if (!tsMs) return '--:--:--.---'
  const d = new Date(Number(tsMs))
  return `${formatHMS(tsMs)}.${pad(d.getMilliseconds(), 3)}`
}

export function formatDateTime(tsMs) {
  if (!tsMs) return '-'
  const d = new Date(Number(tsMs))
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${formatHMS(tsMs)}`
}

export function shortSid(sid) {
  return sid ? String(sid).slice(0, 8) : ''
}

export function abbrClass(cls) {
  if (!cls) return ''
  if (cls.length <= 36) return cls
  const parts = cls.split('.')
  if (parts.length <= 3) return cls
  return `${parts[0]}.…${parts.slice(-2).join('.')}`
}

// 从一行调用栈解析类名与方法名，构造器统一映射为 $init
export function parseStackHook(line) {
  if (!line) return null
  const trimmed = line.trim()
  if (!trimmed) return null
  // 优先匹配标准 Java 栈帧: at com.x.A.foo( 或 com.x.A.<init>(
  const re = /([\w$]+(?:\.[\w$]+)*)\.([\w$<>]+)\s*\(/
  const m = trimmed.match(re)
  let cls = null
  let method = null
  if (m) {
    cls = m[1]
    method = m[2]
  } else {
    const openIdx = trimmed.indexOf('(')
    if (openIdx > 0) {
      const before = trimmed.slice(0, openIdx).trim().replace(/^at\s+/, '')
      const dot = before.lastIndexOf('.')
      if (dot > 0) {
        cls = before.slice(0, dot).trim()
        method = before.slice(dot + 1).trim()
      }
    }
  }
  if (!cls || !method) return null
  if (!/^[\w$]+(\.[\w$]+)*$/.test(cls)) return null
  if (method === '<init>') method = '$init'
  return { class_name: cls, method_name: method }
}
