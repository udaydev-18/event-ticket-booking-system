import { useState, useEffect } from 'react'
import {
  BrowserRouter, Routes, Route,
  Link, Navigate, useNavigate
} from 'react-router-dom'

import api, { getError } from './api'
import { formatPrice, formatDate, canBook, canCancel } from './utils'


function Auth({ register, onLogin }) {
  const navigate = useNavigate()
  const [form, setForm] = useState({
    name: '', email: '', password: ''
  })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function submit(e) {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      if (register) {
        await api.post('/auth/register', form)
        navigate('/login')
      } else {
        const res = await api.post('/auth/login', {
          email: form.email,
          password: form.password
        })

        localStorage.setItem('token', res.data.access_token)

        const profile = await api.get('/auth/me')
        onLogin(profile.data)
        navigate('/')
      }
    } catch (err) {
      setError(getError(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-card">
      <h1>{register ? 'Create Account' : 'Welcome Back'}</h1>
      <p className="muted">Your next experience starts here.</p>

      <form onSubmit={submit} className="space-y-4">
        {register && (
          <input required placeholder="Full name"
            value={form.name}
            onChange={e => setForm({
              ...form, name: e.target.value
            })} />
        )}

        <input required type="email" placeholder="Email address"
          value={form.email}
          onChange={e => setForm({
            ...form, email: e.target.value
          })} />

        <input required type="password" placeholder="Password"
          minLength={register ? 8 : 1}
          value={form.password}
          onChange={e => setForm({
            ...form, password: e.target.value
          })} />

        {error && <p className="error">{error}</p>}

        <button className="primary w-full" disabled={loading}>
          {loading ? 'Please wait...' :
            register ? 'Register' : 'Login'}
        </button>
      </form>

      <p className="mt-5 text-center">
        {register ? 'Already registered? ' : 'New to EventHub? '}
        <Link className="text-blue-600"
          to={register ? '/login' : '/register'}>
          {register ? 'Login' : 'Create account'}
        </Link>
      </p>
    </div>
  )
}


function EventCard({ event, refresh }) {
  const [tickets, setTickets] = useState(1)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function book() {
    setLoading(true)
    setError('')
    setMessage('')

    try {
      await api.post(`/events/${event.id}/book`, {
        tickets: Number(tickets)
      })

      setMessage('Booking confirmed!')
      refresh()
    } catch (err) {
      setError(getError(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <article className="event-card">
      <div className="event-banner">
        <span>{event.category}</span>
        <h2>{event.name}</h2>
      </div>

      <div className="p-5 space-y-3">
        <p className="muted">{event.event_code}</p>
        <p>Location: {event.venue}</p>
        <p>Date: {formatDate(event.event_date_time)}</p>

        <div className="flex justify-between items-center">
          <strong className="text-xl text-blue-700">
            {formatPrice(event.ticket_price)}
          </strong>
          <span className="tag">
            {event.available_seats} seats left
          </span>
        </div>

        {canBook(event) && (
          <div className="flex gap-3 items-center">
            <label>Tickets</label>
            <input type="number" min="1"
              max={event.available_seats}
              value={tickets}
              onChange={e => setTickets(e.target.value)} />
          </div>
        )}

        {canBook(event) && (
          <p>Total: {formatPrice(
            event.ticket_price * Number(tickets)
          )}</p>
        )}

        <button className="primary w-full"
          disabled={
            loading || !canBook(event) ||
            !Number.isInteger(Number(tickets)) ||
            Number(tickets) < 1 ||
            Number(tickets) > event.available_seats
          }
          onClick={book}>
          {loading ? 'Booking...' :
            !canBook(event) ? 'Unavailable' : 'Book Tickets'}
        </button>

        {message && <p className="success">{message}</p>}
        {error && <p className="error">{error}</p>}
      </div>
    </article>
  )
}


function Events() {
  const [events, setEvents] = useState([])
  const [filters, setFilters] = useState({
    name: '', venue: '', category: '',
    min_price: '', max_price: '',
    start_date: '', end_date: ''
  })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  async function loadEvents(activeFilters = filters) {
    setLoading(true)
    setError('')

    try {
      const params = {}

      Object.entries(activeFilters).forEach(([key, value]) => {
        if (value !== '') {
          if (key.includes('price')) {
            params[key] = Math.round(Number(value) * 100)
          } else if (key.includes('date')) {
            params[key] = new Date(value).toISOString()
          } else {
            params[key] = value
          }
        }
      })

      const res = await api.get('/events/search', { params })
      setEvents(res.data)
    } catch (err) {
      setError(getError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { loadEvents() }, [])

  function clearFilters() {
    const empty = Object.fromEntries(
      Object.keys(filters).map(key => [key, ''])
    )

    setFilters(empty)
    loadEvents(empty)
  }

  return (
    <main className="container-page">
      <section className="hero">
        <p>DISCOVER. BOOK. EXPERIENCE.</p>
        <h1>Find your next unforgettable event.</h1>
        <p>Explore upcoming events and reserve your tickets.</p>
      </section>

      <form className="panel my-6"
        onSubmit={e => {
          e.preventDefault()
          loadEvents()
        }}>

        <h2>Find Events</h2>

        <div className="grid md:grid-cols-3 gap-3">
          {Object.keys(filters).map(key => (
            <label key={key} className="text-sm">
              {key.replaceAll('_', ' ')}
              {key.includes('price') && ' (₹)'}

              <input
                type={key.includes('date') ? 'datetime-local' :
                  key.includes('price') ? 'number' : 'text'}
                min={key.includes('price') ? 0 : undefined}
                step={key.includes('price') ? '0.01' : undefined}
                value={filters[key]}
                onChange={e => setFilters({
                  ...filters, [key]: e.target.value
                })}
              />
            </label>
          ))}
        </div>

        <div className="flex gap-3 mt-4">
          <button className="primary">Search</button>
          <button type="button" className="secondary"
            onClick={clearFilters}>Clear</button>
        </div>
      </form>

      <h2 className="mb-4">Available Events</h2>

      {error && <p className="error">{error}</p>}
      {loading && <p>Loading events...</p>}

      {!loading && !error && events.length === 0 &&
        <p className="panel">No matching events found.</p>}

      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
        {events.map(event => (
          <EventCard key={event.id} event={event}
            refresh={() => loadEvents()} />
        ))}
      </div>
    </main>
  )
}


function MyBookings() {
  const [bookings, setBookings] = useState([])
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(true)

  async function load() {
    try {
      const res = await api.get('/bookings/me')
      setBookings(res.data)
    } catch (err) {
      setError(getError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  async function cancel(id) {
    if (!window.confirm('Cancel this booking?')) return

    setError('')
    setMessage('')

    try {
      await api.post(`/bookings/${id}/cancel`)
      setMessage('Booking cancelled successfully.')
      load()
    } catch (err) {
      setError(getError(err))
    }
  }

  return (
    <main className="container-page">
      <h1>My Bookings</h1>
      <p className="muted mb-6">Manage your ticket reservations.</p>

      {error && <p className="error">{error}</p>}
      {message && <p className="success">{message}</p>}
      {loading && <p>Loading bookings...</p>}

      {!loading && !error && bookings.length === 0 &&
        <div className="panel">
          <p>You have no bookings yet.</p>
          <Link to="/" className="text-blue-600">
            Explore Events
          </Link>
        </div>}

      <div className="grid md:grid-cols-2 gap-5">
        {bookings.map(booking => (
          <article className="panel space-y-3" key={booking.id}>
            <div className="flex justify-between items-center">
              <h2>{booking.event.name}</h2>
              <span className={
                booking.status === 'CONFIRMED' ?
                  'tag' : 'cancelled-tag'
              }>
                {booking.status}
              </span>
            </div>

            <p>Booking ID: #{booking.id}</p>
            <p>Venue: {booking.event.venue}</p>
            <p>Event: {formatDate(booking.event.event_date_time)}</p>
            <p>Tickets: {booking.tickets}</p>
            <p>Booked: {formatDate(booking.booked_at)}</p>
            <strong>{formatPrice(booking.total_price)}</strong>

            <button className="danger w-full"
              disabled={!canCancel(booking)}
              onClick={() => cancel(booking.id)}>
              Cancel Booking
            </button>
          </article>
        ))}
      </div>
    </main>
  )
}


const emptyEvent = {
  event_code: '', name: '', venue: '', category: '',
  event_date_time: '', ticket_price: '', available_seats: ''
}


function Admin() {
  const [events, setEvents] = useState([])
  const [form, setForm] = useState(emptyEvent)
  const [editing, setEditing] = useState(null)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function load() {
    try {
      const res = await api.get('/events')
      setEvents(res.data)
    } catch (err) {
      setError(getError(err))
    }
  }

  useEffect(() => { load() }, [])

  async function save(e) {
    e.preventDefault()
    setError('')
    setMessage('')

    try {
      const data = {
        ...form,
        event_date_time: new Date(
          form.event_date_time
        ).toISOString(),
        ticket_price: Math.round(Number(form.ticket_price) * 100),
        available_seats: Number(form.available_seats)
      }

      if (editing) {
        delete data.available_seats
        await api.put(`/events/${editing}`, data)
      } else {
        await api.post('/events', data)
      }

      setMessage(editing ? 'Event updated.' : 'Event created.')
      setForm(emptyEvent)
      setEditing(null)
      load()
    } catch (err) {
      setError(getError(err))
    }
  }

  function edit(event) {
    const date = new Date(event.event_date_time)

    const localDate = new Date(
      date.getTime() - date.getTimezoneOffset() * 60000
    ).toISOString().slice(0, 16)

    setEditing(event.id)

    setForm({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      event_date_time: localDate,
      ticket_price: event.ticket_price / 100,
      available_seats: event.available_seats
    })

    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  async function remove(id) {
    if (!window.confirm('Delete this event?')) return

    setError('')
    setMessage('')

    try {
      await api.delete(`/events/${id}`)
      setMessage('Event deleted.')
      load()
    } catch (err) {
      setError(getError(err))
    }
  }

  async function addSeats(id) {
    const input = window.prompt('Number of seats to add:')

    if (input === null) return

    const seats = Number(input)

    if (!Number.isInteger(seats) || seats <= 0) {
      setError('Enter a positive whole number.')
      return
    }

    setError('')
    setMessage('')

    try {
      await api.post(`/events/${id}/add-seats`, { seats })
      setMessage('Seats added successfully.')
      load()
    } catch (err) {
      setError(getError(err))
    }
  }

  return (
    <main className="container-page">
      <h1>Admin Dashboard</h1>
      <p className="muted mb-6">Manage events and seat availability.</p>

      <div className="grid grid-cols-2 gap-4 mb-6">
        <div className="panel">
          <p>Total Active Events</p>
          <h1>{events.length}</h1>
        </div>
        <div className="panel">
          <p>Available Seats</p>
          <h1>{events.reduce(
            (sum, event) => sum + event.available_seats, 0
          )}</h1>
        </div>
      </div>

      {error && <p className="error">{error}</p>}
      {message && <p className="success">{message}</p>}

      <form className="panel mb-6" onSubmit={save}>
        <h2 className="mb-4">
          {editing ? 'Edit Event' : 'Create Event'}
        </h2>

        <div className="grid md:grid-cols-2 gap-4">
          {Object.keys(form).map(key => (
            <label key={key}>
              {key.replaceAll('_', ' ')}
              {key === 'ticket_price' && ' (₹)'}

              <input required
                disabled={editing !== null &&
                  key === 'available_seats'}
                type={key === 'event_date_time' ?
                  'datetime-local' :
                  ['ticket_price', 'available_seats'].includes(key) ?
                    'number' : 'text'}
                min={['ticket_price', 'available_seats'].includes(key)
                  ? 0 : undefined}
                step={key === 'ticket_price' ? '0.01' : undefined}
                value={form[key]}
                onChange={e => setForm({
                  ...form, [key]: e.target.value
                })}
              />
            </label>
          ))}
        </div>

        <div className="flex gap-3 mt-4">
          <button className="primary">
            {editing ? 'Update Event' : 'Create Event'}
          </button>

          {editing && (
            <button type="button" className="secondary"
              onClick={() => {
                setEditing(null)
                setForm(emptyEvent)
              }}>
              Cancel Edit
            </button>
          )}
        </div>
      </form>

      <h2 className="mb-4">Manage Events</h2>

      <div className="panel overflow-x-auto">
        <table className="w-full text-left">
          <thead>
            <tr>
              <th>Event</th>
              <th>Price</th>
              <th>Seats</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {events.map(event => (
              <tr key={event.id}>
                <td>
                  <strong>{event.name}</strong>
                  <p className="muted">{event.event_code}</p>
                </td>
                <td>{formatPrice(event.ticket_price)}</td>
                <td>{event.available_seats}</td>
                <td>
                  <div className="flex gap-2 flex-wrap">
                    <button className="secondary"
                      onClick={() => edit(event)}>Edit</button>
                    <button className="primary"
                      onClick={() => addSeats(event.id)}>
                      Add Seats
                    </button>
                    <button className="danger"
                      onClick={() => remove(event.id)}>
                      Delete
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {events.length === 0 && <p>No events created yet.</p>}
      </div>
    </main>
  )
}


function App() {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    async function checkLogin() {
      try {
        if (localStorage.getItem('token')) {
          const res = await api.get('/auth/me')
          setUser(res.data)
        }
      } catch {
        localStorage.removeItem('token')
      } finally {
        setLoading(false)
      }
    }

    checkLogin()
  }, [])

  function logout() {
    localStorage.removeItem('token')
    setUser(null)
  }

  if (loading) return <p className="p-8">Loading EventHub...</p>

  return (
    <BrowserRouter>
      <nav className="navbar">
        <Link to="/" className="brand">EventHub</Link>

        <div className="flex gap-4 items-center flex-wrap">
          {user ? (
            <>
              <Link to="/">Events</Link>
              <Link to="/bookings">My Bookings</Link>

              {user.role === 'ADMIN' &&
                <Link to="/admin">Admin Dashboard</Link>}

              <span>{user.name}</span>

              <button className="secondary" onClick={logout}>
                Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login">Login</Link>
              <Link to="/register">Register</Link>
            </>
          )}
        </div>
      </nav>

      <Routes>
        <Route path="/login" element={
          user ? <Navigate to="/" /> :
            <Auth key="login" onLogin={setUser} />
        } />

        <Route path="/register" element={
          user ? <Navigate to="/" /> :
            <Auth key="register" register onLogin={setUser} />
        } />

        <Route path="/" element={
          user ? <Events /> : <Navigate to="/login" />
        } />

        <Route path="/bookings" element={
          user ? <MyBookings /> : <Navigate to="/login" />
        } />

        <Route path="/admin" element={
          user?.role === 'ADMIN' ?
            <Admin /> : <Navigate to="/" />
        } />

        <Route path="*" element={<Navigate to="/" />} />
      </Routes>

      <footer className="footer">
        EventHub — Event Ticket Booking System
      </footer>
    </BrowserRouter>
  )
}

export default App
