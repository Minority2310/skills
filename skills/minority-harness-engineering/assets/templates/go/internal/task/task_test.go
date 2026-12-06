package task

import (
	"errors"
	"testing"
)

func TestCreateTrimsTitle(t *testing.T) {
	store := NewStore()

	created, err := store.Create("t-1", "  write tests  ")

	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if created.Title != "write tests" {
		t.Fatalf("title = %q, want %q", created.Title, "write tests")
	}
}

func TestCreateRejectsEmptyFields(t *testing.T) {
	store := NewStore()

	if _, err := store.Create("  ", "title"); !errors.Is(err, ErrIDRequired) {
		t.Fatalf("err = %v, want ErrIDRequired", err)
	}
	if _, err := store.Create("t-1", "  "); !errors.Is(err, ErrTitleRequired) {
		t.Fatalf("err = %v, want ErrTitleRequired", err)
	}
}

func TestCompleteIsIdempotent(t *testing.T) {
	store := NewStore()
	if _, err := store.Create("t-1", "ship it"); err != nil {
		t.Fatal(err)
	}

	first, err := store.Complete("t-1")
	if err != nil {
		t.Fatal(err)
	}
	second, err := store.Complete("t-1")
	if err != nil {
		t.Fatal(err)
	}

	if !first.Done || !second.Done {
		t.Fatal("task should be done")
	}
}

func TestCompleteMissingTask(t *testing.T) {
	store := NewStore()

	if _, err := store.Complete("missing"); !errors.Is(err, ErrNotFound) {
		t.Fatalf("err = %v, want ErrNotFound", err)
	}
}
