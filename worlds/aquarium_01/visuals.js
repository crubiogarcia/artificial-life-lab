// AQUARIUM 01
// World-specific visual definitions


function drawSocial(renderer, entity, time) {

    const ctx = renderer.ctx;
    const p = renderer.project(...entity.position);
    const props = entity.properties;

    const base = Math.max(
        5, props.radius * renderer.scale
    );

    const pulse = 1 + 0.06 * Math.sin(time * 2);
    const r = base * pulse;

    const count = 8 + Math.round(
        props.social_drive * 12
    );

    ctx.save();
    ctx.translate(p.x, p.y);

    // Radial filaments

    ctx.strokeStyle = "#84DBBE";
    ctx.lineWidth = 0.7;

    for (let i = 0; i < count; i++) {

        const a = i * Math.PI * 2 / count;

        const bend = 0.25 * Math.sin(
            time * 2 + i
        );

        ctx.beginPath();

        ctx.moveTo(
            Math.cos(a) * r,
            Math.sin(a) * r
        );

        ctx.quadraticCurveTo(
            Math.cos(a + bend) * r * 1.6,
            Math.sin(a + bend) * r * 1.6,
            Math.cos(a) * r * 2.3,
            Math.sin(a) * r * 2.3
        );

        ctx.stroke();
    }

    // Circular membranes

    for (const size of [1, 0.65, 0.3]) {

        ctx.beginPath();

        ctx.arc(
            0, 0, r * size,
            0, Math.PI * 2
        );

        ctx.fillStyle = "rgba(132,219,190,0.08)";

        ctx.fill();
        ctx.stroke();
    }

    ctx.restore();
}


function drawExplorer(renderer, entity, time) {

    const ctx = renderer.ctx;
    const p = renderer.project(...entity.position);
    const props = entity.properties;

    const r = Math.max(
        5, props.radius * renderer.scale
    );

    const velocity = props.velocity || [0, 0, 0];

    // Project the velocity into screen space

    const vx = velocity[0] - velocity[1];

    const vy =
        (velocity[0] + velocity[1]) / 2
        - velocity[2];

    const angle = Math.atan2(vy, vx);

    ctx.save();
    ctx.translate(p.x, p.y);

    ctx.rotate(angle + Math.PI / 2);

    ctx.strokeStyle = "#9DBCE9";
    ctx.lineWidth = 0.7;

    // Trailing filaments

    for (let i = 0; i < 7; i++) {

        const offset = (i - 3) * r * 0.25;

        const wave = Math.sin(
            time * 3 + i
        ) * r * 0.35;

        ctx.beginPath();

        ctx.moveTo(offset, r * 0.5);

        ctx.quadraticCurveTo(
            offset + wave,
            r * 1.8,
            offset * 1.5,
            r * 3
        );

        ctx.stroke();
    }

    // Elongated membranes

    for (const size of [1, 0.65, 0.3]) {

        ctx.beginPath();

        ctx.ellipse(
            0, 0,
            r * size * 0.8,
            r * size * 1.5,
            0, 0, Math.PI * 2
        );

        ctx.fillStyle = "rgba(157,188,233,0.09)";

        ctx.fill();
        ctx.stroke();
    }

    ctx.restore();
}



// ========================================
// ADDITIONAL SPECIES
// ========================================

function drawGatherer(renderer, entity, time) {

    const ctx = renderer.ctx;
    const p = renderer.project(...entity.position);

    const r = Math.max(
        4, entity.properties.radius * renderer.scale
    );

    ctx.save();
    ctx.translate(p.x, p.y);

    ctx.strokeStyle = "#D3C18A";
    ctx.fillStyle = "rgba(211,193,138,0.08)";
    ctx.lineWidth = 0.7;

    for (const s of [1, 0.7, 0.35]) {

        ctx.beginPath();
        ctx.ellipse(
            0, 0, r * 1.3 * s, r * 0.85 * s,
            0, 0, Math.PI * 2
        );
        ctx.fill();
        ctx.stroke();
    }

    for (let i = 0; i < 12; i++) {

        const a = i * Math.PI / 6;

        const pulse =
            1.8 + 0.15 * Math.sin(time * 3 + i);

        const x = Math.cos(a) * r * pulse;
        const y = Math.sin(a) * r * pulse;

        ctx.beginPath();
        ctx.moveTo(
            Math.cos(a) * r,
            Math.sin(a) * r * 0.8
        );
        ctx.lineTo(x, y);
        ctx.stroke();

        ctx.beginPath();
        ctx.arc(x, y, 1.2, 0, Math.PI * 2);
        ctx.stroke();
    }

    ctx.restore();
}


