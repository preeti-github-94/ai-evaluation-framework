#!/usr/bin/env bash
# Linux x86-64. Download into a private temporary directory and discard on exit.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
pids=()
cleanup() {
  for pid in "${pids[@]}"; do
    kill "$pid" 2>/dev/null || true
    wait "$pid" 2>/dev/null || true
  done
  rm -rf -- "$work"
}
trap cleanup EXIT
fetch() {
  curl --fail --location --silent --show-error --retry 3 --max-time 240 \
    --proto '=https' --proto-redir '=https' "$1" -o "$work/$2"
  printf '%s  %s\n' "$3" "$work/$2" | sha256sum -c -
}

fetch 'https://github.com/ggml-org/llama.cpp/releases/download/b8500/llama-b8500-bin-ubuntu-x64.tar.gz' \
  runtime.tar.gz f143ec751cc9cb5b2276305dd7264d02d95cb8f825e1b914a18d8cc08f1a0039
tar -xzf "$work/runtime.tar.gz" -C "$work"
server=$(find "$work" -type f -name llama-server -print -quit)
test -x "$server"
export LD_LIBRARY_PATH="$(dirname "$server")${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
"$server" --version

start_model() {
  local size=$1 port=$2 checksum=$3 name="Qwen2.5-$1B-Instruct"
  local file="qwen2.5-${size}b-instruct-q4_k_m.gguf"
  echo "Preparing $name"
  fetch "https://huggingface.co/Qwen/$name-GGUF/resolve/main/$file" "$file" "$checksum"
  "$server" -m "$work/$file" --alias "$name" --host 127.0.0.1 --port "$port" \
    -ngl 0 -t 2 -c 1024 -np 1 --seed 42 >"$work/$port.log" 2>&1 &
  local pid=$!
  pids+=("$pid")
  for _ in {1..90}; do
    kill -0 "$pid" 2>/dev/null || break
    if curl -fs "http://127.0.0.1:$port/health" >/dev/null; then return 0; fi
    sleep 1
  done
  tail -n 25 "$work/$port.log" >&2
  return 1
}
start_model 0.5 18080 74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db
start_model 1.5 18081 6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e

# A model-level BLOCK is a valid result. A failed request aborts the experiment.
for suite in scenarios challenge; do
  python3 -m release_eval chat --suite "$suite" --ports 18080 18081 \
    --baseline Qwen2.5-0.5B-Instruct --candidate Qwen2.5-1.5B-Instruct \
    --out "$work/output/$suite"
done
python3 -m experiments.evidence "$work/output" --publish-summary
