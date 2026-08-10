const canvas = document.getElementById("particles");
const ctx = canvas.getContext("2d");

let particles = [];

function resizeCanvas() {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
}

resizeCanvas();

window.addEventListener("resize", resizeCanvas);


class Particle {

    constructor() {
        this.reset();
    }

    reset() {
        this.x = Math.random() * canvas.width;
        this.y = Math.random() * canvas.height;

        this.size = Math.random() * 2.5 + 0.5;

        this.speedX = (Math.random() - 0.5) * 0.35;
        this.speedY = (Math.random() - 0.5) * 0.35;

        this.opacity = Math.random() * 0.6 + 0.1;
    }

    update() {

        this.x += this.speedX;
        this.y += this.speedY;

        if (this.x < 0 || this.x > canvas.width) {
            this.speedX *= -1;
        }

        if (this.y < 0 || this.y > canvas.height) {
            this.speedY *= -1;
        }
    }

    draw() {

        ctx.beginPath();

        ctx.arc(
            this.x,
            this.y,
            this.size,
            0,
            Math.PI * 2
        );

        ctx.fillStyle = `rgba(255, 120, 30, ${this.opacity})`;

        ctx.fill();
    }
}


function createParticles() {

    particles = [];

    const amount = Math.min(
        130,
        Math.floor(window.innerWidth / 10)
    );

    for (let i = 0; i < amount; i++) {
        particles.push(new Particle());
    }
}


function connectParticles() {

    for (let a = 0; a < particles.length; a++) {

        for (let b = a + 1; b < particles.length; b++) {

            const dx = particles[a].x - particles[b].x;
            const dy = particles[a].y - particles[b].y;

            const distance = Math.sqrt(dx * dx + dy * dy);

            if (distance < 120) {

                const opacity = 1 - distance / 120;

                ctx.beginPath();

                ctx.moveTo(
                    particles[a].x,
                    particles[a].y
                );

                ctx.lineTo(
                    particles[b].x,
                    particles[b].y
                );

                ctx.strokeStyle =
                    `rgba(255, 120, 30, ${opacity * 0.12})`;

                ctx.lineWidth = 1;

                ctx.stroke();
            }
        }
    }
}


function animate() {

    ctx.clearRect(
        0,
        0,
        canvas.width,
        canvas.height
    );

    particles.forEach(particle => {

        particle.update();
        particle.draw();

    });

    connectParticles();

    requestAnimationFrame(animate);
}


createParticles();
animate();


// Mouse parallax

let mouseX = 0;
let mouseY = 0;

document.addEventListener("mousemove", (event) => {

    mouseX =
        (event.clientX / window.innerWidth - 0.5) * 10;

    mouseY =
        (event.clientY / window.innerHeight - 0.5) * 10;

});


const visual = document.querySelector(".science-visual");

document.addEventListener("mousemove", () => {

    if (!visual) return;

    visual.style.transform =
        `translate(${mouseX}px, ${mouseY}px)`;

});