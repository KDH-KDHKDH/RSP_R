#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "${SCRIPT_DIR}/.." && pwd)"
cd "${REPO_ROOT}"

FORCE_RERUN=0
SKIP_SYNC=0

usage() {
  cat <<'EOF'
Usage: ./scripts/run_chengdu_official_pipeline.sh [options]

Options:
  --force       Remove completed official Chengdu outputs and rerun from scratch.
  --no-sync     Skip `uv sync --python 3.12 --group dev`.
  -h, --help    Show this help message.

Default behavior:
  1. sync the root uv environment
  2. launch missing official Chengdu tuned5 benchmarks in parallel

This script only launches the seven project-side official Chengdu runs.
It does not clean unrelated artifacts and does not rebuild comparison outputs.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --force)
      FORCE_RERUN=1
      shift
      ;;
    --no-sync)
      SKIP_SYNC=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

PIPELINE_LOG_DIR="${REPO_ROOT}/artifacts/logs"
mkdir -p "${PIPELINE_LOG_DIR}"
PIPELINE_LOG="${PIPELINE_LOG_DIR}/chengdu_official_pipeline_$(date +%Y%m%d_%H%M%S).log"
exec > >(tee -a "${PIPELINE_LOG}") 2>&1

timestamp() {
  date '+%F %T'
}

log() {
  printf '[%s] %s\n' "$(timestamp)" "$*"
}

QUEUED_PIDS=()
QUEUED_LABELS=()
QUEUED_RESULT_DIRS=()

require_file() {
  local path="$1"
  [[ -f "${path}" ]] || {
    log "Missing required file: ${path}"
    exit 1
  }
}

remove_path_if_exists() {
  local path="$1"
  if [[ -e "${path}" ]]; then
    log "Remove ${path}"
    rm -rf "${path}"
  fi
}

run_if_missing() {
  local label="$1"
  local command_script="$2"
  local config_path="$3"
  local result_dir="$4"

  local benchmark_report="${result_dir}/benchmark_report.json"
  local result_json="${result_dir}/result.json"

  require_file "${config_path}"
  require_file "${command_script}"

  if [[ ${FORCE_RERUN} -eq 1 ]]; then
    remove_path_if_exists "${result_dir}"
  fi

  if [[ -s "${benchmark_report}" && -s "${result_json}" ]]; then
    log "Skip ${label}: completed result already exists"
    return 0
  fi

  mkdir -p "$(dirname -- "${result_dir}")"
  log "Run ${label}"
  uv run python "${command_script}" "${config_path}"

  if [[ ! -s "${benchmark_report}" || ! -s "${result_json}" ]]; then
    log "Run ${label} finished without complete benchmark outputs"
    exit 1
  fi
}

queue_if_missing() {
  local label="$1"
  local command_script="$2"
  local config_path="$3"
  local result_dir="$4"

  local benchmark_report="${result_dir}/benchmark_report.json"
  local result_json="${result_dir}/result.json"

  require_file "${config_path}"
  require_file "${command_script}"

  if [[ ${FORCE_RERUN} -eq 1 ]]; then
    remove_path_if_exists "${result_dir}"
  fi

  if [[ -s "${benchmark_report}" && -s "${result_json}" ]]; then
    log "Skip ${label}: completed result already exists"
    return 0
  fi

  mkdir -p "$(dirname -- "${result_dir}")"
  log "Launch ${label} in background"
  uv run python "${command_script}" "${config_path}" &
  QUEUED_PIDS+=("$!")
  QUEUED_LABELS+=("${label}")
  QUEUED_RESULT_DIRS+=("${result_dir}")
}

