/**
 * 前端工具函数
 */
export function formatDate(d: string | Date): string {
  if (!d) return ''
  const dt = typeof d === 'string' ? new Date(d) : d
  return dt.toLocaleDateString('zh-CN')
}

export function formatMoney(n: number): string {
  if (n == null) return '¥0.00'
  return `¥${Number(n).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}