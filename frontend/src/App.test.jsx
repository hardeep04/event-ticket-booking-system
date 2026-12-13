
import { describe, it, expect, beforeEach, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import App from "./App";

const { mockGet, mockPost } = vi.hoisted(() => ({
  mockGet: vi.fn(),
  mockPost: vi.fn(),
}));

vi.mock("./services/api", () => ({
  default: {
    get: mockGet,
    post: mockPost,
    patch: vi.fn(),
    delete: vi.fn(),
  },
}));

const sampleEvent = {
  id: 1,
  event_code: "EVT001",
  name: "Music Festival",
  venue: "City Stadium",
  category: "Music",
  date_time: "2027-06-15T18:00:00Z",
  ticket_price: "500.00",
  seats_available: 100,
};

const sampleBooking = {
  id: 10,
  event: sampleEvent,
  tickets: 2,
  total_price: "1000.00",
  booked_at: "2026-12-13T10:00:00Z",
  status: "CONFIRMED",
};

describe("Ticketly frontend", () => {
  beforeEach(() => {
    localStorage.clear();
    mockGet.mockReset();
    mockPost.mockReset();

    mockGet.mockResolvedValue({ data: [sampleEvent] });
    mockPost.mockResolvedValue({
      data: { access: "access-token", refresh: "refresh-token" },
    });

    vi.stubGlobal("confirm", vi.fn(() => true));
  });

  it("renders the login page", () => {
    render(<App />);

    expect(
      screen.getByRole("heading", { name: "Welcome back" })
    ).toBeInTheDocument();

    expect(
      screen.getByPlaceholderText("Enter your username")
    ).toBeInTheDocument();
  });

  it("allows a user to log in and displays upcoming events", async () => {
    const user = userEvent.setup();
    render(<App />);

    await user.type(
      screen.getByPlaceholderText("Enter your username"),
      "testuser"
    );
    await user.type(
      screen.getByPlaceholderText("Enter your password"),
      "password123"
    );
    await user.click(screen.getByRole("button", { name: "Sign in" }));

    expect(mockPost).toHaveBeenCalledWith("/auth/login/", {
      username: "testuser",
      password: "password123",
    });

    expect(await screen.findByText("Music Festival")).toBeInTheDocument();
    expect(localStorage.getItem("access_token")).toBe("access-token");
    expect(localStorage.getItem("refresh_token")).toBe("refresh-token");
  });

  it("allows a user to open registration form", async () => {
    const user = userEvent.setup();
    render(<App />);

    await user.click(screen.getByRole("button", { name: "Register" }));

    expect(
      screen.getByRole("heading", { name: "Create your account" })
    ).toBeInTheDocument();

    expect(screen.getByPlaceholderText("you@example.com")).toBeInTheDocument();
  });

  it("registers a user and then logs them in", async () => {
    const user = userEvent.setup();
    render(<App />);

    await user.click(screen.getByRole("button", { name: "Register" }));

    await user.type(
      screen.getByPlaceholderText("Enter your username"),
      "newuser"
    );
    await user.type(
      screen.getByPlaceholderText("you@example.com"),
      "new@example.com"
    );
    await user.type(
      screen.getByPlaceholderText("Enter your password"),
      "password123"
    );

    await user.click(screen.getByRole("button", { name: "Create account" }));

    await waitFor(() => {
      expect(mockPost).toHaveBeenNthCalledWith(
        1,
        "/auth/register/",
        {
          username: "newuser",
          email: "new@example.com",
          password: "password123",
        }
      );
    });

    expect(mockPost).toHaveBeenNthCalledWith(2, "/auth/login/", {
      username: "newuser",
      password: "password123",
    });

    expect(await screen.findByText("Music Festival")).toBeInTheDocument();
  });

  it("loads and searches events", async () => {
    const user = userEvent.setup();
    localStorage.setItem("access_token", "test-token");
    localStorage.setItem("username", "testuser");

    render(<App />);

    expect(await screen.findByText("Music Festival")).toBeInTheDocument();

    const search = screen.getByPlaceholderText("Search events...");
    await user.type(search, "Jazz");

    await waitFor(() => {
      expect(mockGet).toHaveBeenLastCalledWith("/events/", {
        params: { search: "Jazz" },
      });
    });
  });

  it("books tickets successfully", async () => {
    const user = userEvent.setup();
    localStorage.setItem("access_token", "test-token");
    localStorage.setItem("username", "testuser");

    render(<App />);

    await user.click(
      await screen.findByRole("button", { name: "Book now" })
    );

    await user.clear(screen.getByRole("spinbutton"));
    await user.type(screen.getByRole("spinbutton"), "2");

    await user.click(
      screen.getByRole("button", { name: "Confirm booking" })
    );

    await waitFor(() => {
      expect(mockPost).toHaveBeenCalledWith("/bookings/", {
        event_id: 1,
        tickets: 2,
      });
    });

    expect(
      await screen.findByText("Tickets booked successfully!")
    ).toBeInTheDocument();
  });

  it("rejects an invalid ticket quantity in the UI", async () => {
    const user = userEvent.setup();
    localStorage.setItem("access_token", "test-token");
    localStorage.setItem("username", "testuser");

    render(<App />);

    await user.click(
      await screen.findByRole("button", { name: "Book now" })
    );

    await user.clear(screen.getByRole("spinbutton"));
    await user.type(screen.getByRole("spinbutton"), "0");

    await user.click(
      screen.getByRole("button", { name: "Confirm booking" })
    );

    expect(
      await screen.findByText("Please enter a valid ticket quantity.")
    ).toBeInTheDocument();

    expect(mockPost).not.toHaveBeenCalledWith(
      "/bookings/",
      expect.anything()
    );
  });

  it("displays the user's bookings", async () => {
    const user = userEvent.setup();
    localStorage.setItem("access_token", "test-token");
    localStorage.setItem("username", "testuser");

    mockGet.mockImplementation((url) => {
      if (url === "/bookings/my/") {
        return Promise.resolve({ data: [sampleBooking] });
      }
      return Promise.resolve({ data: [sampleEvent] });
    });

    render(<App />);

    await user.click(screen.getByRole("button", { name: "My Bookings" }));

    expect(
    await screen.findByRole("heading", { name: "My Bookings" })
    ).toBeInTheDocument();
    expect(await screen.findByText("Music Festival")).toBeInTheDocument();
    expect(await screen.findByText("CONFIRMED")).toBeInTheDocument();
  });

  it("cancels a confirmed booking", async () => {
    const user = userEvent.setup();
    localStorage.setItem("access_token", "test-token");
    localStorage.setItem("username", "testuser");

    mockGet.mockImplementation((url) => {
      if (url === "/bookings/my/") {
        return Promise.resolve({ data: [sampleBooking] });
      }
      return Promise.resolve({ data: [sampleEvent] });
    });

    render(<App />);

    await user.click(screen.getByRole("button", { name: "My Bookings" }));

    await user.click(
      await screen.findByRole("button", { name: "Cancel booking" })
    );

    await waitFor(() => {
      expect(mockPost).toHaveBeenCalledWith("/bookings/10/cancel/");
    });

    expect(
      await screen.findByText("Booking cancelled successfully.")
    ).toBeInTheDocument();
  });

  it("logs out and clears stored authentication data", async () => {
    const user = userEvent.setup();
    localStorage.setItem("access_token", "test-token");
    localStorage.setItem("refresh_token", "refresh-token");
    localStorage.setItem("username", "testuser");

    render(<App />);

    await screen.findByText("Music Festival");
    await user.click(screen.getByRole("button", { name: "Logout" }));

    expect(localStorage.getItem("access_token")).toBeNull();
    expect(localStorage.getItem("refresh_token")).toBeNull();
    expect(localStorage.getItem("username")).toBeNull();

    expect(
      screen.getByRole("heading", { name: "Welcome back" })
    ).toBeInTheDocument();
  });
});