wait_for_queued() {
  local group_name="$1"
  local failed=0
  local index=0

  if [[ ${#QUEUED_PIDS[@]} -eq 0 ]]; then
    log "Phase ${group_name}: nothing launched"
    return 0
  fi

  log "Wait for phase ${group_name}: ${#QUEUED_PIDS[@]} job(s)"
  for index in "${!QUEUED_PIDS[@]}"; do
    local pid="${QUEUED_PIDS[$index]}"
    local label="${QUEUED_LABELS[$index]}"
    local result_dir="${QUEUED_RESULT_DIRS[$index]}"
    local benchmark_report="${result_dir}/benchmark_report.json"
    local result_json="${result_dir}/result.json"

    if wait "${pid}"; then
      if [[ -s "${benchmark_report}" && -s "${result_json}" ]]; then
        log "Completed ${label}"
      else
        log "Run ${label} finished without complete benchmark outputs"
        failed=1
      fi
    else
      log "Run ${label} failed"
      failed=1
    fi
  done

  QUEUED_PIDS=()
  QUEUED_LABELS=()
  QUEUED_RESULT_DIRS=()

  if [[ ${failed} -ne 0 ]]; then
    exit 1
  fi
}

log "Pipeline log: ${PIPELINE_LOG}"

if [[ ${SKIP_SYNC} -eq 0 ]]; then
  log "Sync uv environment"
  uv sync --python 3.12 --group dev
fi

log "Python version"
uv run python -V

log "Launch all seven Chengdu official jobs in parallel"
queue_if_missing \
  "DDP_R Chengdu official" \
  "${REPO_ROOT}/DDP_R/scripts/run_batch.py" \
  "${REPO_ROOT}/DDP_R/configs/runs/chengdu_weekday_peak_tuned5_official.yaml" \
  "${REPO_ROOT}/DDP_R/artifacts/official/benchmarks/chengdu_weekday_peak_tuned5_v1/chengdu_weekday_peak_tuned5_official"

queue_if_missing \
  "GP3_R Chengdu official" \
  "${REPO_ROOT}/GP3_R/scripts/run_batch.py" \
  "${REPO_ROOT}/GP3_R/configs/runs/chengdu_weekday_peak_tuned5_official.yaml" \
  "${REPO_ROOT}/GP3_R/artifacts/official/benchmarks/chengdu_weekday_peak_tuned5_v1/chengdu_weekday_peak_tuned5_official"

queue_if_missing \
  "CTD_R Chengdu official" \
  "${REPO_ROOT}/CTD_R/scripts/run_batch.py" \
  "${REPO_ROOT}/CTD_R/configs/runs/chengdu_weekday_peak_tuned5_official.json" \
  "${REPO_ROOT}/CTD_R/artifacts/official/benchmarks/chengdu_weekday_peak_tuned5_v1/chengdu_weekday_peak_tuned5_official"

queue_if_missing \
  "SEGAC_R Chengdu official" \
  "${REPO_ROOT}/SEGAC_R/scripts/run_batch.py" \
  "${REPO_ROOT}/SEGAC_R/configs/runs/chengdu_weekday_peak_tuned5_official.yaml" \
  "${REPO_ROOT}/SEGAC_R/artifacts/official/benchmarks/chengdu_weekday_peak_tuned5_v1/chengdu_weekday_peak_tuned5_official"

queue_if_missing \
  "GE_DDRL_R Chengdu official" \
  "${REPO_ROOT}/GE_DDRL_R/scripts/run_batch.py" \
  "${REPO_ROOT}/GE_DDRL_R/configs/runs/chengdu_weekday_peak_tuned5_official.yaml" \
  "${REPO_ROOT}/GE_DDRL_R/artifacts/official/benchmarks/chengdu_weekday_peak_tuned5_v1/chengdu_weekday_peak_tuned5_official"

queue_if_missing \
  "FMA_R Chengdu official" \
  "${REPO_ROOT}/FMA_R/scripts/run_batch.py" \
  "${REPO_ROOT}/FMA_R/configs/runs/chengdu_weekday_peak_tuned5_official.yaml" \
  "${REPO_ROOT}/FMA_R/artifacts/official/benchmarks/chengdu_weekday_peak_tuned5_v1/chengdu_weekday_peak_tuned5_official"

queue_if_missing \
  "GP4_R Chengdu official" \
  "${REPO_ROOT}/GP4_R/scripts/run_batch.py" \
  "${REPO_ROOT}/GP4_R/configs/runs/chengdu_weekday_peak_tuned5_official.yaml" \
  "${REPO_ROOT}/GP4_R/artifacts/official/benchmarks/chengdu_weekday_peak_tuned5_v1/chengdu_weekday_peak_tuned5_official"
wait_for_queued "all_projects"

log "Run launch phase completed"