function drawSolitary(renderer, entity, time) {

    const ctx = renderer.ctx;
    const p = renderer.project(...entity.position);

    const r = Math.max(
        4, entity.properties.radius * renderer.scale
    );

    ctx.save();
    ctx.translate(p.x, p.y);
    ctx.rotate(time * 0.15);

    ctx.strokeStyle = "#B49AC9";
    ctx.lineWidth = 0.7;

    for (const s of [1, 0.55]) {

        ctx.beginPath();

        for (let i = 0; i < 6; i++) {

            const a = i * Math.PI / 3;

            const x = Math.cos(a) * r * s;
            const y = Math.sin(a) * r * s * 1.5;

            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        }

        ctx.closePath();
        ctx.stroke();
    }

    for (let i = 0; i < 6; i++) {

        const a = i * Math.PI / 3;

        ctx.beginPath();

        ctx.moveTo(
            Math.cos(a) * r,
            Math.sin(a) * r * 1.5
        );

        ctx.lineTo(
            Math.cos(a) * r * 2.2,
            Math.sin(a) * r * 2.2
        );

        ctx.stroke();
    }

    ctx.restore();
}


function drawSettler(renderer, entity, time) {

    const ctx = renderer.ctx;
    const p = renderer.project(...entity.position);

    const r = Math.max(
        4, entity.properties.radius * renderer.scale
    );

    ctx.save();
    ctx.translate(p.x, p.y);

    ctx.strokeStyle = "#A8B48A";
    ctx.lineWidth = 0.8;
    ctx.lineCap = "round";

    ctx.beginPath();
    ctx.ellipse(0, 0, r, r * 0.45, 0, 0, Math.PI * 2);
    ctx.stroke();

    for (let i = -2; i <= 2; i++) {

        const x = i * r * 0.65;

        const sway =
            Math.sin(time * 1.5 + i) * r * 0.15;

        ctx.beginPath();
        ctx.moveTo(0, 0);

        ctx.quadraticCurveTo(
            x * 0.4,
            -r,
            x + sway,
            -r * 2
        );

        ctx.lineTo(x - r * 0.35, -r * 2.6);

        ctx.moveTo(x + sway, -r * 2);

        ctx.lineTo(x + r * 0.45, -r * 2.5);

        ctx.stroke();
    }

    ctx.restore();
}



function drawOrganism(renderer, entity, time) {

    const ctx = renderer.ctx;
    const props = entity.properties;

    const energy = Math.max(
        0,
        Math.min(1, (props.energy ?? 100) / 100)
    );

    const size = 0.4 + 0.6 * energy;
    const opacity = 0.2 + 0.8 * energy;

    const p = renderer.project(...entity.position);

    ctx.save();

    try {

        ctx.globalAlpha *= opacity;

        ctx.translate(p.x, p.y);
        ctx.scale(size, size);
        ctx.translate(-p.x, -p.y);

        drawOrganismGeometry(renderer, entity, time);

    } finally {

        ctx.restore();
    }
}

function drawOrganismGeometry(renderer, entity, time) {


    switch (entity.properties.species) {

        case "social":
            return drawSocial(renderer, entity, time);

        case "explorer":
            return drawExplorer(renderer, entity, time);

        case "gatherer":
            return drawGatherer(renderer, entity, time);

        case "solitary":
            return drawSolitary(renderer, entity, time);

        case "settler":
            return drawSettler(renderer, entity, time);
    }



    const props = entity.properties;

    if (
        props.exploration_drive >
        props.social_drive
    ) {

        drawExplorer(renderer, entity, time);

    } else {

        drawSocial(renderer, entity, time);
    }
}


