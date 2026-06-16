from flask import Flask, render_template_string

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
    <title>Godzilla Blue 1D Runner</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            user-select: none;
            -webkit-user-select: none;
        }
        body {
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            background-color: #111;
            font-family: 'Courier New', Courier, monospace;
            overflow: hidden;
        }
        #gameContainer {
            position: relative;
            box-shadow: 0px 15px 35px rgba(0, 0, 0, 0.6);
            width: 100%;
            max-width: 800px;
        }
        canvas {
            background-color: #0077be; /* Solid Blue Background */
            display: block;
            border: 4px solid #ffffff;
            width: 100%;
            height: auto;
        }
        #scoreBoard {
            position: absolute;
            top: 20px;
            right: 25px;
            color: #ffffff;
            font-size: 24px;
            font-weight: bold;
            pointer-events: none;
        }
        #gameOverScreen {
            display: none;
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.8);
            flex-direction: column;
            justify-content: center;
            align-items: center;
            color: white;
            z-index: 10;
        }
        h1 {
            font-size: 40px;
            margin-bottom: 10px;
            color: #ff4757;
        }
        p {
            font-size: 20px;
            margin-bottom: 20px;
        }
        button {
            padding: 12px 30px;
            font-size: 18px;
            font-weight: bold;
            background-color: #00ff88;
            color: #111;
            border: none;
            cursor: pointer;
            text-transform: uppercase;
        }
        button:hover {
            background-color: #ffffff;
        }
    </style>
</head>
<body>

<div id="gameContainer">
    <div id="scoreBoard">00000</div>
    <canvas id="gameCanvas" width="800" height="300"></canvas>
    <div id="gameOverScreen">
        <h1>GAME OVER</h1>
        <p id="finalScore">Score: 0</p>
        <button onclick="resetGame()">Respawn Godzilla</button>
    </div>
</div>

