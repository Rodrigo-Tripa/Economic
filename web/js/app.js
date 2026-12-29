const form = document.getElementById("dataset-form");
const datasetCodeInput = document.getElementById("dataset-code");
const geoInput = document.getElementById("geo");
const extraParamsInput = document.getElementById("extra-params");
const periodStartInput = document.getElementById("period-start");
const periodEndInput = document.getElementById("period-end");
const submitButton = document.getElementById("submit-button");
const resetButton = document.getElementById("reset-button");
const copyButton = document.getElementById("copy-button");
const resultStatus = document.getElementById("result-status");
const resultMetadata = document.getElementById("result-metadata");
const resultOutput = document.getElementById("result-output");
const dimensionFilterSection = document.getElementById("dimension-filters");
const dimensionFilterList = document.getElementById("dimension-filter-list");
const dimensionFilterCount = document.getElementById("dimension-filter-count");
const table = document.getElementById("results-table");
const tableSearch = document.getElementById("table-search");
const tableCount = document.getElementById("table-count");
const tablePrevious = document.getElementById("table-previous");
const tableNext = document.getElementById("table-next");
const tablePageLabel = document.getElementById("table-page");
const chartCanvas = document.getElementById("results-chart");
const chartType = document.getElementById("chart-type");
const chartXDimension = document.getElementById("chart-x-dimension");
const chartSeriesDimension = document.getElementById("chart-series-dimension");
const chartMessage = document.getElementById("chart-message");
const pageSize = 50;

let currentData = null;
let dimensionDefinitions = {};
let activeDatasetCode = "";
let chart = null;
let tablePage = 0;
let tableSort = { key: null, direction: 1 };

function setStatus(message, type = "") {
    resultStatus.textContent = message;
    resultStatus.className = `status-label ${type}`;
}

function setLoading(loading) {
    submitButton.disabled = loading;
    submitButton.querySelector("span:first-child").textContent =
        loading ? "Retrieving..." : "Retrieve dataset";
}

function isTimeDimension(code) {
    return ["time", "time_period", "year"].includes(code.toLowerCase());
}

function isGeoDimension(code) {
    return ["geo", "country"].includes(code.toLowerCase());
}

function preferredCategory(dimensionCode, categories) {
    const preferredCodes = {
        freq: ["M", "Q", "A"],
        unit: ["PC_ACT", "I15", "PC", "THS_PER"],
        sex: ["T", "TOTAL"],
        age: ["TOTAL"],
        s_adj: ["SA", "SCA", "NSA"],
        coicop: ["CP00"],
    };
    const preferred = preferredCodes[dimensionCode.toLowerCase()] ?? [];
    for (const code of preferred) {
        const match = categories.find(category => category.code === code);
        if (match) return match.code;
    }

    if (dimensionCode.toLowerCase() === "unit") {
        const percentage = categories.find(category =>
            /percent|percentage/i.test(category.label)
        );
        if (percentage) return percentage.code;
        const index = categories.find(category => /index.*2015|2015.*index/i.test(category.label));
        if (index) return index.code;
        return categories[0]?.code;
    }

    return categories.length === 1 ? categories[0].code : undefined;
}

function makeElement(tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (text !== undefined) element.textContent = text;
    return element;
}

function updateFilterSummary(details, dimensionCode) {
    const categories = dimensionDefinitions[dimensionCode]?.categories ?? [];
    const selected = details.querySelectorAll("input[type=checkbox]:checked").length;
    details.querySelector(".dimension-selected-count").textContent =
        selected === categories.length
            ? `All ${categories.length} selected`
            : `${selected} of ${categories.length} selected`;
}

