export const DEFAULT_MODULES = [
  { name: 'permission', label: '权限申请' },
  { name: 'phone', label: '电话/基站' },
  { name: 'system', label: '系统标识' },
  { name: 'app', label: '应用列表' },
  { name: 'location', label: '位置信息' },
  { name: 'network', label: '网络信息' },
  { name: 'camera', label: '摄像头' },
  { name: 'bluetooth', label: '蓝牙' },
  { name: 'file', label: '文件读写' },
  { name: 'media', label: '麦克风/录音' },
  { name: 'sensor', label: '传感器' },
  { name: 'custom', label: '自定义Hook' },
]

export const MODULE_LABELS = DEFAULT_MODULES.reduce((acc, m) => {
  acc[m.name] = m.label
  return acc
}, {})

export const RULES_META = [
  { rule_id: 'R1', name: '同意前收集个人信息', default_level: 'high', short: '同意前收集' },
  { rule_id: 'R2', name: '第三方SDK私自收集', default_level: 'medium', short: 'SDK私自收集' },
  { rule_id: 'R3', name: '同意前申请敏感权限', default_level: 'medium', short: '同意前权限' },
  { rule_id: 'R4', name: '高频/超范围读取', default_level: 'medium', short: '高频读取' },
  { rule_id: 'R5', name: '权限未授予/申请中读取', default_level: 'medium', short: '未授权读取' },
]

export const RULE_SHORT_NAMES = {
  R1: '同意前收集',
  R2: 'SDK私自收集',
  R3: '同意前权限',
  R4: '高频读取',
  R5: '未授权读取',
}

export const LEVEL_LABELS = {
  high: '高危',
  medium: '中危',
  low: '低危',
  none: '常规',
}

export const STATUS_LABELS = {
  starting: '启动中',
  running: '运行中',
  stopped: '已停止',
  error: '异常',
}

export const MARKER_COLORS = {
  start: '#38bdf8',
  agree: '#10b981',
  unagree: '#f59e0b',
  note: '#94a3b8',
  stop: '#f43f5e',
  error: '#f43f5e',
}