function drawNutrientSource(renderer, entity) {

    const ctx = renderer.ctx;
    const p = renderer.project(...entity.position);
    const props = entity.properties;

    const r = Math.max(
        5, props.radius * renderer.scale
    );

    const concentration = Math.max(
        0,
        Math.min(1, props.nutrients / props.capacity)
    );

    ctx.save();
    ctx.translate(p.x, p.y);

    const glow = ctx.createRadialGradient(
        0, 0, 0,
        0, 0, r * 4
    );

    glow.addColorStop(
        0,
        `rgba(230,190,100,${(props.recovering ? 0.03 : 0.5 * concentration)})`
    );

    glow.addColorStop(
        1,
        "rgba(230,190,100,0)"
    );

    ctx.fillStyle = glow;

    ctx.beginPath();
    ctx.arc(0, 0, r * 4, 0, Math.PI * 2);
    ctx.fill();

    ctx.globalAlpha = props.recovering
        ? 0.18
        : 0.2 + concentration * 0.8;

    ctx.strokeStyle = "#D6B56A";
    ctx.lineWidth = 0.7;

    for (let i = 1; i <= 3; i++) {

        ctx.beginPath();

        ctx.ellipse(
            0, 0,
            r * i * 0.6,
            r * i * 0.35,
            0, 0, Math.PI * 2
        );

        ctx.stroke();
    }

    ctx.beginPath();
    ctx.arc(0, 0, r * 0.4, 0, Math.PI * 2);

    ctx.fillStyle = "#FFE0A0";
    ctx.fill();

    ctx.restore();
}


// World visual configuration

export const background = null;


export const visuals = {

    organism: drawOrganism,

    nutrient_source: drawNutrientSource

};

// ========================================
// WATER CONFIGURATION
// ========================================

const WATER = {
    level: 0.86,
    amplitude: 0.5,
    frequency: 7,
    speed: 0.7,
    opacity: 0.6,
    segments: 60,
    color: "139, 204, 220",
    surfaceOpacity: 0.035,
    wallOpacity: 0.022,
    frontWallOpacity: 0.014,
    edgeOpacity: 0.22
};

// ========================================
// HELPERS
// ========================================

function rgba(alpha) {
    return `rgba(${WATER.color},${alpha})`;
}

function drawPolygon(renderer, points, fillStyle) {

    const ctx = renderer.ctx;

    ctx.save();
    ctx.beginPath();

    points.forEach((point, i) => {

        const p = renderer.project(...point);

        if (i === 0) {
            ctx.moveTo(p.x, p.y);
        } else {
            ctx.lineTo(p.x, p.y);
        }
    });

    ctx.closePath();
    ctx.fillStyle = fillStyle;
    ctx.fill();
    ctx.restore();
}

function drawStaticEdge(renderer, a, b, alpha = WATER.edgeOpacity) {

    renderer.drawLine(a, b, rgba(alpha));
}

// ========================================
// WATER EDGES
// ========================================

function drawWaterEdge(renderer, start, end, time, phase) {

    const ctx = renderer.ctx;

    ctx.save();
    ctx.beginPath();

    for (let i = 0; i <= WATER.segments; i++) {

        const s = i / WATER.segments;

        const displacement =
            WATER.amplitude *
            Math.sin(Math.PI * s) *
            Math.sin(
                2 * Math.PI * WATER.frequency * s
                + time * WATER.speed
                + phase
            );

        const x = start[0] + (end[0] - start[0]) * s;
        const y = start[1] + (end[1] - start[1]) * s;
        const z = start[2] + displacement;

        const p = renderer.project(x, y, z);

        if (i === 0) {
            ctx.moveTo(p.x, p.y);
        } else {
            ctx.lineTo(p.x, p.y);
        }
    }

    ctx.strokeStyle = rgba(WATER.opacity);
    ctx.lineWidth = 1.2;
    ctx.stroke();
    ctx.restore();
}

// ========================================
// GEOMETRY
// ========================================

function getWaterCorners(world) {

    const [w, d, h] = world.dimensions;
    const z = h * WATER.level;

    return {
        a: [0, 0, z],
        b: [w, 0, z],
        c: [w, d, z],
        d: [0, d, z]
    };
}

function getBottomCorners(world) {

    const [w, d] = world.dimensions;

    return {
        a0: [0, 0, 0],
        b0: [w, 0, 0],
        c0: [w, d, 0],
        d0: [0, d, 0]
    };
}

// ========================================
// BACKGROUND
// ========================================


// ========================================
// SEABED TERRAIN
// ========================================

const TERRAIN = {
    resolution: 20,
    maxHeight: 3.2,
    fillColor: "156, 125, 88",
    lineColor: "193, 164, 122",
    fillOpacity: 0.20,
    lineOpacity: 0.40
};

function terrainHeight(x, y, world) {

    const [w, d] = world.dimensions;

    const u = x / w;
    const v = y / d;

    const h =
        0.45
        + 0.22 * Math.sin(u * 7 + 1) * Math.cos(v * 6)
        + 0.28 * Math.exp(
            -((u - 0.27)**2 + (v - 0.7)**2) / 0.035
        )
        + 0.10 * Math.sin(u * 16 + v * 7) * Math.cos(v * 14);

    return Math.max(0, h) * TERRAIN.maxHeight;
}

