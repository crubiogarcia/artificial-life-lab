class AxonometricRenderer {

    constructor(canvas) {

        this.canvas = canvas;
        this.ctx = canvas.getContext("2d");

        this.scale = 1;
        this.origin = { x: 0, y: 0 };

        this.visuals = {};

        this.resize();
    }


    // ----------------------------
    // VISUAL CONFIGURATION
    // ----------------------------

    setVisuals(module = null) {

        this.visuals = module?.visuals || {};

        this.drawEnvironment =
            module?.drawEnvironment || null;

        this.drawForeground =
            module?.drawForeground || null;

        const viewport = document.getElementById(
            "viewport"
        );

        viewport.style.background =
            module?.background || "";
    }


    // ----------------------------
    // VIEWPORT
    // ----------------------------

    resize() {

        this.canvas.width = this.canvas.clientWidth;
        this.canvas.height = this.canvas.clientHeight;

        this.origin.x = this.canvas.width / 2;
        this.origin.y = this.canvas.height / 2;
    }


    project(x, y, z) {

        return {
            x: this.origin.x + (x - y) * this.scale,

            y: this.origin.y +
               ((x + y) / 2 - z) * this.scale
        };
    }


    clear() {

        this.ctx.clearRect(
            0,
            0,
            this.canvas.width,
            this.canvas.height
        );
    }


    fit(dimensions) {

        const [w, d, h] = dimensions;

        this.scale = Math.min(
            this.canvas.width * 0.8 / (w + d),
            this.canvas.height * 0.8 /
                ((w + d) / 2 + h)
        );

        this.origin.x =
            this.canvas.width / 2 -
            (w - d) * this.scale / 2;

        this.origin.y =
            this.canvas.height / 2 -
            ((w + d) / 4 - h / 2) * this.scale;
    }


    // ----------------------------
    // GEOMETRIC PRIMITIVES
    // ----------------------------

    drawLine(a, b, color = "#555555") {

        const p1 = this.project(...a);
        const p2 = this.project(...b);

        this.ctx.beginPath();
        this.ctx.moveTo(p1.x, p1.y);
        this.ctx.lineTo(p2.x, p2.y);

        this.ctx.strokeStyle = color;
        this.ctx.stroke();
    }


    drawPoint(position, color = "#dddddd", radius = 3) {

        const p = this.project(...position);

        this.ctx.beginPath();

        this.ctx.arc(
            p.x, p.y,
            radius,
            0, Math.PI * 2
        );

        this.ctx.fillStyle = color;
        this.ctx.fill();
    }


    // ----------------------------
    // WORLD BOUNDARIES
    // ----------------------------

    drawBounds(dimensions) {

        const [w, d, h] = dimensions;

        const vertices = [
            [0, 0, 0],
            [w, 0, 0],
            [w, d, 0],
            [0, d, 0],
            [0, 0, h],
            [w, 0, h],
            [w, d, h],
            [0, d, h]
        ];

        const edges = [
            [0, 1], [1, 2],
            [2, 3], [3, 0],

            [4, 5], [5, 6],
            [6, 7], [7, 4],

            [0, 4], [1, 5],
            [2, 6], [3, 7]
        ];

        for (const [a, b] of edges) {

            this.drawLine(
                vertices[a],
                vertices[b]
            );
        }
    }


    // ----------------------------
    // GENERIC ENTITY RENDERING
    // ----------------------------

    drawEntity(entity, time) {

        const draw = Object.hasOwn(
            this.visuals,
            entity.type
        ) ? this.visuals[entity.type] : null;

        if (typeof draw === "function") {

            this.ctx.save();

            try {

                draw(this, entity, time);

            } finally {

                this.ctx.restore();
            }

        } else {

            const props = entity.properties || {};

            const color = props.color || "#dddddd";

            const radius = Math.max(
                2,
                (props.radius || 1) * this.scale
            );

            this.drawPoint(
                entity.position,
                color,
                radius
            );
        }
    }


    // ----------------------------
    // RENDER
    // ----------------------------

    render(world, time = performance.now() / 1000) {

        this.clear();

        if (!world) return;

        this.fit(world.dimensions);

        // Background environment

        if (this.drawEnvironment) {

            this.ctx.save();

            try {
                this.drawEnvironment(this, world, time);
            } finally {
                this.ctx.restore();
            }
        }

        this.drawBounds(world.dimensions);

        // Entities

        const entities = [...world.entities];

        entities.sort((a, b) => {

            const da = a.position.reduce(
                (sum, value) => sum + value, 0
            );

            const db = b.position.reduce(
                (sum, value) => sum + value, 0
            );

            return da - db;
        });

        for (const entity of entities) {

            this.drawEntity(entity, time);
        }

        // Foreground environment

        if (this.drawForeground) {

            this.ctx.save();

            try {
                this.drawForeground(this, world, time);
            } finally {
                this.ctx.restore();
            }
        }
    }
}


// ----------------------------
// INITIALIZATION
// ----------------------------

const canvas = document.getElementById(
    "world-canvas"
);

const renderer = new AxonometricRenderer(canvas);

let currentWorld = null;


window.addEventListener("resize", () => {

    renderer.resize();
    renderer.render(currentWorld);
});


// ----------------------------
// ANIMATION LOOP
// ----------------------------

function animate(timestamp) {

    try {

        if (currentWorld) {

            renderer.render(
                currentWorld,
                timestamp / 1000
            );
        }

    } finally {

        requestAnimationFrame(animate);
    }
}

requestAnimationFrame(animate);
