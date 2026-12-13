const SPECIES = {
    social: "#84DBBE",
    explorer: "#9DBCE9",
    gatherer: "#D3C18A",
    solitary: "#B49AC9",
    settler: "#A8B48A"
};

export function getCharts(records) {

    const species = Object.keys(SPECIES);

    return [

        {
            title: "Population history",
            min: 0,

            series: species.map(name => ({
                label: name,
                color: SPECIES[name],

                values: records.map(
                    r => r.species?.[name]?.population ?? 0
                )
            }))
        },

        {
            title: "Births and deaths",
            min: 0,

            series: [
                {
                    label: "Births",
                    color: "#84DBBE",
                    values: records.map(r => r.births)
                },
                {
                    label: "Deaths",
                    color: "#C97575",
                    values: records.map(r => r.deaths)
                }
            ]
        },

        {
            title: "Energy by species",
            min: 0,
            max: 100,

            series: species.map(name => ({
                label: name,
                color: SPECIES[name],

                values: records.map(
                    r => r.species?.[name]?.energy?.mean ?? null
                )
            }))
        },

        {
            title: "Maximum living generation",
            min: 0,

            series: [{
                label: "Generation",
                color: "#8EB5AA",
                values: records.map(r => r.max_generation)
            }]
        },

        ...species.map(name => ({

            title: "Genetic evolution — " + name,
            min: 0,
            max: 1,

            series: [
                {
                    label: "Social drive",
                    color: "#84DBBE",

                    values: records.map(
                        r => r.species?.[name]?.genetics
                            ?.social_drive?.mean ?? null
                    )
                },
                {
                    label: "Exploration drive",
                    color: "#9DBCE9",

                    values: records.map(
                        r => r.species?.[name]?.genetics
                            ?.exploration_drive?.mean ?? null
                    )
                },
                {
                    label: "Nutrient drive",
                    color: "#D3C18A",

                    values: records.map(
                        r => r.species?.[name]?.genetics
                            ?.nutrient_drive?.mean ?? null
                    )
                }
            ]
        })),

        {
            title: "Evolution of maximum speed",
            min: 0,

            series: species.map(name => ({
                label: name,
                color: SPECIES[name],

                values: records.map(
                    r => r.species?.[name]?.genetics
                        ?.max_speed?.mean ?? null
                )
            }))
        },

        {
            title: "Nutrient availability",
            min: 0,
            max: 100,

            series: [{
                label: "Available nutrients (%)",
                color: "#D6B56A",

                values: records.map(r => {

                    const sources = r.resources || [];

                    const total = sources.reduce(
                        (sum, s) => sum + s.nutrients, 0
                    );

                    const capacity = sources.reduce(
                        (sum, s) => sum + s.capacity, 0
                    );

                    return capacity
                        ? 100 * total / capacity
                        : null;
                })
            }]
        }
    ];
}