function renderDimensionFilters(dimensions) {
    dimensionDefinitions = dimensions;
    dimensionFilterList.replaceChildren();

    const filterable = Object.values(dimensions).filter(dimension =>
        !isTimeDimension(dimension.code) &&
        !isGeoDimension(dimension.code) &&
        dimension.categories.length > 0
    );
    if (filterable.length === 0) {
        dimensionFilterSection.hidden = true;
        return;
    }

    dimensionFilterSection.hidden = false;
    dimensionFilterCount.textContent = `${filterable.length} available dimensions`;

    for (const dimension of filterable) {
        const code = dimension.code;
        const categories = dimension.categories;

        if (["unit", "freq"].includes(code.toLowerCase())) {
            const group = makeElement("div", "dimension-unit-filter");
            const label = makeElement("label", "", `${dimension.label} (${code})`);
            label.htmlFor = `dimension-${code}`;
            const select = makeElement("select", "dimension-single-select");
            select.id = `dimension-${code}`;
            select.dataset.dimension = code;
            for (const category of categories) {
                const option = makeElement("option", "", `${category.label} (${category.code})`);
                option.value = category.code;
                select.append(option);
            }
            const defaultValue = preferredCategory(code, categories);
            if (defaultValue) select.value = defaultValue;
            group.append(label, select);
            dimensionFilterList.append(group);
            continue;
        }

        const details = makeElement("details", "dimension-filter");
        details.dataset.dimension = code;
        details.open = ["sex", "age", "s_adj"].includes(code.toLowerCase());
        const summary = makeElement("summary");
        summary.append(
            makeElement("strong", "", dimension.label),
            makeElement("span", "dimension-code", code),
            makeElement("span", "dimension-selected-count", "")
        );
        details.append(summary);

        const actions = makeElement("div", "dimension-filter-actions");
        const selectAll = makeElement("button", "text-button", "Select all");
        selectAll.type = "button";
        const clearAll = makeElement("button", "text-button", "Clear");
        clearAll.type = "button";
        actions.append(selectAll, clearAll);

        const search = makeElement("input", "dimension-search");
        search.type = "search";
        search.placeholder = `Search ${dimension.label.toLowerCase()}`;
        search.setAttribute("aria-label", `Search ${dimension.label}`);

        const optionList = makeElement("div", "dimension-options");
        const defaultCode = preferredCategory(code, categories);
        for (const category of categories) {
            const label = makeElement("label", "dimension-option");
            const checkbox = document.createElement("input");
            checkbox.type = "checkbox";
            checkbox.value = category.code;
            checkbox.dataset.dimension = code;
            checkbox.checked = defaultCode
                ? category.code === defaultCode
                : true;
            const name = makeElement("span", "", category.label);
            const categoryCode = makeElement("small", "", category.code);
            label.append(checkbox, name, categoryCode);
            optionList.append(label);
            checkbox.addEventListener("change", () => updateFilterSummary(details, code));
        }

        selectAll.addEventListener("click", () => {
            optionList.querySelectorAll("input[type=checkbox]").forEach(input => {
                input.checked = true;
            });
            updateFilterSummary(details, code);
        });
        clearAll.addEventListener("click", () => {
            optionList.querySelectorAll("input[type=checkbox]").forEach(input => {
                input.checked = false;
            });
            updateFilterSummary(details, code);
        });
        search.addEventListener("input", () => {
            const query = search.value.trim().toLowerCase();
            optionList.querySelectorAll(".dimension-option").forEach(option => {
                option.hidden = !option.textContent.toLowerCase().includes(query);
            });
        });

        details.append(actions, search, optionList);
        updateFilterSummary(details, code);
        dimensionFilterList.append(details);
    }
}

function buildBaseParams() {
    const params = new URLSearchParams();
    const geographies = geoInput.value.split(",").map(value => value.trim()).filter(Boolean);
    if (geographies.length === 0) {
        throw new Error("Enter at least one geographical code, for example PT.");
    }
    geographies.forEach(geo => params.append("geo", geo));

    const start = periodStartInput.value.trim();
    const end = periodEndInput.value.trim();
    if (start && end && start > end) {
        throw new Error("The start period must be earlier than or equal to the end period.");
    }
    if (start) params.append("sinceTimePeriod", start);
    if (end) params.append("untilTimePeriod", end);

    const extra = extraParamsInput.value.trim();
    if (extra) {
        const baseKeys = new Set(params.keys());
        for (const line of extra.split(/\r?\n/)) {
            const separator = line.indexOf("=");
            if (separator < 1) throw new Error(`Invalid parameter format: ${line}`);
            const key = line.slice(0, separator).trim();
            const value = line.slice(separator + 1).trim();
            if (!key || !value) throw new Error(`Invalid parameter: ${line}`);
            if (baseKeys.has(key)) {
                throw new Error(`The advanced parameter "${key}" is already set above.`);
            }
            params.append(key, value);
        }
    }
    return params;
}

