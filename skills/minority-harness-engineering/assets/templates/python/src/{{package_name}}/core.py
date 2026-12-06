from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Ok[T]:
    value: T


@dataclass(frozen=True)
class Err[E]:
    error: E


type Result[T, E] = Ok[T] | Err[E]


@dataclass(frozen=True)
class Task:
    id: str
    title: str
    done: bool = False


def create_task(task_id: str, title: str) -> Result[Task, str]:
    if not task_id.strip():
        return Err("id must not be empty")
    if not title.strip():
        return Err("title must not be empty")
    return Ok(Task(id=task_id.strip(), title=title.strip()))


def complete_task(task: Task) -> Task:
    return replace(task, done=True)
