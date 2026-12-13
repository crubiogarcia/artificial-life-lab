const NS = "http://www.w3.org/2000/svg";

const selector = document.getElementById("history-world");
const range = document.getElementById("history-range");
const container = document.getElementById("history-charts");
const status = document.getElementById("history-status");

const moduleCache = new Map();

let busy = false;

function svgElement(tag, attrs, text) {

    const element = document.createElementNS(NS, tag);

    for (const [key, value] of Object.entries(attrs)) {
        element.setAttribute(key, value);
    }

    if (text !== undefined) {
        element.textContent = text;
    }

    return element;
}


function drawChart(chart, records) {

    const section = document.createElement("section");
    section.className = "history-chart";

    const title = document.createElement("h2");
    title.textContent = chart.title;

    section.appendChild(title);

    const series = chart.series.filter(
        s => s.values.some(Number.isFinite)
    );

    if (!series.length) {
        section.append("No data available");
        return section;
    }

    const values = series.flatMap(
        s => s.values.filter(Number.isFinite)
    );

    const W = 600;
    const H = 230;

    const left = 45;
    const right = 15;
    const top = 15;
    const bottom = 35;

    const width = W - left - right;
    const height = H - top - bottom;

    const minimum = chart.min ?? Math.min(...values);

    const maximum = Math.max(
        minimum + 0.001,
        chart.max ?? Math.max(...values)
    );

    const svg = svgElement("svg", {
        viewBox: `0 0 ${W} ${H}`,
        width: "100%",
        role: "img",
        "aria-label": chart.title
    });

    const ticks = records.map(r => r.tick);

    const firstTick = ticks[0];
    const lastTick = ticks[ticks.length - 1];

    const x = i => left
        + (ticks[i] - firstTick)
        / Math.max(1, lastTick - firstTick) * width;

    const y = v => top + height
        - (v - minimum)
        / (maximum - minimum) * height;

    // Horizontal grid

    for (let i = 0; i <= 4; i++) {

        const value = minimum
            + i / 4 * (maximum - minimum);

        const yy = y(value);

        svg.appendChild(svgElement("line", {
            x1: left,
            x2: W - right,
            y1: yy,
            y2: yy,
            stroke: "#383838",
            "stroke-width": 0.7
        }));

        svg.appendChild(svgElement("text", {
            x: left - 7,
            y: yy + 3,
            fill: "#888888",
            "font-size": 10,
            "text-anchor": "end"
        }, Number(value.toFixed(2))));
    }

    // Tick labels

    const indices = [...new Set([
        0,
        Math.floor((records.length - 1) / 2),
        records.length - 1
    ])];

    for (const i of indices) {

        svg.appendChild(svgElement("text", {
            x: x(i),
            y: H - 13,
            fill: "#888888",
            "font-size": 10,
            "text-anchor": i === 0
                ? "start"
                : i === records.length - 1
                    ? "end"
                    : "middle"
        }, ticks[i]));
    }

    // Draw data series

    for (const s of series) {

        let path = "";
        let started = false;

        s.values.forEach((value, i) => {

            if (!Number.isFinite(value)) {
                started = false;
                return;
            }

            path += (started ? " L" : " M")
                + x(i) + " " + y(value);

            started = true;
        });

        svg.appendChild(svgElement("path", {
            d: path,
            fill: "none",
            stroke: s.color || "#8EB5AA",
            "stroke-width": 1.5,
            "stroke-linejoin": "round"
        }));

        // Points with tooltips

        s.values.forEach((value, i) => {

            if (!Number.isFinite(value)) return;

            const point = svgElement("circle", {
                cx: x(i),
                cy: y(value),
                r: 1.8,
                fill: s.color || "#8EB5AA"
            });

            point.appendChild(svgElement(
                "title",
                {},
                `${s.label}: ${value.toFixed(3)}
Tick: ${ticks[i]}`
            ));

            svg.appendChild(point);
        });
    }

    section.appendChild(svg);

    // Legend

    const legend = document.createElement("div");
    legend.className = "history-legend";

    for (const s of series) {

        const item = document.createElement("span");

        const dot = document.createElement("i");
        dot.style.backgroundColor = s.color || "#8EB5AA";

        item.append(
            dot,
            document.createTextNode(s.label)
        );

        legend.appendChild(item);
    }

    section.appendChild(legend);

    return section;
}


async function refreshHistory() {

    if (busy || document.hidden) return;

    const world = selector.value;
    const limit = range.value;

    if (!world) return;

    busy = true;

    try {

        status.textContent = "Loading...";

        const response = await fetch(
            `/api/history?world=${encodeURIComponent(world)}&limit=${limit}`,
            {cache: "no-store"}
        );

        if (!response.ok) {
            throw new Error("History not available");
        }

        const data = await response.json();

        const records = data.records;

        if (!moduleCache.has(world)) {

            moduleCache.set(
                world,
                import(
                    `/api/charts?world=${encodeURIComponent(world)}`
                ).catch(() => null)
            );
        }

        const module = await moduleCache.get(world);

        if (
            world !== selector.value ||
            limit !== range.value
        ) return;

        container.replaceChildren();

        if (!records.length) {

            status.textContent = "Waiting for first record";
            return;
        }

        if (!module?.getCharts) {

            status.textContent = "No chart module";
            return;
        }

        const charts = module.getCharts(records);

        for (const chart of charts) {

            container.appendChild(
                drawChart(chart, records)
            );
        }

        status.textContent =
            records.length + " records · Updated";

    } catch (error) {

        container.replaceChildren();
        status.textContent = error.message;

    } finally {

        busy = false;

        if (
            world !== selector.value ||
            limit !== range.value
        ) {
            refreshHistory();
        }
    }
}


async function initialize() {

    try {

        const response = await fetch("/api/worlds");
        const data = await response.json();

        for (const name of data.worlds) {
            selector.add(new Option(name, name));
        }

        const selected = new URLSearchParams(
            location.search
        ).get("world");

        if (data.worlds.includes(selected)) {
            selector.value = selected;
        }

        await refreshHistory();

    } catch (error) {
        status.textContent = error.message;
    }
}


selector.addEventListener("change", refreshHistory);
range.addEventListener("change", refreshHistory);

document.addEventListener(
    "visibilitychange",
    refreshHistory
);

setInterval(refreshHistory, 60000);

initialize();

async function updateConnectionStatus() {
    const status = document.getElementById("server-status");

    try {
        const response = await fetch("/api/status");

        if (!response.ok) throw new Error();

        status.textContent = "Connected";
        status.dataset.connected = "true";

    } catch {
        status.textContent = "Disconnected";
        status.dataset.connected = "false";
    }
}

updateConnectionStatus();
setInterval(updateConnectionStatus, 30000);