function buildQueryParams() {
    const params = buildBaseParams();
    for (const dimension of Object.values(dimensionDefinitions)) {
        const code = dimension.code;
        if (isTimeDimension(code) || isGeoDimension(code)) continue;
        if (params.has(code)) {
            throw new Error(`Remove "${code}" from advanced parameters to use its dimension selector.`);
        }

        if (["unit", "freq"].includes(code.toLowerCase())) {
            const select = [...dimensionFilterList.querySelectorAll("select[data-dimension]")]
                .find(item => item.dataset.dimension === code);
            if (select?.value) params.append(code, select.value);
            continue;
        }

        const selected = [...dimensionFilterList.querySelectorAll(
            "input[type=checkbox]:checked"
        )].filter(input => input.dataset.dimension === code).map(input => input.value);
        if (selected.length === 0) {
            throw new Error(`Select at least one value for ${dimension.label}, or use Select all.`);
        }
        if (selected.length < dimension.categories.length) {
            selected.forEach(value => params.append(code, value));
        }
    }
    return params;
}

async function retrieveDataset(datasetCode, params) {
    const response = await fetch(
        `/datasets/${encodeURIComponent(datasetCode)}/metadata?${params.toString()}`,
        { headers: { Accept: "application/json" } }
    );
    const data = await response.json();
    if (!response.ok) {
        const message = typeof data.detail === "string"
            ? data.detail
            : JSON.stringify(data.detail ?? data);
        throw new Error(`HTTP ${response.status}: ${message}`);
    }
    if (!Array.isArray(data.observations) || !data.dimensions) {
        throw new Error("Eurostat returned data in an unsupported JSON-stat structure.");
    }
    return data;
}

function renderTable(search = "") {
    if (!currentData) return;
    const dimensions = Object.values(currentData.dimensions);
    const dimensionCodes = dimensions.map(dimension => dimension.code);
    const head = table.tHead;
    const body = table.tBodies[0];
    head.replaceChildren();
    body.replaceChildren();
    const headerRow = document.createElement("tr");

    for (const dimension of dimensions) {
        const cell = document.createElement("th");
        const sortButton = makeElement(
            "button",
            "table-sort",
            `${dimension.label}${tableSort.key === dimension.code ? (tableSort.direction === 1 ? " ↑" : " ↓") : ""}`
        );
        sortButton.type = "button";
        sortButton.addEventListener("click", () => {
            if (tableSort.key === dimension.code) tableSort.direction *= -1;
            else tableSort = { key: dimension.code, direction: 1 };
            renderTable(tableSearch.value);
        });
        cell.append(sortButton);
        headerRow.append(cell);
    }
    for (const key of ["value", "status"]) {
        const cell = makeElement("th", "", key === "value" ? "Value" : "Status");
        if (key === "value") {
            const sortButton = makeElement("button", "table-sort", "Value");
            sortButton.type = "button";
            sortButton.addEventListener("click", () => {
                if (tableSort.key === "value") tableSort.direction *= -1;
                else tableSort = { key: "value", direction: 1 };
                renderTable(tableSearch.value);
            });
            cell.replaceChildren(sortButton);
        }
        headerRow.append(cell);
    }
    head.append(headerRow);

    const needle = search.trim().toLowerCase();
    let rows = currentData.observations.filter(row =>
        !needle || Object.values(row).some(value =>
            String(value ?? "").toLowerCase().includes(needle)
        )
    );
    if (tableSort.key) {
        const key = tableSort.key;
        rows = [...rows].sort((left, right) => {
            const leftValue = key === "value" ? left.value : left[key];
            const rightValue = key === "value" ? right.value : right[key];
            const result = typeof leftValue === "number" && typeof rightValue === "number"
                ? leftValue - rightValue
                : String(leftValue ?? "").localeCompare(String(rightValue ?? ""));
            return result * tableSort.direction;
        });
    }

    const pageCount = Math.max(1, Math.ceil(rows.length / pageSize));
    tablePage = Math.min(tablePage, pageCount - 1);
    const pageRows = rows.slice(tablePage * pageSize, (tablePage + 1) * pageSize);
    for (const row of pageRows) {
        const tableRow = document.createElement("tr");
        for (const code of dimensionCodes) {
            tableRow.append(makeElement("td", "", row[code] ?? row.dimensions[code] ?? ""));
        }
        tableRow.append(makeElement(
            "td",
            "",
            row.value == null
                ? "Missing"
                : Number(row.value).toLocaleString(undefined, { maximumFractionDigits: 6 })
        ));
        tableRow.append(makeElement("td", "", row.status ?? ""));
        body.append(tableRow);
    }
    tableCount.textContent = `${rows.length.toLocaleString()} observations`;
    tablePageLabel.textContent = `Page ${tablePage + 1} of ${pageCount}`;
    tablePrevious.disabled = tablePage === 0;
    tableNext.disabled = tablePage >= pageCount - 1;
}

