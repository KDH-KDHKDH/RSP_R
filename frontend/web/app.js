const BUNDLE_PATH = "./data/result_explorer_bundle.json";

const METRIC_LABELS = {
  empirical_mean_std_objective: "均值-标准差目标",
  empirical_sota_at_T: "准时率",
  mean_score: "平均得分",
  sota_lower_bound: "SOTA 下界",
  success_rate: "成功率",
  empirical_mean: "经验均值",
  empirical_std: "经验标准差",
  empirical_t_alpha: "经验 tα",
  competitive_ratio: "竞争比",
  failure_rate: "失败率",
  time_budget: "时间预算",
  let_cost: "LET 代价",
  objective_value: "规划目标",
  relative_gap: "相对差距",
  best_metric: "最佳指标",
  train_mean_score: "训练侧均值",
  std_score: "得分标准差",
  baseline_metric_value: "基线路径指标",
  on_time_lower_diff: "下界差值",
  empirical_mean_time: "经验均时",
  empirical_std_time: "经验方差尺度",
  planned_mean_time: "规划均时",
  sample_count: "评测样本数",
  decision_value: "决策值",
  baseline_path_mean: "基线路径均值",
  baseline_path_var: "基线路径方差",
};

const TASK_FAMILY_LABELS = {
  "Mean-Std": "均值-标准差",
  SOTA: "准时到达",
  CTP: "旅行者问题",
  "Bound/Approximation": "界/近似",
  Universal: "泛化分布",
};

const TIMING_LABELS = {
  offline_time_s: "离线耗时",
  decision_time_s: "决策耗时",
  total_time_s: "总耗时",
  train_time_s: "训练耗时",
  online_time_s: "在线耗时",
};

const COMMON_TIME_ORDER = [
  "timing.offline_time_s",
  "timing.decision_time_s",
  "timing.total_time_s",
];

const state = {
  bundle: null,
  activeMapId: null,
  activeOd: null,
  selectedAlgorithms: new Set(),
};

const mapSelect = document.querySelector("#map-select");
const odSelect = document.querySelector("#od-select");
const algorithmList = document.querySelector("#algorithm-list");
const mapMeta = document.querySelector("#map-meta");
const graphCaption = document.querySelector("#graph-caption");
const legend = document.querySelector("#legend");
const graphSvg = document.querySelector("#graph-svg");
const resultsGrid = document.querySelector("#results-grid");
const algorithmItemTemplate = document.querySelector("#algorithm-item-template");
const resultCardTemplate = document.querySelector("#result-card-template");

bootstrap().catch((error) => {
  console.error(error);
  resultsGrid.innerHTML = `<div class="empty-state">加载前端 bundle 失败：${escapeHtml(error.message)}</div>`;
});

async function bootstrap() {
  const response = await fetch(BUNDLE_PATH);
  if (!response.ok) {
    throw new Error(`bundle request failed: ${response.status}`);
  }
  state.bundle = await response.json();
  populateMapSelect();
  bindEvents();
  refreshView();
}

function bindEvents() {
  mapSelect.addEventListener("change", () => {
    state.activeMapId = mapSelect.value;
    const activeMap = getActiveMap();
    state.selectedAlgorithms = new Set(activeMap.algorithms.map((algorithm) => algorithm.project));
    state.activeOd = activeMap.available_ods[0]?.label ?? null;
    refreshView();
  });

  odSelect.addEventListener("change", () => {
    state.activeOd = odSelect.value;
    refreshView();
  });
}

function populateMapSelect() {
  const maps = state.bundle.maps;
  mapSelect.innerHTML = maps
    .map((map) => `<option value="${escapeHtml(map.map_id)}">${escapeHtml(map.label)}</option>`)
    .join("");
  state.activeMapId = maps[0]?.map_id ?? null;
  state.activeOd = maps[0]?.available_ods[0]?.label ?? null;
}

function refreshView() {
  const activeMap = getActiveMap();
  if (!activeMap) {
    return;
  }
  populateOdSelect(activeMap);
  populateAlgorithmChecklist(activeMap);
  renderMeta(activeMap);
  renderLegend(activeMap);
  renderGraph(activeMap);
  renderResults(activeMap);
}

