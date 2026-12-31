use std::{env, fs, path::Path};

fn is_blocked(name: &str) -> bool {
    let lower = name.to_ascii_lowercase();
    matches!(
        lower.as_str(),
        ".env" | ".env.local" | ".env.production" |
        "panzz-config.php" | "id_rsa" | "id_ed25519"
    ) || [".pem", ".p12", ".pfx", ".key"]
        .iter()
        .any(|suffix| lower.ends_with(suffix))
}

fn walk(path: &Path, findings: &mut Vec<String>) {
    let Some(name) = path.file_name().and_then(|v| v.to_str()) else {
        return;
    };
    if [".git", "node_modules", "vendor", ".venv", "__pycache__"].contains(&name) {
        return;
    }
    if is_blocked(name) {
        findings.push(path.display().to_string());
    }
    if path.is_dir() {
        if let Ok(entries) = fs::read_dir(path) {
            for entry in entries.flatten() {
                walk(&entry.path(), findings);
            }
        }
    }
}

fn main() {
    let root = env::args().nth(1).unwrap_or_else(|| ".".to_string());
    let mut findings = Vec::new();
    walk(Path::new(&root), &mut findings);
    if findings.is_empty() {
        println!("Rust repository guard passed: no blocked secret/key filenames found.");
    } else {
        eprintln!("Potentially sensitive files found:");
        for item in findings {
            eprintln!(" - {item}");
        }
        std::process::exit(1);
    }
}