function optionForDimension(code, dimension, selected = false) {
    const option = makeElement("option", "", `${dimension.label} (${code})`);
    option.value = code;
    option.selected = selected;
    return option;
}

function updateChartControls() {
    const dimensions = Object.values(currentData.dimensions);
    const previousX = chartXDimension.value;
    const previousSeries = chartSeriesDimension.value;
    chartXDimension.replaceChildren();
    chartSeriesDimension.replaceChildren();

    for (const dimension of dimensions) {
        chartXDimension.append(optionForDimension(
            dimension.code,
            dimension,
            dimension.code === previousX ||
                (!previousX && isTimeDimension(dimension.code))
        ));
        if (!isTimeDimension(dimension.code) &&
            !["unit", "freq"].includes(dimension.code.toLowerCase())) {
            chartSeriesDimension.append(optionForDimension(
                dimension.code,
                dimension,
                dimension.code === previousSeries
            ));
        }
    }

    const noSplit = makeElement("option", "", "No split");
    noSplit.value = "";
    noSplit.selected = !previousSeries ||
        !dimensions.some(dimension => dimension.code === previousSeries);
    chartSeriesDimension.prepend(noSplit);

    if (!dimensions.some(dimension => dimension.code === previousX)) {
        const time = dimensions.find(dimension => isTimeDimension(dimension.code));
        const geo = dimensions.find(dimension => isGeoDimension(dimension.code));
        chartXDimension.value = (time ?? geo ?? dimensions[0])?.code ?? "";
    }

    const hasTimeAxis = isTimeDimension(chartXDimension.value);
    for (const type of ["line", "area"]) {
        const option = chartType.querySelector(`option[value="${type}"]`);
        option.disabled = !hasTimeAxis;
        if (!hasTimeAxis && chartType.value === type) chartType.value = "bar";
    }
}

function categoryLabel(dimensionCode, categoryCode) {
    const category = currentData.dimensions[dimensionCode]?.categories
        .find(item => item.code === categoryCode);
    return category?.label ?? categoryCode;
}

