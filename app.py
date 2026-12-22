import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Car Racing Game", layout="centered")
st.title("🏎️ Car Racing Game")
st.caption("Use Left/Right Arrow keys to dodge traffic!")

game_html = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <style>
    body {
      margin: 0;
      background: #18181b;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      font-family: Arial, sans-serif;
      color: #fff;
      padding: 10px 0;
    }
    #hud {
      margin-bottom: 10px;
      font-size: 18px;
      font-weight: bold;
    }
    canvas {
      background: #2b2b30;
      border: 4px solid #fff;
      border-radius: 8px;
    }
    button {
      margin-top: 10px;
      padding: 8px 16px;
      font-size: 15px;
      border: none;
      border-radius: 6px;
      background: #ef4444;
      color: #fff;
      cursor: pointer;
      display: none;
    }
  </style>
</head>
<body>
  <div id="hud">Score: <span id="score">0</span> | Use ⬅️ ➡️ Arrow Keys</div>
  <canvas id="game" width="360" height="520"></canvas>
  <button id="restartBtn" onclick="resetGame()">Restart Game</button>

  <script>
    const canvas = document.getElementById("game");
    const ctx = canvas.getContext("2d");
    const scoreEl = document.getElementById("score");
    const restartBtn = document.getElementById("restartBtn");

    const lanes = [45, 155, 265];
    let player, enemies, lines, keys, score, speed, gameOver, animId;

    function resetGame() {
      player = { x: lanes[1], y: 420, w: 50, h: 80 };
      enemies = [];
      lines = [0, 140, 280, 420];
      keys = {};
      score = 0;
      speed = 4;
      gameOver = false;
      scoreEl.textContent = "0";
      restartBtn.style.display = "none";
      cancelAnimationFrame(animId);
      loop();
    }

    document.addEventListener("keydown", e => keys[e.key] = true);
    document.addEventListener("keyup", e => keys[e.key] = false);

    function spawnEnemy() {
      const lane = lanes[Math.floor(Math.random() * lanes.length)];
      const last = enemies[enemies.length - 1];
      if (!last || last.y > 150) {
        enemies.push({ x: lane, y: -90, w: 50, h: 80 });
      }
    }

    function isColliding(a, b) {
      return (
        a.x < b.x + b.w &&
        a.x + a.w > b.x &&
        a.y < b.y + b.h &&
        a.y + a.h > b.y
      );
    }

    function update() {
      if (gameOver) return;

      if (keys["ArrowLeft"] && player.x > 20) player.x -= 5;
      if (keys["ArrowRight"] && player.x < canvas.width - player.w - 20) player.x += 5;

      lines.forEach((y, i) => {
        lines[i] += speed + 2;
        if (lines[i] > canvas.height) lines[i] = -40;
      });

      spawnEnemy();

      for (let i = enemies.length - 1; i >= 0; i--) {
        enemies[i].y += speed;

        if (isColliding(player, enemies[i])) {
          gameOver = true;
          restartBtn.style.display = "inline-block";
        }

        if (enemies[i].y > canvas.height) {
          enemies.splice(i, 1);
          score += 10;
          scoreEl.textContent = score;
          if (score % 50 === 0) speed += 0.6;
        }
      }
    }

    function drawCar(car, color) {
      ctx.fillStyle = color;
      ctx.fillRect(car.x, car.y, car.w, car.h);
      ctx.fillStyle = "#111827";
      ctx.fillRect(car.x + 8, car.y + 12, car.w - 16, 18);
      ctx.fillRect(car.x + 8, car.y + 48, car.w - 16, 16);
    }

    function draw() {
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      ctx.fillStyle = "#fbbf24";
      [120, 240].forEach(x => {
        lines.forEach(y => ctx.fillRect(x, y, 6, 35));
      });

      drawCar(player, "#22c55e");
      enemies.forEach(e => drawCar(e, "#ef4444"));

      if (gameOver) {
        ctx.fillStyle = "rgba(0,0,0,0.65)";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.fillStyle = "#fff";
        ctx.font = "34px Arial";
        ctx.textAlign = "center";
        ctx.fillText("GAME OVER", canvas.width / 2, canvas.height / 2 - 10);
        ctx.font = "20px Arial";
        ctx.fillText("Final Score: " + score, canvas.width / 2, canvas.height / 2 + 30);
      }
    }

    function loop() {
      update();
      draw();
      if (!gameOver) animId = requestAnimationFrame(loop);
    }

    resetGame();
  </script>
</body>
</html>
"""

components.html(game_html, height=620, scrolling=False)
