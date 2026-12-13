class StatisticsRenderer {

    constructor(container) {
        this.container = container;
    }

    clear() {
        this.container.replaceChildren();
    }

    render(groups) {

        const fragment = document.createDocumentFragment();

        for (const group of groups || []) {

            const section = document.createElement("section");

            const title = document.createElement("h2");
            title.textContent = group.title;

            section.appendChild(title);

            for (const item of group.items || []) {

                const wrapper = document.createElement("div");
                wrapper.className = "stat-item";

                const row = document.createElement("div");
                row.className = "stat-row";

                const label = document.createElement("span");
                label.className = "stat-label";

                if (item.color) {

                    const dot = document.createElement("span");
                    dot.className = "stat-dot";
                    dot.style.backgroundColor = item.color;

                    label.appendChild(dot);
                }

                label.appendChild(
                    document.createTextNode(item.label)
                );

                const value = document.createElement("span");
                value.className = "stat-value";
                value.textContent = item.value ?? "—";

                row.append(label, value);
                wrapper.appendChild(row);

                // Optional progress bar

                if (Number.isFinite(item.progress)) {

                    const track = document.createElement("div");
                    track.className = "stat-track";

                    const bar = document.createElement("div");
                    bar.className = "stat-bar";

                    bar.style.width = (
                        Math.max(
                            0,
                            Math.min(1, item.progress)
                        ) * 100
                    ) + "%";

                    if (item.color) {
                        bar.style.backgroundColor = item.color;
                    }

                    track.appendChild(bar);
                    wrapper.appendChild(track);
                }

                section.appendChild(wrapper);
            }

            fragment.appendChild(section);
        }

        this.container.replaceChildren(fragment);
    }
}
