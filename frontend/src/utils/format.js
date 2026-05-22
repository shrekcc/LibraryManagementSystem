import dayjs from 'dayjs'

export function formatDate(date) {
  if (!date) return '-'
  return dayjs(date).format('YYYY-MM-DD HH:mm:ss')
}

export function formatDateShort(date) {
  if (!date) return '-'
  return dayjs(date).format('YYYY-MM-DD')
}

export function formatStatus(status) {
  const statusMap = {
    available: { text: '可借', type: 'success' },
    borrowed: { text: '已借出', type: 'warning' },
    reserved: { text: '已预约', type: 'info' },
    damaged: { text: '损坏', type: 'danger' },
    lost: { text: '丢失', type: 'danger' }
  }
  return statusMap[status] || { text: status, type: 'info' }
}

export function formatUserRole(role) {
  const roleMap = {
    admin: { text: '管理员', type: 'danger' },
    staff: { text: '员工', type: 'warning' },
    user: { text: '用户', type: 'info' }
  }
  return roleMap[role] || { text: role, type: 'info' }
}

export function formatBorrowStatus(status) {
  const statusMap = {
    active: { text: '借阅中', type: 'primary' },
    returned: { text: '已归还', type: 'success' },
    overdue: { text: '逾期', type: 'danger' },
    lost: { text: '丢失', type: 'danger' }
  }
  return statusMap[status] || { text: status, type: 'info' }
}