function buildChart() {
    if (!currentData) return;
    chartMessage.textContent = "";
    if (typeof window.Chart === "undefined") {
        chartMessage.textContent = "The chart library did not load. Check your connection and reload the page.";
        return;
    }

    const xCode = chartXDimension.value;
    const seriesCode = chartSeriesDimension.value;
    const type = chartType.value;
    const chartRows = currentData.observations.filter(row =>
        row.value !== null && row.value !== undefined
    );
    const grouped = new Map();
    const labels = [];
    const seenPairs = new Set();
    let hasDuplicatePoints = false;

    for (const row of chartRows) {
        const xCategory = row.dimensions[xCode];
        if (xCategory === undefined) continue;
        const xLabel = row[xCode] ?? categoryLabel(xCode, xCategory);
        const seriesCategory = seriesCode ? row.dimensions[seriesCode] : "";
        const seriesLabel = seriesCode
            ? (row[seriesCode] ?? categoryLabel(seriesCode, seriesCategory))
            : "Value";
        const pointKey = JSON.stringify([xCategory, seriesCategory]);
        if (seenPairs.has(pointKey)) hasDuplicatePoints = true;
        seenPairs.add(pointKey);
        if (!labels.includes(xLabel)) labels.push(xLabel);
        if (!grouped.has(seriesLabel)) grouped.set(seriesLabel, new Map());
        grouped.get(seriesLabel).set(xLabel, Number(row.value));
    }

    if (hasDuplicatePoints) {
        chartMessage.textContent =
            "There are multiple observations for the selected axis and comparison. Filter the other dimensions to one category, or choose another comparison dimension; the app will not aggregate unrelated values.";
        if (chart) chart.destroy();
        chart = null;
        return;
    }
    if (labels.length === 0) {
        chartMessage.textContent = "No numeric observations are available for this selection.";
        if (chart) chart.destroy();
        chart = null;
        return;
    }
    const palette = ["#bd8cff", "#62d6e8", "#55d6a0", "#ff7185", "#ffd166", "#6ea8fe"];
    const chartJsType = type === "horizontalBar" ? "bar" : type === "area" ? "line" : type;
    const datasets = [...grouped.entries()].map(([name, values], index) => ({
        label: String(name),
        data: labels.map(label => values.get(label) ?? null),
        borderColor: palette[index % palette.length],
        backgroundColor: type === "area"
            ? `${palette[index % palette.length]}55`
            : palette[index % palette.length],
        fill: type === "area",
        tension: 0.2,
    }));

    if (chart) chart.destroy();
    chart = new window.Chart(chartCanvas, {
        type: chartJsType,
        data: { labels, datasets },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: type === "horizontalBar" ? "y" : "x",
            scales: {
                x: {
                    ticks: { color: "#929eaf" },
                    grid: { color: "#252d3b" },
                },
                y: {
                    ticks: { color: "#929eaf" },
                    grid: { color: "#252d3b" },
                },
            },
            plugins: {
                legend: { labels: { color: "#929eaf" } },
                title: {
                    display: true,
                    text: [
                        currentData.label || activeDatasetCode,
                        currentData.dimensions[xCode]?.label ?? xCode,
                        currentData.dimensions.unit?.categories[0]?.label,
                    ].filter(Boolean).join(" · "),
                    color: "#e8edf5",
                },
                tooltip: { intersect: false, mode: "index" },
            },
        },
    });
    chartMessage.textContent = `Source: ${currentData.source || "Eurostat"} · Values remain in the selected unit; no observations are aggregated.`;
}

function setView(view) {
    document.querySelectorAll(".view-tab").forEach(tab =>
        tab.classList.toggle("active", tab.dataset.view === view)
    );
    document.getElementById("table-view").hidden = view !== "table";
    document.getElementById("chart-view").hidden = view !== "chart";
    resultOutput.hidden = view !== "json";
    document.getElementById("chart-controls").hidden = view !== "chart";
    if (view === "chart") buildChart();
}

function setExportLinks(datasetCode, params) {
    for (const format of ["csv", "xlsx", "json"]) {
        document.getElementById(`export-${format}`).href =
            `/datasets/${encodeURIComponent(datasetCode)}/export?${params.toString()}&format=${format}`;
    }
    document.getElementById("export-actions").hidden = false;
}

function displayError(error) {
    resultOutput.querySelector("code").textContent = error.message;
    resultMetadata.textContent = "The request could not be completed.";
    setStatus("Query failed", "error");
    copyButton.disabled = true;
    setView("json");
}

