import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { TaskList } from "./task-list";

describe("TaskList", () => {
  it("renders initial tasks", () => {
    render(<TaskList initial={["ship it"]} />);

    expect(screen.getByText("ship it")).toBeInTheDocument();
  });

  it("adds a task", async () => {
    const user = userEvent.setup();
    render(<TaskList initial={[]} />);

    await user.click(screen.getByRole("button", { name: "add task" }));

    expect(screen.getAllByRole("listitem")).toHaveLength(1);
  });
});
