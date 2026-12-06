export type Result<T, E> = { ok: true; value: T } | { ok: false; error: E };

export function ok<T>(value: T): Result<T, never> {
  return { ok: true, value };
}

export function err<E>(error: E): Result<never, E> {
  return { ok: false, error };
}

export interface Task {
  readonly id: string;
  readonly title: string;
  readonly done: boolean;
}

export function createTask(id: string, title: string): Result<Task, string> {
  if (id.trim() === "") {
    return err("id must not be empty");
  }
  if (title.trim() === "") {
    return err("title must not be empty");
  }
  return ok({ id: id.trim(), title: title.trim(), done: false });
}

export function completeTask(task: Task): Task {
  return { ...task, done: true };
}
