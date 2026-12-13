const SPECIES = {
    social: "#84DBBE",
    explorer: "#9DBCE9",
    gatherer: "#D3C18A",
    solitary: "#B49AC9",
    settler: "#A8B48A"
};


export function getStatistics(world) {

    const organisms = world.entities.filter(
        e => e.type === "organism"
    );

    const sources = world.entities.filter(
        e => e.type === "nutrient_source"
    );

    const population = organisms.length;

    const lifecycle = world.properties?.lifecycle || {};

    let totalEnergy = 0;
    let maxGeneration = 0;

    const counts = {};

    for (const e of organisms) {

        const p = e.properties;

        totalEnergy += p.energy ?? 0;

        maxGeneration = Math.max(
            maxGeneration,
            p.generation ?? 0
        );

        const species = p.species || "unknown";

        counts[species] = (counts[species] || 0) + 1;
    }

    const averageEnergy = population
        ? totalEnergy / population
        : 0;

    const speciesNames = [
        ...new Set([
            ...Object.keys(SPECIES),
            ...Object.keys(counts)
        ])
    ];

    return [

        {
            title: "Ecosystem",

            items: [
                {
                    label: "Organisms",
                    value: population
                },
                {
                    label: "Nutrient sources",
                    value: sources.length
                },
                {
                    label: "Births",
                    value: lifecycle.births ?? 0
                },
                {
                    label: "Deaths",
                    value: lifecycle.deaths ?? 0
                },
                {
                    label: "Max generation",
                    value: maxGeneration
                },
                {
                    label: "Average energy",
                    value: population
                        ? averageEnergy.toFixed(1) + "%"
                        : "—",
                    progress: averageEnergy / 100,
                    color: "#8EB5AA"
                }
            ]
        },

        {
            title: "Species",

            items: speciesNames.map(species => ({

                label:
                    species.charAt(0).toUpperCase()
                    + species.slice(1),

                value: counts[species] || 0,

                progress:
                    (counts[species] || 0)
                    / Math.max(1, population),

                color: SPECIES[species] || "#888888"
            }))
        },

        {
            title: "Resources",

            items: sources.map((source, i) => {

                const p = source.properties;

                const ratio =
                    p.nutrients / Math.max(1, p.capacity);

                return {
                    label: "Source " + (i + 1),

                    value: Math.round(ratio * 100) + "%",

                    progress: ratio,

                    color: p.recovering
                        ? "#8299B3"
                        : "#D6B56A"
                };
            })
        }
    ];
}
