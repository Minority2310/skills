from {{package_name}}.core import Err, Ok, Task, complete_task, create_task


def test_create_task_trims_title() -> None:
    result = create_task("t-1", "  write tests  ")

    assert isinstance(result, Ok)
    assert result.value == Task(id="t-1", title="write tests", done=False)


def test_create_task_rejects_empty_id() -> None:
    result = create_task("  ", "title")

    assert isinstance(result, Err)
    assert result.error == "id must not be empty"


def test_create_task_rejects_empty_title() -> None:
    result = create_task("t-1", "   ")

    assert isinstance(result, Err)
    assert result.error == "title must not be empty"


def test_complete_task_does_not_mutate_original() -> None:
    task = Task(id="t-1", title="write tests")
    completed = complete_task(task)

    assert task.done is False
    assert completed.done is True