function drawTerrain(renderer, world) {

    const [w, d] = world.dimensions;
    const n = TERRAIN.resolution;

    const ctx = renderer.ctx;

    ctx.save();

    for (let i = 0; i < n; i++) {
        for (let j = 0; j < n; j++) {

            const corners = [
                [i*w/n, j*d/n],
                [(i+1)*w/n, j*d/n],
                [(i+1)*w/n, (j+1)*d/n],
                [i*w/n, (j+1)*d/n]
            ];

            ctx.beginPath();

            corners.forEach(([x, y], k) => {

                const z = terrainHeight(x, y, world);
                const p = renderer.project(x, y, z);

                if (k === 0) {
                    ctx.moveTo(p.x, p.y);
                } else {
                    ctx.lineTo(p.x, p.y);
                }
            });

            ctx.closePath();

            ctx.fillStyle =
                `rgba(${TERRAIN.fillColor},${TERRAIN.fillOpacity})`;

            ctx.fill();

            ctx.strokeStyle =
                `rgba(${TERRAIN.lineColor},${TERRAIN.lineOpacity})`;

            ctx.lineWidth = 0.6;
            ctx.stroke();
        }
    }

    ctx.restore();
}


export function drawEnvironment(renderer, world, time) {
    drawTerrain(renderer, world);
    drawRocks(renderer, world);
    drawCorals(renderer, world);


    const { a, b, c, d } = getWaterCorners(world);
    const { a0, b0, c0, d0 } = getBottomCorners(world);

    // Back wall
    drawPolygon(
        renderer,
        [a, b, b0, a0],
        rgba(WATER.wallOpacity)
    );

    // Left wall
    drawPolygon(
        renderer,
        [a, d, d0, a0],
        rgba(WATER.wallOpacity)
    );

    // Right wall
    drawPolygon(
        renderer,
        [b, c, c0, b0],
        rgba(WATER.wallOpacity * 0.9)
    );

    // Static highlighted edges
    drawStaticEdge(renderer, a, a0);
    drawStaticEdge(renderer, b, b0);
    drawStaticEdge(renderer, c, c0, WATER.edgeOpacity * 0.8);
    drawStaticEdge(renderer, d, d0, WATER.edgeOpacity * 0.8);

    // Rear animated water edges
    drawWaterEdge(renderer, a, b, time, 0);
    drawWaterEdge(renderer, a, d, time, 1.3);
}

// ========================================
// FOREGROUND
// ========================================

export function drawForeground(renderer, world, time) {

    const { a, b, c, d } = getWaterCorners(world);
    const { c0, d0 } = getBottomCorners(world);

    // Top water surface
    drawPolygon(
        renderer,
        [a, b, c, d],
        rgba(WATER.surfaceOpacity)
    );

    // Very subtle front wall tint
    drawPolygon(
        renderer,
        [d, c, c0, d0],
        rgba(WATER.frontWallOpacity)
    );

    // Front animated water edges
    drawWaterEdge(renderer, b, c, time, 2.0);
    drawWaterEdge(renderer, d, c, time, 3.3);
}

// ========================================
// SEABED ROCKS
// ========================================

const ROCKS = {
    count: 24,
    minSize: 0.6,
    maxSize: 2.8,
    seed: 42,
    colors: [
        "#3D342C",
        "#4A3D30",
        "#5C4E40",
        "#504337",
        "#302923"
    ]
};

function createRockRandom(seed) {

    let state = seed;

    return function() {
        state = (state * 16807) % 2147483647;
        return (state - 1) / 2147483646;
    };
}

