use std::{
    env,
    io::{Read, Write},
    net::{SocketAddr, TcpStream},
    process::ExitCode,
    time::Duration,
};

use {{crate_name}}::{Store, app};
use tokio::net::TcpListener;

#[tokio::main]
async fn main() -> ExitCode {
    if env::args().any(|argument| argument == "--healthcheck") {
        return healthcheck();
    }

    let host = env::var("HOST").unwrap_or_else(|_| "0.0.0.0".to_owned());
    let port = env::var("PORT").unwrap_or_else(|_| "8080".to_owned());
    let address: SocketAddr = format!("{host}:{port}")
        .parse()
        .expect("invalid HOST or PORT");
    let listener = TcpListener::bind(address)
        .await
        .unwrap_or_else(|error| panic!("failed to bind {address}: {error}"));

    println!(
        "{}",
        serde_json::json!({ "level": "info", "message": "listening", "address": address })
    );

    axum::serve(listener, app(Store::new()))
        .with_graceful_shutdown(async {
            let _ = tokio::signal::ctrl_c().await;
        })
        .await
        .expect("server failed");
    ExitCode::SUCCESS
}

fn healthcheck() -> ExitCode {
    let port = env::var("PORT").unwrap_or_else(|_| "8080".to_owned());
    let Ok(port) = port.parse::<u16>() else {
        return ExitCode::FAILURE;
    };
    let Ok(mut stream) = TcpStream::connect(("127.0.0.1", port)) else {
        return ExitCode::FAILURE;
    };
    let _ = stream.set_read_timeout(Some(Duration::from_secs(3)));
    let request = "GET /healthz HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n";
    if stream.write_all(request.as_bytes()).is_err() {
        return ExitCode::FAILURE;
    }

    let mut response = String::new();
    if stream.read_to_string(&mut response).is_err() {
        return ExitCode::FAILURE;
    }
    if response.starts_with("HTTP/1.1 200") {
        ExitCode::SUCCESS
    } else {
        ExitCode::FAILURE
    }
}
