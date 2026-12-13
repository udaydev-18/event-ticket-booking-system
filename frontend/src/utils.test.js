import { describe, it, expect } from 'vitest'
import { formatPrice, canBook, canCancel } from './utils'

describe('EventHub utilities', () => {
  it('converts paise into rupees', () => {
    expect(formatPrice(50000)).toBe('₹500.00')
  })

  it('allows booking for upcoming events', () => {
    expect(canBook({
      available_seats: 10,
      is_active: true,
      event_date_time: '2099-01-01T00:00:00Z'
    })).toBe(true)
  })

  it('disables sold out events', () => {
    expect(canBook({
      available_seats: 0,
      is_active: true,
      event_date_time: '2099-01-01T00:00:00Z'
    })).toBe(false)
  })

  it('disables past events', () => {
    expect(canBook({
      available_seats: 10,
      is_active: true,
      event_date_time: '2000-01-01T00:00:00Z'
    })).toBe(false)
  })

  it('prevents cancelling cancelled bookings', () => {
    expect(canCancel({
      status: 'CANCELLED',
      event: {
        event_date_time: '2099-01-01T00:00:00Z'
      }
    })).toBe(false)
  })

  it('allows cancellation before event start', () => {
    expect(canCancel({
      status: 'CONFIRMED',
      event: {
        event_date_time: '2099-01-01T00:00:00Z'
      }
    })).toBe(true)
  })
})