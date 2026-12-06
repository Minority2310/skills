package task

import (
	"errors"
	"sort"
	"strings"
	"sync"
)

var (
	ErrIDRequired    = errors.New("id must not be empty")
	ErrTitleRequired = errors.New("title must not be empty")
	ErrNotFound      = errors.New("task not found")
)

type Task struct {
	ID    string `json:"id"`
	Title string `json:"title"`
	Done  bool   `json:"done"`
}

type Store struct {
	mu    sync.RWMutex
	tasks map[string]Task
}

func NewStore() *Store {
	return &Store{tasks: make(map[string]Task)}
}

func (s *Store) Create(id, title string) (Task, error) {
	id = strings.TrimSpace(id)
	title = strings.TrimSpace(title)
	if id == "" {
		return Task{}, ErrIDRequired
	}
	if title == "" {
		return Task{}, ErrTitleRequired
	}

	s.mu.Lock()
	defer s.mu.Unlock()

	created := Task{ID: id, Title: title}
	s.tasks[id] = created
	return created, nil
}

func (s *Store) Complete(id string) (Task, error) {
	s.mu.Lock()
	defer s.mu.Unlock()

	existing, ok := s.tasks[id]
	if !ok {
		return Task{}, ErrNotFound
	}
	existing.Done = true
	s.tasks[id] = existing
	return existing, nil
}

func (s *Store) List() []Task {
	s.mu.RLock()
	defer s.mu.RUnlock()

	ids := make([]string, 0, len(s.tasks))
	for id := range s.tasks {
		ids = append(ids, id)
	}
	sort.Strings(ids)

	result := make([]Task, 0, len(ids))
	for _, id := range ids {
		result = append(result, s.tasks[id])
	}
	return result
}