function getActiveMap() {
  return state.bundle.maps.find((map) => map.map_id === state.activeMapId) ?? null;
}

function populateOdSelect(activeMap) {
  odSelect.innerHTML = activeMap.available_ods
    .map((od) => `<option value="${escapeHtml(od.label)}">${escapeHtml(od.label)}</option>`)
    .join("");
  if (!activeMap.available_ods.some((od) => od.label === state.activeOd)) {
    state.activeOd = activeMap.available_ods[0]?.label ?? null;
  }
  odSelect.value = state.activeOd;
}

function populateAlgorithmChecklist(activeMap) {
  algorithmList.innerHTML = "";
  activeMap.algorithms.forEach((algorithm) => {
    const fragment = algorithmItemTemplate.content.cloneNode(true);
    const checkbox = fragment.querySelector("input");
    const swatch = fragment.querySelector(".swatch");
    const label = fragment.querySelector(".algorithm-name");
    checkbox.checked = state.selectedAlgorithms.has(algorithm.project);
    checkbox.addEventListener("change", () => {
      if (checkbox.checked) {
        state.selectedAlgorithms.add(algorithm.project);
      } else {
        state.selectedAlgorithms.delete(algorithm.project);
      }
      renderLegend(activeMap);
      renderGraph(activeMap);
      renderResults(activeMap);
    });
    swatch.style.background = algorithm.color;
    label.textContent = `${algorithm.label} · ${formatTaskFamily(algorithm.task_family)}`;
    algorithmList.appendChild(fragment);
  });
}

function renderMeta(activeMap) {
  mapMeta.innerHTML = `
    <div><strong>${escapeHtml(activeMap.label)}</strong></div>
    <div>基准面: ${escapeHtml(activeMap.benchmark_name)}</div>
    <div>节点数: ${formatNumber(activeMap.meta.node_count)} · 边数: ${formatNumber(activeMap.meta.edge_count)}</div>
    <div>当前开放 OD: ${formatNumber(activeMap.available_ods.length)}</div>
  `;
}

function renderLegend(activeMap) {
  const algorithms = activeMap.algorithms.filter((algorithm) => state.selectedAlgorithms.has(algorithm.project));
  legend.innerHTML = algorithms
    .map(
      (algorithm) => `
        <span class="legend-item">
          <span class="swatch" style="background:${algorithm.color}"></span>
          ${escapeHtml(algorithm.label)}
        </span>
      `,
    )
    .join("");
}

function renderGraph(activeMap) {
  const odLabel = state.activeOd;
  graphCaption.textContent = odLabel ? `${activeMap.label} · ${odLabel}` : activeMap.label;
  const [origin, destination] = odLabel.split("->").map((value) => Number(value));
  const graph = activeMap.graph;
  const nodeLookup = new Map(graph.nodes.map((node) => [node.id, node]));
  const visibleResults = getVisibleResults(activeMap);

  const baseEdges = graph.edges
    .map((edge) => {
      const fromNode = nodeLookup.get(edge.from);
      const toNode = nodeLookup.get(edge.to);
      return `<line class="edge-base" x1="${scaleX(fromNode.x)}" y1="${scaleY(fromNode.y)}" x2="${scaleX(
        toNode.x,
      )}" y2="${scaleY(toNode.y)}"></line>`;
    })
    .join("");

  const baseNodes = graph.nodes
    .map((node) => `<circle class="node-base" cx="${scaleX(node.x)}" cy="${scaleY(node.y)}" r="2"></circle>`)
    .join("");

  const overlays = [];
  const labels = new Map();
  visibleResults.forEach((result) => {
    const points = result.path_nodes
      .map((nodeId) => {
        const node = nodeLookup.get(nodeId);
        if (!node) {
          return null;
        }
        labels.set(nodeId, { node, color: result.color });
        return `${scaleX(node.x)},${scaleY(node.y)}`;
      })
      .filter(Boolean)
      .join(" ");

    if (points) {
      overlays.push(`<polyline class="edge-path" points="${points}" stroke="${result.color}" opacity="0.88"></polyline>`);
    }
  });

  const highlightNodes = [origin, destination]
    .concat(...visibleResults.map((result) => result.path_nodes))
    .filter((value, index, array) => array.indexOf(value) === index)
    .map((nodeId) => {
      const node = nodeLookup.get(nodeId);
      if (!node) {
        return "";
      }
      const radius = nodeId === origin || nodeId === destination ? 7 : 4.5;
      return `<circle class="node-path" cx="${scaleX(node.x)}" cy="${scaleY(node.y)}" r="${radius}" fill="#fff6eb"></circle>`;
    })
    .join("");

  const labelMarkup = Array.from(labels.entries())
    .filter(([nodeId]) => nodeId === origin || nodeId === destination || labels.size <= 14)
    .map(([nodeId, meta]) => {
      const x = scaleX(meta.node.x);
      const y = scaleY(meta.node.y);
      return `<text class="node-label" x="${x + 8}" y="${y - 8}">${escapeHtml(String(nodeId))}</text>`;
    })
    .join("");

  graphSvg.innerHTML = `
    <g>${baseEdges}</g>
    <g>${baseNodes}</g>
    <g>${overlays.join("")}</g>
    <g>${highlightNodes}</g>
    <g>${labelMarkup}</g>
  `;
}

