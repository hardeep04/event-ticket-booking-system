
import { describe, it, expect, beforeEach, vi } from "vitest";
import axios from "axios";
import AxiosMockAdapter from "axios-mock-adapter";
import api from "./api";

const mock = new AxiosMockAdapter(api);

describe("API service", () => {
  beforeEach(() => {
    localStorage.clear();
    mock.reset();
    vi.restoreAllMocks();
  });

  it("attaches the access token to API requests", async () => {
    localStorage.setItem("access_token", "test-access-token");

    mock.onGet("/events/").reply((config) => {
      return [
        200,
        {
          authorization: config.headers.Authorization,
        },
      ];
    });

    const response = await api.get("/events/");

    expect(response.data.authorization).toBe(
      "Bearer test-access-token"
    );
  });

  it("refreshes an expired access token and retries the request", async () => {
    localStorage.setItem("access_token", "expired-access-token");
    localStorage.setItem("refresh_token", "valid-refresh-token");

    const refreshSpy = vi.spyOn(axios, "post").mockResolvedValue({
      data: {
        access: "new-access-token",
      },
    });

    // First request fails because the access token is expired.
    // The retried request succeeds with the refreshed token.
    mock.onGet("/events/").replyOnce(401, {
      detail: "Token is invalid or expired.",
    });

    mock.onGet("/events/").replyOnce((config) => {
      return [
        200,
        {
          authorization: config.headers.Authorization,
        },
      ];
    });

    const response = await api.get("/events/");

    expect(refreshSpy).toHaveBeenCalledWith(
      "/api/auth/refresh/",
      {
        refresh: "valid-refresh-token",
      },
      expect.objectContaining({
        headers: expect.objectContaining({
          "Content-Type": "application/json",
        }),
      })
    );

    expect(localStorage.getItem("access_token")).toBe(
      "new-access-token"
    );

    expect(response.data.authorization).toBe(
      "Bearer new-access-token"
    );
  });

  it("does not attempt refresh when the refresh token is missing", async () => {
    localStorage.setItem("access_token", "expired-access-token");

    const refreshSpy = vi.spyOn(axios, "post");

    mock.onGet("/events/").reply(401, {
      detail: "Token is invalid or expired.",
    });

    await expect(api.get("/events/")).rejects.toMatchObject({
      response: {
        status: 401,
      },
    });

    expect(refreshSpy).not.toHaveBeenCalled();

    expect(localStorage.getItem("access_token")).toBeNull();
  });
});