function generateRocks(world) {

    const [w, d] = world.dimensions;
    const random = createRockRandom(ROCKS.seed);

    const rocks = [];

    for (let i = 0; i < ROCKS.count; i++) {

        const x = w * (0.05 + random() * 0.9);
        const y = d * (0.05 + random() * 0.9);

        const size =
            ROCKS.minSize +
            random() * (ROCKS.maxSize - ROCKS.minSize);

        const rotation = random() * Math.PI * 2;
        const height = size * (0.6 + random() * 0.7);

        const vertices = [];
        const base = [];
        const top = [];

        const sides = 5 + Math.floor(random() * 3);

        for (let j = 0; j < sides; j++) {

            const angle =
                rotation + j * Math.PI * 2 / sides;

            const radius = size * (0.7 + random() * 0.6);

            const vx = x + Math.cos(angle) * radius;
            const vy = y + Math.sin(angle) * radius;

            base.push([
                vx,
                vy,
                terrainHeight(vx, vy, world)
            ]);

            top.push([
                x + Math.cos(angle) * radius * 0.55,
                y + Math.sin(angle) * radius * 0.55,
                terrainHeight(x, y, world)
                    + height * (0.7 + random() * 0.3)
            ]);
        }

        const faces = [];

        for (let j = 0; j < sides; j++) {

            const k = (j + 1) % sides;

            faces.push({
                points: [base[j], base[k], top[k], top[j]],
                color: ROCKS.colors[
                    Math.floor(random() * ROCKS.colors.length)
                ]
            });
        }

        faces.push({
            points: top,
            color: "#5C4E40"
        });

        faces.sort((a, b) => {

            function depth(face) {
                return face.points.reduce(
                    (sum, p) => sum + p[0] + p[1], 0
                ) / face.points.length;
            }

            return depth(a) - depth(b);
        });

        rocks.push({x, y, faces});
    }

    return rocks.sort(
        (a, b) => (a.x + a.y) - (b.x + b.y)
    );
}

let cachedRocks = null;
let cachedRockDimensions = null;

function drawRocks(renderer, world) {

    const key = world.dimensions.join(",");

    if (!cachedRocks || cachedRockDimensions !== key) {

        cachedRocks = generateRocks(world);
        cachedRockDimensions = key;
    }

    const ctx = renderer.ctx;

    ctx.save();

    for (const rock of cachedRocks) {

        for (const face of rock.faces) {

            ctx.beginPath();

            face.points.forEach((point, i) => {

                const p = renderer.project(...point);

                if (i === 0) {
                    ctx.moveTo(p.x, p.y);
                } else {
                    ctx.lineTo(p.x, p.y);
                }
            });

            ctx.closePath();

            ctx.fillStyle = face.color;
            ctx.fill();

            ctx.strokeStyle = "rgba(130,110,90,0.20)";
            ctx.lineWidth = 0.5;
            ctx.stroke();
        }
    }

    ctx.restore();
}



// ========================================
// CORALS
// ========================================

const CORALS = {
    count: 3,
    minHeight: 8.5,
    maxHeight: 12.0,
    depth: 4,
    seed: 137,
    colors: [
    "#8F6F56",
    "#9C7A60",
    "#A8876A",
    "#7D614D",
    "#B09578"
]
};

function generateCorals(world) {

    const [w, d] = world.dimensions;
    const random = createRockRandom(CORALS.seed);
    const corals = [];

    function branch(start, angle, tilt, len, depth, segments) {

        const end = [
            start[0] + len * Math.sin(tilt) * Math.cos(angle),
            start[1] + len * Math.sin(tilt) * Math.sin(angle),
            start[2] + len * Math.cos(tilt)
        ];

        segments.push({
            start,
            end,
            width: 0.5 + depth * 0.45
        });

        if (depth === 0) return;

        for (let i = 0; i < 2; i++) {

            branch(
                end,
                angle + i * Math.PI + random(),
                0.35 + random() * 0.8,
                len * 0.72,
                depth - 1,
                segments
            );
        }
    }

    for (let i = 0; i < CORALS.count; i++) {

        const x = w * (0.1 + random() * 0.8);
        const y = d * (0.1 + random() * 0.8);
        const z = terrainHeight(x, y, world);

        const height = CORALS.minHeight +
            random() * (CORALS.maxHeight - CORALS.minHeight);

        const segments = [];

        branch(
            [x, y, z],
            random() * Math.PI * 2,
            0.1,
            height * 0.45,
            CORALS.depth,
            segments
        );

        corals.push({
            color: CORALS.colors[i % CORALS.colors.length],
            segments
        });
    }

    return corals;
}

let cachedCorals = null;
let cachedCoralKey = null;

function drawCorals(renderer, world) {

    const key = world.dimensions.join(",");

    if (!cachedCorals || cachedCoralKey !== key) {
        cachedCorals = generateCorals(world);
        cachedCoralKey = key;
    }

    const ctx = renderer.ctx;

    ctx.save();
    ctx.lineCap = "round";

    for (const coral of cachedCorals) {

        ctx.strokeStyle = coral.color;

        for (const segment of coral.segments) {

            const a = renderer.project(...segment.start);
            const b = renderer.project(...segment.end);

            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(b.x, b.y);
            ctx.lineWidth = segment.width;
            ctx.stroke();
        }
    }

    ctx.restore();
}
