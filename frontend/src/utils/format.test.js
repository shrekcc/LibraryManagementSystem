import { describe, it, expect } from 'vitest'
import { formatDate, formatUserRole } from '../utils/format'

describe('Utils - formatDate', () => {
  it('should format date correctly', () => {
    const date = new Date('2023-12-25T10:30:00')
    expect(formatDate(date)).toBe('2023-12-25 10:30:00')
  })

  it('should handle undefined date', () => {
    expect(formatDate(null)).toBe('-')
    expect(formatDate(undefined)).toBe('-')
  })

  it('should handle string date', () => {
    expect(formatDate('2023-12-25')).toBe('2023-12-25 00:00:00')
  })
})

describe('Utils - formatUserRole', () => {
  it('should format admin role correctly', () => {
    const result = formatUserRole('admin')
    expect(result).toEqual({
      text: '管理员',
      type: 'danger'
    })
  })

  it('should format staff role correctly', () => {
    const result = formatUserRole('staff')
    expect(result).toEqual({
      text: '员工',
      type: 'warning'
    })
  })

  it('should format user role correctly', () => {
    const result = formatUserRole('user')
    expect(result).toEqual({
      text: '用户',
      type: 'info'
    })
  })

  it('should handle unknown role', () => {
    const result = formatUserRole('unknown')
    expect(result).toEqual({
      text: 'unknown',
      type: 'info'
    })
  })
})