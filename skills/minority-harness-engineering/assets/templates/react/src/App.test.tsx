import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { App } from "./App";

describe("App", () => {
  it("renders the heading", () => {
    render(<App />);

    expect(screen.getByRole("heading", { name: "Hello Vite+" })).toBeInTheDocument();
  });

  it("increments the counter", async () => {
    const user = userEvent.setup();
    render(<App />);

    await user.click(screen.getByRole("button"));

    expect(screen.getByRole("button")).toHaveTextContent("count is 1");
  });
});
