use std::{
    collections::HashMap,
    sync::{Arc, Mutex},
};

use axum::{
    Json, Router,
    extract::{Path, State},
    http::StatusCode,
    response::{IntoResponse, Response},
    routing::{get, post},
};
use serde::{Deserialize, Serialize};
use serde_json::json;

#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Task {
    pub id: String,
    pub title: String,
    pub done: bool,
}

#[derive(Clone, Default)]
pub struct Store {
    inner: Arc<Mutex<HashMap<String, Task>>>,
}

impl Store {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn create(&self, id: &str, title: &str) -> Result<Task, &'static str> {
        let id = id.trim();
        let title = title.trim();
        if id.is_empty() {
            return Err("id must not be empty");
        }
        if title.is_empty() {
            return Err("title must not be empty");
        }

        let task = Task {
            id: id.to_owned(),
            title: title.to_owned(),
            done: false,
        };
        self.inner
            .lock()
            .expect("store lock poisoned")
            .insert(id.to_owned(), task.clone());
        Ok(task)
    }

    pub fn complete(&self, id: &str) -> Result<Task, &'static str> {
        let mut tasks = self.inner.lock().expect("store lock poisoned");
        let task = tasks.get_mut(id).ok_or("task not found")?;
        task.done = true;
        Ok(task.clone())
    }

    pub fn list(&self) -> Vec<Task> {
        let tasks = self.inner.lock().expect("store lock poisoned");
        let mut values: Vec<Task> = tasks.values().cloned().collect();
        values.sort_by(|left, right| left.id.cmp(&right.id));
        values
    }
}

pub fn app(store: Store) -> Router {
    Router::new()
        .route("/healthz", get(health))
        .route("/tasks", get(list).post(create))
        .route("/tasks/{id}/complete", post(complete))
        .with_state(store)
}

async fn health() -> Json<serde_json::Value> {
    Json(json!({ "status": "ok" }))
}

async fn list(State(store): State<Store>) -> Json<Vec<Task>> {
    Json(store.list())
}

#[derive(Deserialize)]
struct CreateBody {
    id: String,
    title: String,
}

async fn create(State(store): State<Store>, Json(body): Json<CreateBody>) -> Response {
    match store.create(&body.id, &body.title) {
        Ok(task) => (StatusCode::CREATED, Json(task)).into_response(),
        Err(message) => {
            (StatusCode::BAD_REQUEST, Json(json!({ "error": message }))).into_response()
        }
    }
}

async fn complete(State(store): State<Store>, Path(id): Path<String>) -> Response {
    match store.complete(&id) {
        Ok(task) => (StatusCode::OK, Json(task)).into_response(),
        Err("task not found") => {
            (StatusCode::NOT_FOUND, Json(json!({ "error": "not_found" }))).into_response()
        }
        Err(message) => {
            (StatusCode::BAD_REQUEST, Json(json!({ "error": message }))).into_response()
        }
    }
}
