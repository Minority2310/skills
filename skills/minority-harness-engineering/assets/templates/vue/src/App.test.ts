import { fireEvent, render, screen } from "@testing-library/vue";
import { describe, expect, it } from "vitest";

import App from "./App.vue";

describe("App", () => {
  it("renders the heading", () => {
    render(App);

    expect(screen.getByRole("heading", { name: "Hello Vite+" })).toBeInTheDocument();
  });

  it("increments the counter", async () => {
    render(App);

    await fireEvent.click(screen.getByRole("button"));

    expect(screen.getByRole("button")).toHaveTextContent("count is 1");
  });
});