<script>
    const canvas = document.getElementById("gameCanvas");
    const ctx = canvas.getContext("2d");
    const scoreBoard = document.getElementById("scoreBoard");
    const gameOverScreen = document.getElementById("gameOverScreen");
    const finalScoreText = document.getElementById("finalScore");

    let score = 0;
    let gameLoopId;
    let isGameOver = false;
    let obstacles = [];
    let gameSpeed = 6;
    let frameCount = 0;

    const GROUND_Y = 240;

    // Godzilla Character Blueprint
    const godzilla = {
        x: 60,
        y: GROUND_Y - 50,
        normalWidth: 40,
        normalHeight: 50,
        duckHeight: 28,
        width: 40,
        height: 50,
        color: "#1a1a1a", // Deep Black Skin
        spineColor: "#00ffcc", // Glowing Radioactive Dorsal Fins
        jumping: false,
        ducking: false,
        velocity: 0,
        gravity: 0.65,
        jumpStrength: -13,
        legStep: 0,

        update() {
            // Handle Crouch / Ducking Stance
            if (keys["ArrowDown"] || keys["MobileDuck"]) {
                if (!this.jumping) {
                    this.ducking = true;
                    this.height = this.duckHeight;
                    this.y = GROUND_Y - this.duckHeight;
                }
            } else {
                this.ducking = false;
                this.height = this.normalHeight;
                if (!this.jumping) this.y = GROUND_Y - this.normalHeight;
            }

            // Gravity Physics Loop
            if (this.jumping) {
                this.velocity += this.gravity;
                this.y += this.velocity;

                if (this.y >= GROUND_Y - this.height) {
                    this.y = GROUND_Y - this.height;
                    this.jumping = false;
                    this.velocity = 0;
                }
            } else {
                // Leg stepping frame timing
                this.legStep = Math.floor(frameCount / 6) % 2;
            }
        },

        draw() {
            ctx.fillStyle = this.color;

            if (this.ducking) {
                // --- DUCKING GODZILLA (Crawling/Low Profile) ---
                ctx.fillRect(this.x, this.y, this.width + 15, this.height); // Extended tail/body
                
                // Head
                ctx.fillRect(this.x + this.width, this.y, 12, 12);
                ctx.fillStyle = "#ff3333"; // Angry Red Eye
                ctx.fillRect(this.x + this.width + 6, this.y + 3, 3, 3);
                
                // Glowing spines on back
                ctx.fillStyle = this.spineColor;
                ctx.fillRect(this.x + 5, this.y - 4, 6, 4);
                ctx.fillRect(this.x + 18, this.y - 4, 6, 4);
            } else {
                // --- STANDING GODZILLA ---
                // Tail
                ctx.fillRect(this.x - 12, this.y + 20, 12, 15);
                
                // Torso & Arms
                ctx.fillRect(this.x, this.y + 10, this.width, 30);
                ctx.fillRect(this.x + this.width - 4, this.y + 16, 8, 5); // Claws
                
                // Neck & Head snout
                ctx.fillRect(this.x + 10, this.y, this.width - 10, 15);
                
                // Glow Spines on back
                ctx.fillStyle = this.spineColor;
                ctx.fillRect(this.x - 4, this.y + 12, 4, 8);
                ctx.fillRect(this.x - 4, this.y + 24, 4, 8);
                ctx.fillRect(this.x + 4, this.y + 2, 4, 6);

                // Eye
                ctx.fillStyle = "#ff3333";
                ctx.fillRect(this.x + 28, this.y + 4, 4, 4);

                // Alternating Pixel Legs
                ctx.fillStyle = this.color;
                if (!this.jumping) {
                    if (this.legStep === 0) {
                        ctx.fillRect(this.x + 6, this.y + 40, 8, 10);  // Leg Left down
                        ctx.fillRect(this.x + 22, this.y + 40, 8, 5);  // Leg Right raised
                    } else {
                        ctx.fillRect(this.x + 6, this.y + 40, 8, 5);   // Leg Left raised
                        ctx.fillRect(this.x + 22, this.y + 40, 8, 10); // Leg Right down
                    }
                } else {
                    // Jumping structural legs
                    ctx.fillRect(this.x + 6, this.y + 40, 8, 6);
                    ctx.fillRect(this.x + 22, this.y + 40, 8, 6);
                }
            }
        }
    };

    // Brown Block Hazard Units
    class BlockObstacle {
        constructor() {
            this.x = canvas.width;
            this.color = "#8B4513"; // Brown Blocks
            
            // Random choice between standard Ground Block or High Floating Block
            if (Math.random() > 0.4) {
                this.type = "ground";
                this.width = 25 + Math.random() * 15;
                this.height = 30 + Math.random() * 25;
                this.y = GROUND_Y - this.height;
            } else {
                this.type = "flying";
                this.width = 30;
                this.height = 18;
                this.y = GROUND_Y - 58; // High altitude hazard block
            }
        }

        update() {
            this.x -= gameSpeed;
        }

        draw() {
            ctx.fillStyle = this.color;
            ctx.fillRect(this.x, this.y, this.width, this.height);
            
            // Shading border
            ctx.strokeStyle = "#5C2E0B";
            ctx.lineWidth = 3;
            ctx.strokeRect(this.x, this.y, this.width, this.height);
        }
    }

    // Input States
    const keys = { "MobileDuck": false };

    // Desktop Event Triggers
    window.addEventListener("keydown", e => {
        if (e.code === "ArrowDown") keys["ArrowDown"] = true;
        if ((e.code === "Space" || e.code === "ArrowUp") && !godzilla.jumping && !godzilla.ducking && !isGameOver) {
            triggerJump();
        }
    });

    window.addEventListener("keyup", e => {
        if (e.code === "ArrowDown") keys["ArrowDown"] = false;
    });

    // Android/Mobile Touch Interaction Framework
    window.addEventListener("touchstart", e => {
        if (isGameOver) return;
        
        const touchY = e.touches[0].clientY;
        const screenHeight = window.innerHeight;

        // If user taps top half, perform a Jump. Else, perform a Crouch/Duck.
        if (touchY < screenHeight / 2) {
            if (!godzilla.jumping && !godzilla.ducking) {
                triggerJump();
            }
        } else {
            keys["MobileDuck"] = true;
        }
    }, { passive: true });

    window.addEventListener("touchend", e => {
        keys["MobileDuck"] = false; // Release crouch posture when touch ends
    });

    function triggerJump() {
        godzilla.jumping = true;
        godzilla.velocity = godzilla.jumpStrength;
    }

    function detectCollision(rect1, rect2) {
        let r1Width = rect1.ducking ? rect1.width + 15 : rect1.width;
        return (
            rect1.x < rect2.x + rect2.width &&
            rect1.x + r1Width > rect2.x &&
            rect1.y < rect2.y + rect2.height &&
            rect1.y + rect1.height > rect2.y
        );
    }

    function update() {
        if (isGameOver) return;

        frameCount++;
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        // Ground Bed Line
        ctx.strokeStyle = "#ffffff";
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(0, GROUND_Y);
        ctx.lineTo(canvas.width, GROUND_Y);
        ctx.stroke();

        // Engine Processing Cycles
        godzilla.update();
        godzilla.draw();

        // Obstacles Deployment Matrix
        if (frameCount % 90 === 0) {
            if (obstacles.length === 0 || (canvas.width - obstacles[obstacles.length - 1].x) > 230) {
                obstacles.push(new BlockObstacle());
            }
        }

        for (let i = obstacles.length - 1; i >= 0; i--) {
            obstacles[i].update();
            obstacles[i].draw();

            if (detectCollision(godzilla, obstacles[i])) {
                endGame();
                return;
            }

            if (obstacles[i].x + obstacles[i].width < 0) {
                obstacles.splice(i, 1);
                score++;
                scoreBoard.innerText = String(score).padStart(5, '0');
                
                if (score % 5 === 0) {
                    gameSpeed += 0.6; // Speed ramp curve
                }
            }
        }

        gameLoopId = requestAnimationFrame(update);
    }

    function endGame() {
        isGameOver = true;
        cancelAnimationFrame(gameLoopId);
        finalScoreText.innerText = "Score: " + score;
        gameOverScreen.style.display = "flex";
    }

    function resetGame() {
        isGameOver = false;
        score = 0;
        gameSpeed = 6;
        frameCount = 0;
        obstacles = [];
        godzilla.jumping = false;
        godzilla.ducking = false;
        godzilla.velocity = 0;
        godzilla.y = GROUND_Y - godzilla.normalHeight;
        scoreBoard.innerText = "00000";
        gameOverScreen.style.display = "none";
        update();
    }

    update();
</script>

</body>
</html>
"""
@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/ping')
def ping():
    return 'Ok', 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)