form.addEventListener("submit", async event => {
    event.preventDefault();
    const datasetCode = datasetCodeInput.value.trim();
    if (!datasetCode) {
        setStatus("Dataset code is required.", "error");
        return;
    }

    setLoading(true);
    setStatus("Retrieving dataset...", "loading");
    resultMetadata.textContent = "Checking dataset dimensions and applying selections.";
    copyButton.disabled = true;
    document.getElementById("export-actions").hidden = true;
    currentData = null;
    table.tHead.replaceChildren();
    table.tBodies[0].replaceChildren();
    tableCount.textContent = "";
    if (chart) chart.destroy();
    chart = null;

    try {
        let params;
        if (activeDatasetCode !== datasetCode || Object.keys(dimensionDefinitions).length === 0) {
            const discoveryParams = buildBaseParams();
            const discovered = await retrieveDataset(datasetCode, discoveryParams);
            activeDatasetCode = datasetCode;
            renderDimensionFilters(discovered.dimensions);
            params = buildQueryParams();
            currentData = params.toString() === discoveryParams.toString()
                ? discovered
                : await retrieveDataset(datasetCode, params);
        } else {
            params = buildQueryParams();
            currentData = await retrieveDataset(datasetCode, params);
        }

        tablePage = 0;
        tableSort = { key: null, direction: 1 };
        renderTable();
        updateChartControls();
        resultOutput.querySelector("code").textContent = JSON.stringify(currentData, null, 2);
        resultMetadata.textContent =
            `${datasetCode} · ${currentData.observations.length.toLocaleString()} observations · ${currentData.source || "Eurostat"}`;
        setStatus("Query successful", "success");
        copyButton.disabled = false;
        setExportLinks(datasetCode, params);
        setView("table");
    } catch (error) {
        displayError(error);
    } finally {
        setLoading(false);
    }
});

resetButton.addEventListener("click", () => {
    currentData = null;
    dimensionDefinitions = {};
    activeDatasetCode = "";
    dimensionFilterSection.hidden = true;
    dimensionFilterList.replaceChildren();
    if (chart) chart.destroy();
    chart = null;
    resultMetadata.textContent = "No dataset retrieved yet.";
    resultOutput.querySelector("code").textContent =
        'Waiting for dataset retrieval...\n\nConfigure a dataset above and click "Retrieve dataset" to begin.';
    table.tHead.replaceChildren();
    table.tBodies[0].replaceChildren();
    tableCount.textContent = "";
    tablePageLabel.textContent = "";
    document.getElementById("export-actions").hidden = true;
    copyButton.disabled = true;
    setStatus("Waiting for query");
    setView("table");
});

copyButton.addEventListener("click", async () => {
    if (!currentData) return;
    try {
        await navigator.clipboard.writeText(JSON.stringify(currentData, null, 2));
        copyButton.textContent = "Copied";
        setTimeout(() => { copyButton.textContent = "Copy JSON"; }, 1500);
    } catch {
        setStatus("Unable to access clipboard.", "error");
    }
});

document.getElementById("download-chart").addEventListener("click", () => {
    if (!chart) {
        chartMessage.textContent = "There is no chart to download for the current selection.";
        return;
    }
    const link = document.createElement("a");
    link.href = chart.toBase64Image("image/png", 1);
    link.download = `${activeDatasetCode}-chart.png`;
    link.click();
});

tableSearch.addEventListener("input", () => {
    tablePage = 0;
    renderTable(tableSearch.value);
});
tablePrevious.addEventListener("click", () => {
    tablePage = Math.max(0, tablePage - 1);
    renderTable(tableSearch.value);
});
tableNext.addEventListener("click", () => {
    tablePage += 1;
    renderTable(tableSearch.value);
});
chartType.addEventListener("change", buildChart);
chartXDimension.addEventListener("change", () => {
    updateChartControls();
    buildChart();
});
chartSeriesDimension.addEventListener("change", buildChart);
document.querySelectorAll(".view-tab").forEach(tab => {
    tab.addEventListener("click", () => setView(tab.dataset.view));
});

async function loadCatalog() {
    try {
        const response = await fetch("/datasets/catalog");
        if (!response.ok) throw new Error(`Catalog request failed: HTTP ${response.status}`);
        const catalog = await response.json();
        const datalist = document.getElementById("dataset-catalog");
        datalist.replaceChildren();
        for (const item of catalog) {
            const option = document.createElement("option");
            option.value = item.code;
            option.label = `${item.name} — ${item.topic}`;
            datalist.append(option);
        }
    } catch (error) {
        console.error("Unable to load the dataset catalog.", error);
    }
}

async function checkApiHealth() {
    const status = document.querySelector(".topbar-status");
    try {
        const response = await fetch("/health");
        if (!response.ok) throw new Error(`Health check failed: HTTP ${response.status}`);
        status.lastChild.textContent = " API online";
    } catch {
        status.lastChild.textContent = " API offline";
        status.querySelector(".status-dot").classList.add("offline");
    }
}

loadCatalog();
checkApiHealth();
