import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, expect, it } from "vitest";
import App from "@/App";

beforeEach(() => {
  localStorage.clear();
  sessionStorage.setItem("hasVisited", "true");
  window.history.pushState({}, "", "/profile");
});

const signIn = async (username: string, password: string) => {
  await screen.findByLabelText("Password");
  fireEvent.change(screen.getByLabelText("Email or username"), { target: { value: username } });
  fireEvent.change(screen.getByLabelText("Password"), { target: { value: password } });
  fireEvent.click(screen.getByRole("button", { name: "Sign In" }));
};

it("blocks a wrong password", async () => {
  render(<App />);
  await signIn("Admin", "wrong");
  expect(await screen.findByText("Incorrect username or password.")).toBeInTheDocument();
  expect(window.location.pathname).toBe("/login");
});

it("signs the admin in, survives a reload, and signs out", async () => {
  const first = render(<App />);
  await signIn("Admin", "admin123");
  await waitFor(() => expect(window.location.pathname).toBe("/dashboard"));

  first.unmount();
  render(<App />);
  fireEvent.click(await screen.findByRole("button", { name: "Sign out" }));
  await waitFor(() => expect(window.location.pathname).toBe("/login"));
});
