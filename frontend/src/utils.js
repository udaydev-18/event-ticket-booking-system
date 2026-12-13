export function formatPrice(paise) {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR'
  }).format(paise / 100)
}

export function canBook(event) {
  return event.is_active &&
    event.available_seats > 0 &&
    new Date(event.event_date_time) > new Date()
}

export function canCancel(booking) {
  return booking.status === 'CONFIRMED' &&
    new Date(booking.event.event_date_time) > new Date()
}

export function formatDate(date) {
  return new Date(date).toLocaleString('en-IN')
}