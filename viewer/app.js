class LabApp {

    constructor() {

        this.selectedSimulation = null;
        this.simulations = [];

        this.loadedVisuals = null;
        this.visualCache = new Map();

        this.statisticsCache = new Map();

        this.statisticsRenderer = new StatisticsRenderer(
            document.getElementById("world-statistics")
        );

        this.selector = document.getElementById(
            "simulation-select"
        );

        this.selector.addEventListener("change", () => {

            this.selectedSimulation =
                this.selector.value || null;

            this.clearState();

            renderer.setVisuals(null);

            this.loadedVisuals = null;
        });
    }


    // ----------------------------
    // API
    // ----------------------------

    async request(endpoint) {

        const response = await fetch(endpoint, {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        return await response.json();
    }


    // ----------------------------
    // VISUAL MODULES
    // ----------------------------

    async loadVisuals(worldName) {

        if (this.visualCache.has(worldName)) {

            return this.visualCache.get(worldName);
        }

        let module = null;

        try {

            module = await import(
                `/api/visuals?world=${encodeURIComponent(worldName)}`
            );

        } catch (error) {

            console.warn(
                `Using default visuals for ${worldName}`,
                error
            );
        }

        this.visualCache.set(worldName, module);

        return module;
    }


    // ----------------------------
    // SERVER STATUS
    // ----------------------------

    async loadStatistics(worldName) {

        if (!this.statisticsCache.has(worldName)) {

            const module = import(
                `/api/statistics?world=${encodeURIComponent(worldName)}`
            ).catch(() => null);

            this.statisticsCache.set(worldName, module);
        }

        return await this.statisticsCache.get(worldName);
    }


    async updateStatus() {

        await this.request("/api/status");

        document.getElementById(
            "server-status"
        ).textContent = "Connected";
        document.getElementById(
            "server-status"
        ).dataset.connected = "true";
    }


    // ----------------------------
    // SIMULATION SELECTOR
    // ----------------------------

    async updateSimulations() {

        const data = await this.request(
            "/api/simulations"
        );

        const names = data.simulations;

        if (
            JSON.stringify(names) ===
            JSON.stringify(this.simulations)
        ) {
            return;
        }

        this.simulations = names;

        this.selector.replaceChildren();

        if (names.length === 0) {

            this.selector.add(
                new Option("No simulations available", "")
            );

            this.selector.disabled = true;
            this.selectedSimulation = null;

            renderer.setVisuals(null);
            this.loadedVisuals = null;

            return;
        }

        this.selector.disabled = false;

        for (const name of names) {

            this.selector.add(
                new Option(name, name)
            );
        }

        if (!names.includes(this.selectedSimulation)) {

            this.selectedSimulation = names[0];
        }

        this.selector.value = this.selectedSimulation;
    }


    // ----------------------------
    // CLEAR WORLD
    // ----------------------------

    clearState() {

        this.statisticsRenderer.clear();

        currentWorld = null;

        renderer.render(null);

        for (const id of [
            "simulation-name",
            "simulation-status",
            "tick",
            "entity-count"
        ]) {

            document.getElementById(id).textContent = "—";
        }

        document.getElementById(
            "viewport-message"
        ).style.display = "";
    }


    // ----------------------------
    // UPDATE WORLD
    // ----------------------------

    async updateState() {

        const name = this.selectedSimulation;

        if (!name) {

            this.clearState();

            return;
        }

        const data = await this.request(
            `/api/state?name=${encodeURIComponent(name)}`
        );

        if (name !== this.selectedSimulation) {
            return;
        }

        const world = data.world;

        if (!world) {

            this.clearState();

            return;
        }

        // Load world-specific appearance

        const worldName = world.world_name || name;

        if (this.loadedVisuals !== worldName) {

            const module = await this.loadVisuals(
                worldName
            );

            if (name !== this.selectedSimulation) {
                return;
            }

            renderer.setVisuals(module);

            this.loadedVisuals = worldName;
        }

        // Update world state

        // World-specific statistics

        const statistics = await this.loadStatistics(worldName);

        if (name !== this.selectedSimulation) {
            return;
        }

        try {

            if (
                statistics &&
                typeof statistics.getStatistics === "function"
            ) {

                this.statisticsRenderer.render(
                    statistics.getStatistics(world)
                );

            } else {

                this.statisticsRenderer.clear();
            }

        } catch (error) {

            this.statisticsRenderer.clear();
            console.warn("Statistics error", error);
        }

        currentWorld = world;

        document.getElementById(
            "simulation-name"
        ).textContent = world.name;

        document.getElementById(
            "simulation-status"
        ).textContent = world.paused
            ? "Paused"
            : "Running";

        document.getElementById(
            "tick"
        ).textContent = world.tick;

        document.getElementById(
            "entity-count"
        ).textContent = world.entities.length;

        document.getElementById(
            "viewport-message"
        ).style.display = "none";

        renderer.render(world);
    }


    // ----------------------------
    // REFRESH LOOP
    // ----------------------------

    async refresh() {

        try {

            await this.updateStatus();
            await this.updateSimulations();
            await this.updateState();

        } catch (error) {

            document.getElementById(
                "server-status"
            ).textContent = "Disconnected";
        document.getElementById(
            "server-status"
        ).dataset.connected = "false";

            console.error(error);

        } finally {

            setTimeout(
                () => this.refresh(),
                1000
            );
        }
    }
}


const app = new LabApp();

app.selector.disabled = true;

app.refresh();
