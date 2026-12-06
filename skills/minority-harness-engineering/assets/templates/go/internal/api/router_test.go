package api

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"

	"{{go_module}}/internal/task"
)

func TestHealth(t *testing.T) {
	server := New(task.NewStore())
	request := httptest.NewRequest(http.MethodGet, "/healthz", nil)
	recorder := httptest.NewRecorder()

	server.ServeHTTP(recorder, request)

	if recorder.Code != http.StatusOK {
		t.Fatalf("status = %d, want 200", recorder.Code)
	}
}

func TestCreateAndComplete(t *testing.T) {
	server := New(task.NewStore())

	create := httptest.NewRequest(http.MethodPost, "/tasks", strings.NewReader(`{"id":"t-1","title":"ship it"}`))
	create.Header.Set("content-type", "application/json")
	created := httptest.NewRecorder()
	server.ServeHTTP(created, create)
	if created.Code != http.StatusCreated {
		t.Fatalf("create status = %d, want 201", created.Code)
	}

	complete := httptest.NewRequest(http.MethodPost, "/tasks/t-1/complete", nil)
	completed := httptest.NewRecorder()
	server.ServeHTTP(completed, complete)
	if completed.Code != http.StatusOK {
		t.Fatalf("complete status = %d, want 200", completed.Code)
	}
}

func TestCreateRejectsEmptyTitle(t *testing.T) {
	server := New(task.NewStore())
	request := httptest.NewRequest(http.MethodPost, "/tasks", strings.NewReader(`{"id":"t-1","title":"  "}`))
	recorder := httptest.NewRecorder()

	server.ServeHTTP(recorder, request)

	if recorder.Code != http.StatusBadRequest {
		t.Fatalf("status = %d, want 400", recorder.Code)
	}
}
