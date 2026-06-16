from flask import Flask, render_template_string

app = Flask(__name__)

# HTML, CSS, and JavaScript bundled together for easy execution
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>1D Blue Runner Game</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            background-color: #1a1a1a;
            font-family: 'Arial', sans-serif;
        }
        #gameContainer {
            position: relative;
            text-align: center;
        }
        /* The game canvas with the requested blue background */
        canvas {
            background-color: #0077be; 
            border: 4px solid #ffffff;
            box-shadow: 0px 10px 20px rgba(0,0,0,0.5);
            display: block;
        }
        #scoreBoard {
            position: absolute;
            top: 20px;
            right: 20px;
            color: white;
            font-size: 24px;
            font-weight: bold;
        }
        #gameOverScreen {
            display: none;
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            color: white;
            background: rgba(0, 0, 0, 0.8);
            padding: 20px 40px;
            border-radius: 10px;
            text-align: center;
        }
        button {
            margin-top: 15px;
            padding: 10px 20px;
            font-size: 16px;
            background-color: #ff4757;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
        }
        button:hover {
            background-color: #ff6b81;
        }
    </style>
</head>
<body>

<div id="gameContainer">
    <div id="scoreBoard">Score: 0</div>
    <canvas id="gameCanvas" width="800" height="300"></canvas>
    <div id="gameOverScreen">
        <h1>Game Over</h1>
        <p id="finalScore">Your Score: 0</p>
        <button onclick="resetGame()">Play Again</button>
    </div>
</div>

<script>
    const canvas = document.getElementById("gameCanvas");
    const ctx = canvas.getContext("2d");
    const scoreBoard = document.getElementById("scoreBoard");
    const gameOverScreen = document.getElementById("gameOverScreen");
    const finalScoreText = document.getElementById("finalScore");

    // Game Variables
    let score = 0;
    let gameLoopId;
    let isGameOver = false;
    let obstacles = [];
    let gameSpeed = 5;
    let frameCount = 0;

    // Character Object (The Runner)
    const runner = {
        x: 50,
        y: 200,
        width: 30,
        height: 40,
        color: "#ffffff",
        jumping: false,
        velocity: 0,
        gravity: 0.6,
        jumpStrength: -12,
        groundY: 200
    };

    // Obstacle Class
    class Obstacle {
        constructor() {
            this.x = canvas.width;
            this.width = 20;
            this.height = 30 + Math.random() * 25; // Random heights like the Chrome game
            this.y = 240 - this.height; // Keeps them glued to the ground
            this.color = "#ff4757";
        }

        update() {
            this.x -= gameSpeed;
        }

        draw() {
            ctx.fillStyle = this.color;
            ctx.fillRect(this.x, this.y, this.width, this.height);
        }
    }

    // Handle Input (Spacebar or Up Arrow to Jump)
    window.addEventListener("keydown", function(e) {
        if ((e.code === "Space" || e.code === "ArrowUp") && !runner.jumping && !isGameOver) {
            runner.jumping = true;
            runner.velocity = runner.jumpStrength;
        }
    });

    function spawnObstacles() {
        // Spawn obstacles dynamically based on a randomized frame window
        if (frameCount % 120 === 0 || (frameCount % 70 === 0 && Math.random() > 0.7)) {
            // Prevent spawning obstacles right next to each other
            if (obstacles.length === 0 || (canvas.width - obstacles[obstacles.length - 1].x) > 200) {
                obstacles.push(new Obstacle());
            }
        }
    }

    function detectCollision(rect1, rect2) {
        return (
            rect1.x < rect2.x + rect2.width &&
            rect1.x + rect1.width > rect2.x &&
            rect1.y < rect2.y + rect2.height &&
            rect1.y + rect1.height > rect2.y
        );
    }

    function update() {
        if (isGameOver) return;

        frameCount++;
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        // Draw Ground Line
        ctx.strokeStyle = "#ffffff";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(0, 240);
        ctx.lineTo(canvas.width, 240);
        ctx.stroke();

        // Runner Physics (Jump & Gravity)
        if (runner.jumping) {
            runner.velocity += runner.gravity;
            runner.y += runner.velocity;

            // Check if landed
            if (runner.y >= runner.groundY) {
                runner.y = runner.groundY;
                runner.jumping = false;
                runner.velocity = 0;
            }
        }

        // Draw Runner
        ctx.fillStyle = runner.color;
        ctx.fillRect(runner.x, runner.y, runner.width, runner.height);

        // Handle Obstacles
        spawnObstacles();
        for (let i = obstacles.length - 1; i >= 0; i--) {
            obstacles[i].update();
            obstacles[i].draw();

            // Check collision
            if (detectCollision(runner, obstacles[i])) {
                endGame();
            }

            // Remove off-screen obstacles and increase score
            if (obstacles[i].x + obstacles[i].width < 0) {
                obstacles.splice(i, 1);
                score++;
                scoreBoard.innerText = "Score: " + score;
                
                // Gradually speed up the game
                if (score % 5 === 0) {
                    gameSpeed += 0.5;
                }
            }
        }

        gameLoopId = requestAnimationFrame(update);
    }

    function endGame() {
        isGameOver = true;
        cancelAnimationFrame(gameLoopId);
        finalScoreText.innerText = "Your Score: " + score;
        gameOverScreen.style.display = "block";
    }

    function resetGame() {
        isGameOver = false;
        score = 0;
        gameSpeed = 5;
        frameCount = 0;
        obstacles = [];
        runner.y = runner.groundY;
        runner.jumping = false;
        runner.velocity = 0;
        scoreBoard.innerText = "Score: 0";
        gameOverScreen.style.display = "none";
        update();
    }

    // Start the game initially
    update();
</script>

</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

 
 
 @app.route('/ping')
 def home()
      return 'Ok' ,200
      if __name__ == '__main__':
    app.run(debug=True, port=5000)