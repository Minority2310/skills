import { TaskList } from "./task-list";

export default function Home() {
  return (
    <main>
      <h1>Hello Vite+</h1>
      <TaskList initial={["ship it"]} />
    </main>
  );
}
