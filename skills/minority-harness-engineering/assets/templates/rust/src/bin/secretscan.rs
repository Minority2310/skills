use std::{env, fs, path::Path, process::ExitCode};

fn main() -> ExitCode {
    let root = env::args().nth(1).unwrap_or_else(|| ".".to_owned());
    let mut failed = false;
    walk(Path::new(&root), &mut failed);
    if failed {
        eprintln!("secret scan failed");
        return ExitCode::FAILURE;
    }
    println!("secret scan passed");
    ExitCode::SUCCESS
}

fn walk(directory: &Path, failed: &mut bool) {
    let Ok(entries) = fs::read_dir(directory) else {
        return;
    };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.is_dir() {
            if matches!(
                path.file_name().and_then(|name| name.to_str()),
                Some(".git" | "target" | "node_modules")
            ) {
                continue;
            }
            walk(&path, failed);
            continue;
        }
        if path.file_name().and_then(|name| name.to_str()) == Some("secretscan.rs") {
            continue;
        }
        if !matches!(
            path.extension().and_then(|value| value.to_str()),
            Some("rs" | "toml" | "yaml" | "yml")
        ) {
            continue;
        }
        let Ok(content) = fs::read_to_string(&path) else {
            continue;
        };
        for (number, line) in content.lines().enumerate() {
            if let Some(label) = scan(line) {
                eprintln!("{}:{}: {label}", path.display(), number + 1);
                *failed = true;
            }
        }
    }
}

fn scan(line: &str) -> Option<&'static str> {
    if line.contains("AKIA") && line.len() >= 20 {
        return Some("AWS access key");
    }
    if line.contains("PRIVATE KEY-----") {
        return Some("private key");
    }
    let lower = line.to_ascii_lowercase();
    let mentions_secret = lower.contains("api_key")
        || lower.contains("apikey")
        || lower.contains("secret")
        || lower.contains("token");
    if mentions_secret && line.contains('=') {
        let value = line.split_once('=')?.1.trim().trim_matches(['"', '\'']);
        if value.len() >= 16 {
            return Some("hardcoded secret");
        }
    }
    None
}
