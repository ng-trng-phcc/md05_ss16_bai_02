#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
jar=target/logging-profile-demo.jar
[[ -f "$jar" && -f src/main/resources/logback-spring.xml ]] || { echo 'Missing JAR or Logback configuration' >&2; exit 1; }
mkdir -p logs docs/evidence
run_dir=$(mktemp -d logs/verification-XXXXXX)
events=30000
payload=1024
printf '%s\n' "$(date +%F)" > docs/evidence/run-date.txt
printf 'run directory: %s\nstart: %s\ncommand: java -jar %s --spring.profiles.active=prod --demo.rotation.enabled=true --demo.rotation.events=%s --demo.rotation.payload-size=%s --demo.rotation.log-dir=%s\n' "$run_dir" "$(date --iso-8601=seconds)" "$jar" "$events" "$payload" "$run_dir" > docs/evidence/run-details.txt
if timeout 120s java -jar "$jar" --spring.profiles.active=prod --demo.rotation.enabled=true --demo.rotation.events="$events" --demo.rotation.payload-size="$payload" --demo.rotation.log-dir="$run_dir" > docs/evidence/execution-output.txt 2>&1; then
 printf 'exit status: 0\nend: %s\n' "$(date --iso-8601=seconds)" >> docs/evidence/run-details.txt
else
 status=$?; printf 'exit status: %s\nend: %s\n' "$status" "$(date --iso-8601=seconds)" >> docs/evidence/run-details.txt; exit "$status"
fi
python3 scripts/analyze-rolling-logs.py "$run_dir" "$events"
