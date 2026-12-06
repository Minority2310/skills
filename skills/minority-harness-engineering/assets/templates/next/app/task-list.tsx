"use client";

import { useState } from "react";

export function TaskList({ initial }: { initial: string[] }) {
  const [tasks, setTasks] = useState(initial);

  return (
    <section>
      <button type="button" onClick={() => setTasks((current) => [...current, "another task"])}>
        add task
      </button>
      <ul>
        {tasks.map((task, index) => (
          <li key={`${task}-${index}`}>{task}</li>
        ))}
      </ul>
    </section>
  );
}
