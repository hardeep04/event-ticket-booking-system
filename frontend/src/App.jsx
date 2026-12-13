
import { useEffect, useState } from "react";
import api from "./services/api";

const money = (value) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
  }).format(Number(value));

const formatDate = (value) =>
  new Date(value).toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });

  const getUserRole = (token) => {
  try {
    const payload = token.split(".")[1];
    const base64 = payload.replace(/-/g, "+").replace(/_/g, "/");
    const decoded = atob(base64.padEnd(Math.ceil(base64.length / 4) * 4, "="));

    return JSON.parse(decoded).is_staff === true;
  } catch {
    return false;
  }
};

function App() {
  const [token, setToken] = useState(
    localStorage.getItem("access_token")
  );
  const [username, setUsername] = useState(
    localStorage.getItem("username") || ""
  );
  
  const [isAdmin, setIsAdmin] = useState(false);

  const [page, setPage] = useState("events");
  const [authMode, setAuthMode] = useState("login");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const [events, setEvents] = useState([]);
  const [bookings, setBookings] = useState([]);

  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [ticketCount, setTicketCount] = useState(1);

  const [authForm, setAuthForm] = useState({
    username: "",
    email: "",
    password: "",
  });

  const [eventForm, setEventForm] = useState({
    event_code: "",
    name: "",
    venue: "",
    category: "",
    date_time: "",
    ticket_price: "",
    seats_available: "",
  });

  const [seatInputs, setSeatInputs] = useState({});

  const authenticated = Boolean(token);

  function showMessage(text) {
    setMessage(text);
    setError("");
  }

  function showError(err) {
    const data = err.response?.data;
    const message =
      typeof data === "string"
        ? data
        : data
          ? Object.values(data).flat().join(" ")
          : "Something went wrong. Please try again.";

    setError(message);
    setMessage("");
  }

  async function handleAuth(event) {
    event.preventDefault();

    try {
      if (authMode === "register") {
        await api.post("/auth/register/", authForm);
      }

      const response = await api.post("/auth/login/", {
        username: authForm.username,
        password: authForm.password,
      });

      const access = response.data.access;

      const adminStatus = getUserRole(access);
      setIsAdmin(adminStatus);

      localStorage.setItem("access_token", access);
      localStorage.setItem("refresh_token", response.data.refresh);
      localStorage.setItem("username", authForm.username);

      setToken(access);
      setUsername(authForm.username);
      setPage("events");
      setAuthForm({ username: "", email: "", password: "" });
      showMessage("Welcome! You are now logged in.");
    } catch (err) {
      showError(err);
    }
  }

  function logout() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    localStorage.removeItem("username");

    setToken(null);
    setUsername("");
    setEvents([]);
    setBookings([]);
    setSelectedEvent(null);
    setPage("events");
    showMessage("You have been logged out.");
    setIsAdmin(false);
  }

  async function loadEvents() {
    try {
      const params = {};

      if (search.trim()) params.search = search.trim();
      if (category) params.category = category;

      const response = await api.get("/events/", { params });
      setEvents(response.data);
    } catch (err) {
      showError(err);
    }
  }

  async function loadBookings() {
    try {
      const response = await api.get("/bookings/my/");
      setBookings(response.data);
    } catch (err) {
      showError(err);
    }
  }

  useEffect(() => {
    if (authenticated && (page === "events" || page === "admin")) {
      loadEvents();
    }

    if (authenticated && page === "bookings") {
      loadBookings();
    }
  }, [authenticated, page, search, category]);

  useEffect(() => {
    if (page === "admin" && !isAdmin) {
      setPage("events");
    }
  }, [page, isAdmin]);

  async function bookTickets(event) {
    if (!Number.isInteger(Number(ticketCount)) || Number(ticketCount) < 1) {
      setError("Please enter a valid ticket quantity.");
      return;
    }

    try {
      await api.post("/bookings/", {
        event_id: event.id,
        tickets: Number(ticketCount),
      });

      setSelectedEvent(null);
      setTicketCount(1);
      showMessage("Tickets booked successfully!");
      loadEvents();
    } catch (err) {
      showError(err);
    }
  }

  async function cancelBooking(bookingId) {
    if (!window.confirm("Are you sure you want to cancel this booking?")) {
      return;
    }

    try {
      await api.post(`/bookings/${bookingId}/cancel/`);
      showMessage("Booking cancelled successfully.");
      loadBookings();
    } catch (err) {
      showError(err);
    }
  }

  async function createEvent(event) {
    event.preventDefault();

    try {
      await api.post("/events/", {
        ...eventForm,
        ticket_price: Number(eventForm.ticket_price),
        seats_available: Number(eventForm.seats_available),
        date_time: new Date(eventForm.date_time).toISOString(),
      });

      setEventForm({
        event_code: "",
        name: "",
        venue: "",
        category: "",
        date_time: "",
        ticket_price: "",
        seats_available: "",
      });

      showMessage("Event created successfully.");
      loadEvents();
    } catch (err) {
      showError(err);
    }
  }

  async function updateEvent(event) {
    const name = window.prompt("Event name:", event.name);
    if (name === null) return;

    const venue = window.prompt("Venue:", event.venue);
    if (venue === null) return;

    const category = window.prompt("Category:", event.category);
    if (category === null) return;

    try {
      await api.patch(`/events/${event.id}/`, {
        name,
        venue,
        category,
      });

      showMessage("Event updated successfully.");
      loadEvents();
    } catch (err) {
      showError(err);
    }
  }

  async function deleteEvent(eventId) {
    if (!window.confirm("Delete this event?")) return;

    try {
      await api.delete(`/events/${eventId}/`);
      showMessage("Event deleted successfully.");
      loadEvents();
    } catch (err) {
      showError(err);
    }
  }

  async function addSeats(eventId) {
    const seats = Number(seatInputs[eventId]);

    if (!Number.isInteger(seats) || seats < 1) {
      setError("Enter a valid number of seats.");
      return;
    }

    try {
      await api.post(`/events/${eventId}/add-seats/`, { seats });

      setSeatInputs((previous) => ({
        ...previous,
        [eventId]: "",
      }));

      showMessage("Seats added successfully.");
      loadEvents();
    } catch (err) {
      showError(err);
    }
  }

  if (!authenticated) {
    return (
      <div className="auth-page">
        <div className="auth-card">
          <div className="brand">
            <span className="brand-icon">T</span>
            <span>Ticketly</span>
          </div>

          <h1>
            {authMode === "login" ? "Welcome back" : "Create your account"}
          </h1>

          <p className="muted">
            {authMode === "login"
              ? "Sign in to discover and book events."
              : "Join us and start booking your favourite events."}
          </p>

          {error && <div className="alert error">{error}</div>}
          {message && <div className="alert success">{message}</div>}

          <form onSubmit={handleAuth}>
            <label>Username</label>
            <input
              required
              value={authForm.username}
              onChange={(e) =>
                setAuthForm({ ...authForm, username: e.target.value })
              }
              placeholder="Enter your username"
            />

            {authMode === "register" && (
              <>
                <label>Email address</label>
                <input
                  required
                  type="email"
                  value={authForm.email}
                  onChange={(e) =>
                    setAuthForm({ ...authForm, email: e.target.value })
                  }
                  placeholder="you@example.com"
                />
              </>
            )}

            <label>Password</label>
            <input
              required
              minLength={8}
              type="password"
              value={authForm.password}
              onChange={(e) =>
                setAuthForm({ ...authForm, password: e.target.value })
              }
              placeholder="Enter your password"
            />

            <button className="primary-button full-button">
              {authMode === "login" ? "Sign in" : "Create account"}
            </button>
          </form>

          <p className="auth-switch">
            {authMode === "login"
              ? "Don't have an account?"
              : "Already have an account?"}

            <button
              className="text-button"
              onClick={() => {
                setAuthMode(authMode === "login" ? "register" : "login");
                setError("");
                setMessage("");
              }}
            >
              {authMode === "login" ? "Register" : "Login"}
            </button>
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="app-shell">
      <header className="navbar">
        <div className="nav-inner">
          <button className="brand" onClick={() => setPage("events")}>
            <span className="brand-icon">T</span>
            <span>Ticketly</span>
          </button>

          <nav>
            <button
              className={page === "events" ? "nav-link active" : "nav-link"}
              onClick={() => setPage("events")}
            >
              Explore Events
            </button>

            <button
              className={page === "bookings" ? "nav-link active" : "nav-link"}
              onClick={() => setPage("bookings")}
            >
              My Bookings
            </button>

            {isAdmin && (
              <button
                className={page === "admin" ? "nav-link active" : "nav-link"}
                onClick={() => setPage("admin")}
              >
                Admin
              </button>
            )}
          </nav>

          <div className="profile">
            <span className="welcome-user">Hi, {username}</span>
            <button className="logout-button" onClick={logout}>
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="main-content">
        {message && <div className="alert success">{message}</div>}
        {error && <div className="alert error">{error}</div>}

        {page === "events" && (
          <>
            <section className="hero">
              <div>
                <span className="eyebrow">YOUR NEXT EXPERIENCE STARTS HERE</span>
                <h1>Discover events worth remembering.</h1>
                <p>
                  Find your next experience, book your tickets and make
                  unforgettable memories.
                </p>
              </div>
            </section>

            <section className="section-heading">
              <div>
                <h2>Upcoming Events</h2>
                <p className="muted">Explore what's happening next.</p>
              </div>
            </section>

            <div className="filters">
              <input
                placeholder="Search events..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />

              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
              >
                <option value="">All categories</option>
                {[...new Set(events.map((event) => event.category))].map(
                  (item) => (
                    <option key={item} value={item}>
                      {item}
                    </option>
                  )
                )}
              </select>
            </div>

            <div className="event-grid">
              {events.map((event) => (
                <article className="event-card" key={event.id}>
                  <div className="event-art">
                    <span>{event.category}</span>
                    <div className="event-art-letter">
                      {event.name?.charAt(0)?.toUpperCase()}
                    </div>
                  </div>

                  <div className="event-card-body">
                    <span className="event-category">{event.category}</span>
                    <h3>{event.name}</h3>

                    <p className="event-info">📍 {event.venue}</p>
                    <p className="event-info">📅 {formatDate(event.date_time)}</p>

                    <div className="event-card-footer">
                      <div>
                        <strong>{money(event.ticket_price)}</strong>
                        <small>{event.seats_available} seats left</small>
                      </div>

                      <button
                        className="primary-button"
                        disabled={event.seats_available < 1}
                        onClick={() => {
                          setSelectedEvent(event);
                          setTicketCount(1);
                        }}
                      >
                        Book now
                      </button>
                    </div>
                  </div>
                </article>
              ))}
            </div>

            {events.length === 0 && (
              <div className="empty-state">
                <h3>No events found</h3>
                <p>Try changing your search or category filter.</p>
              </div>
            )}
          </>
        )}

        {page === "bookings" && (
          <>
            <section className="section-heading">
              <div>
                <h1>My Bookings</h1>
                <p className="muted">
                  Keep track of your event tickets and reservations.
                </p>
              </div>
            </section>

            {bookings.length === 0 ? (
              <div className="empty-state">
                <h3>No bookings yet</h3>
                <p>Your booked tickets will appear here.</p>
                <button
                  className="primary-button"
                  onClick={() => setPage("events")}
                >
                  Explore events
                </button>
              </div>
            ) : (
              <div className="booking-list">
                {bookings.map((booking) => (
                  <article className="booking-card" key={booking.id}>
                    <div>
                      <span className="event-category">
                        {booking.event.category}
                      </span>
                      <h3>{booking.event.name}</h3>
                      <p className="event-info">📍 {booking.event.venue}</p>
                      <p className="event-info">
                        📅 {formatDate(booking.event.date_time)}
                      </p>
                      <p className="event-info">
                        Booked on: {formatDate(booking.booked_at)}
                      </p>
                    </div>

                    <div className="booking-details">
                      <p>
                        Tickets: <strong>{booking.tickets}</strong>
                      </p>
                      <p>
                        Total: <strong>{money(booking.total_price)}</strong>
                      </p>
                      <span
                        className={
                          booking.status === "CONFIRMED"
                            ? "status confirmed"
                            : "status cancelled"
                        }
                      >
                        {booking.status}
                      </span>

                      {booking.status === "CONFIRMED" &&
                        new Date(booking.event.date_time) > new Date() && (
                          <button
                            className="danger-button"
                            onClick={() => cancelBooking(booking.id)}
                          >
                            Cancel booking
                          </button>
                        )}
                    </div>
                  </article>
                ))}
              </div>
            )}
          </>
        )}

        {page === "admin" && isAdmin && (
          <>
            <section className="section-heading">
              <div>
                <h1>Event Management</h1>
                <p className="muted">
                  Create and manage events, and update available seats.
                </p>
              </div>
            </section>

            <section className="admin-form-card">
              <h2>Create New Event</h2>

              <form className="admin-form" onSubmit={createEvent}>
                <input
                  required
                  placeholder="Event code"
                  value={eventForm.event_code}
                  onChange={(e) =>
                    setEventForm({ ...eventForm, event_code: e.target.value })
                  }
                />

                <input
                  required
                  placeholder="Event name"
                  value={eventForm.name}
                  onChange={(e) =>
                    setEventForm({ ...eventForm, name: e.target.value })
                  }
                />

                <input
                  required
                  placeholder="Venue"
                  value={eventForm.venue}
                  onChange={(e) =>
                    setEventForm({ ...eventForm, venue: e.target.value })
                  }
                />

                <input
                  required
                  placeholder="Category"
                  value={eventForm.category}
                  onChange={(e) =>
                    setEventForm({ ...eventForm, category: e.target.value })
                  }
                />

                <input
                  required
                  type="datetime-local"
                  value={eventForm.date_time}
                  onChange={(e) =>
                    setEventForm({ ...eventForm, date_time: e.target.value })
                  }
                />

                <input
                  required
                  type="number"
                  min="0"
                  step="0.01"
                  placeholder="Ticket price"
                  value={eventForm.ticket_price}
                  onChange={(e) =>
                    setEventForm({
                      ...eventForm,
                      ticket_price: e.target.value,
                    })
                  }
                />

                <input
                  required
                  type="number"
                  min="0"
                  step="1"
                  placeholder="Available seats"
                  value={eventForm.seats_available}
                  onChange={(e) =>
                    setEventForm({
                      ...eventForm,
                      seats_available: e.target.value,
                    })
                  }
                />

                <button className="primary-button">Create event</button>
              </form>
            </section>

            <section className="admin-events">
              <h2>Manage Events</h2>

              {events.map((event) => (
                <article className="admin-event-row" key={event.id}>
                  <div>
                    <strong>{event.name}</strong>
                    <p className="muted">
                      {event.event_code} · {event.venue} ·{" "}
                      {event.seats_available} seats
                    </p>
                  </div>

                  <div className="admin-actions">
                    <input
                      type="number"
                      min="1"
                      step="1"
                      placeholder="Seats"
                      value={seatInputs[event.id] ?? ""}
                      onChange={(e) =>
                        setSeatInputs({
                          ...seatInputs,
                          [event.id]: e.target.value,
                        })
                      }
                    />

                    <button
                      className="secondary-button"
                      onClick={() => addSeats(event.id)}
                    >
                      Add seats
                    </button>

                    <button
                      className="secondary-button"
                      onClick={() => updateEvent(event)}
                    >
                      Edit
                    </button>

                    <button
                      className="danger-button"
                      onClick={() => deleteEvent(event.id)}
                    >
                      Delete
                    </button>
                  </div>
                </article>
              ))}

              {events.length === 0 && (
                <p className="muted">No upcoming events to manage.</p>
              )}
            </section>
          </>
        )}
      </main>

      {selectedEvent && (
        <div
          className="modal-backdrop"
          onClick={() => setSelectedEvent(null)}
        >
          <div className="booking-modal" onClick={(e) => e.stopPropagation()}>
            <button
              className="modal-close"
              onClick={() => setSelectedEvent(null)}
            >
              ×
            </button>

            <span className="event-category">{selectedEvent.category}</span>
            <h2>{selectedEvent.name}</h2>
            <p className="event-info">📍 {selectedEvent.venue}</p>
            <p className="event-info">
              📅 {formatDate(selectedEvent.date_time)}
            </p>

            <label>Number of tickets</label>
            <input
              type="number"
              min="1"
              max={selectedEvent.seats_available}
              step="1"
              value={ticketCount}
              onChange={(e) => setTicketCount(e.target.value)}
            />

            <div className="price-summary">
              <span>Total amount</span>
              <strong>
                {money(selectedEvent.ticket_price * (Number(ticketCount) || 0))}
              </strong>
            </div>

            <button
              className="primary-button full-button"
              onClick={() => bookTickets(selectedEvent)}
            >
              Confirm booking
            </button>
          </div>
        </div>
      )}
    </div>
  );
    
}

export default App;