function renderResults(activeMap) {
  const visibleResults = getVisibleResults(activeMap);
  if (!visibleResults.length) {
    resultsGrid.innerHTML = `<div class="empty-state">当前选择下没有可展示的算法结果。</div>`;
    return;
  }
  resultsGrid.innerHTML = "";
  visibleResults.forEach((result) => {
    const fragment = resultCardTemplate.content.cloneNode(true);
    fragment.querySelector(".card-title").textContent = result.algorithm_label;
    fragment.querySelector(".card-subtitle").textContent = `${formatTaskFamily(result.task_family)} · ${result.od}`;
    fragment.querySelector(".card-metric").textContent = `${formatMetricName(result.primary_metric_name)}: ${formatValue(
      result.primary_metric_value,
    )}`;
    fragment.querySelector(".path-value").textContent = result.path_nodes.join(" → ");

    const statsGrid = fragment.querySelector(".stats-grid");
    const rows = buildMetricRows(result);
    statsGrid.innerHTML = rows.join("");
    resultsGrid.appendChild(fragment);
  });
}

function getVisibleResults(activeMap) {
  const activeAlgorithms = activeMap.algorithms
    .filter((algorithm) => state.selectedAlgorithms.has(algorithm.project))
    .map((algorithm) => algorithm.project);
  return activeMap.results
    .filter((result) => result.od === state.activeOd && activeAlgorithms.includes(result.project))
    .map((result) => ({
      ...result,
      color: activeMap.algorithms.find((algorithm) => algorithm.project === result.project)?.color ?? "#333",
    }));
}

function renderStatRow(name, value) {
  return `
    <div class="stat-row">
      <span class="stat-name">${escapeHtml(name)}</span>
      <span class="stat-value">${escapeHtml(value)}</span>
    </div>
  `;
}

function buildMetricRows(result) {
  const rows = [];
  COMMON_TIME_ORDER.forEach((path) => {
    const value = getByPath(result, path);
    if (value === null || value === undefined) {
      return;
    }
    const labelKey = path.split(".").pop();
    const label = formatMetricName(labelKey);
    const text = `${formatValue(value)} s`;
    rows.push(renderStatRow(label, text));
  });
  return rows;
}

function formatMetricName(name) {
  return TIMING_LABELS[name] ?? METRIC_LABELS[name] ?? name;
}

function formatTaskFamily(name) {
  return TASK_FAMILY_LABELS[name] ?? name;
}

function formatValue(value) {
  if (typeof value === "number") {
    if (Number.isInteger(value) && Math.abs(value) < 1000) {
      return String(value);
    }
    if (Math.abs(value) >= 1000) {
      return value.toFixed(0);
    }
    if (Math.abs(value) >= 10) {
      return value.toFixed(3);
    }
    return value.toFixed(4);
  }
  return String(value);
}

function formatNumber(value) {
  return new Intl.NumberFormat("zh-CN").format(value);
}

function getByPath(payload, path) {
  return String(path)
    .split(".")
    .reduce((current, key) => (current == null ? undefined : current[key]), payload);
}

function scaleX(value) {
  return 70 + value * 860;
}

function scaleY(value) {
  return 60 + value * 580;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}
