import { describe, expect, it } from 'vitest';

import { completeTask, createTask } from './core.ts';

describe('createTask', () => {
  it('creates a task with trimmed title', () => {
    const result = createTask('t-1', '  write tests  ');

    expect(result.ok).toBe(true);
    if (result.ok) {
      expect(result.value).toEqual({ id: 't-1', title: 'write tests', done: false });
    }
  });

  it('rejects an empty id', () => {
    const result = createTask('  ', 'title');

    expect(result.ok).toBe(false);
    if (!result.ok) {
      expect(result.error).toBe('id must not be empty');
    }
  });

  it('rejects an empty title', () => {
    const result = createTask('t-1', '   ');

    expect(result.ok).toBe(false);
    if (!result.ok) {
      expect(result.error).toBe('title must not be empty');
    }
  });
});

describe('completeTask', () => {
  it('does not mutate the original task', () => {
    const task = { id: 't-1', title: 'write tests', done: false };
    const completed = completeTask(task);

    expect(task.done).toBe(false);
    expect(completed.done).toBe(true);
  });
});
