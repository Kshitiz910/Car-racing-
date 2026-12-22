import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Coastal Highway Car Racing", layout="centered")
st.title("🏎️ Coastal Highway Racing")
st.caption("Hills, trees aur sea ke beech real car drive karein! Left/Right buttons ya Arrow keys use karein.")

game_html = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <style>
    body {
      margin: 0;
      background: #0f172a;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      font-family: 'Segoe UI', Arial, sans-serif;
      color: #fff;
      padding: 8px 0;
      user-select: none;
      -webkit-user-select: none;
    }
    #hud {
      width: 420px;
      display: flex;
      justify-content: space-between;
      margin-bottom: 8px;
      font-size: 16px;
      font-weight: bold;
      background: #1e293b;
      padding: 8px 14px;
      border-radius: 8px;
      box-sizing: border-box;
    }
    canvas {
      border: 3px solid #334155;
      border-radius: 10px;
      box-shadow: 0 10px 25px rgba(0,0,0,0.5);
      touch-action: none;
    }
    .controls {
      margin-top: 12px;
      display: flex;
      gap: 20px;
    }
    .ctrl-btn {
      width: 130px;
      height: 52px;
      font-size: 19px;
      font-weight: bold;
      border: none;
      border-radius: 10px;
      background: #2563eb;
      color: #fff;
      cursor: pointer;
      box-shadow: 0 4px 10px rgba(37,99,235,0.4);
    }
    .ctrl-btn:active {
      background: #1d4ed8;
      transform: scale(0.96);
    }
    #restartBtn {
      margin-top: 10px;
      padding: 9px 20px;
      font-size: 15px;
      font-weight: bold;
      border: none;
      border-radius: 8px;
      background: #ef4444;
      color: #fff;
      cursor: pointer;
      display: none;
    }
  </style>
</head>
<body>
  <div id="hud">
    <span>Score: <span id="score">0</span></span>
    <span>Speed: <span id="spd">80</span> km/h</span>
  </div>
  <canvas id="game" width="420" height="500"></canvas>

  <div class="controls">
    <button id="leftBtn" class="ctrl-btn">⬅️ LEFT</button>
    <button id="rightBtn" class="ctrl-btn">RIGHT ➡️</button>
  </div>

  <button id="restartBtn" onclick="resetGame()">Restart Game</button>

  <script>
    const canvas = document.getElementById("game");
    const ctx = canvas.getContext("2d");
    const scoreEl = document.getElementById("score");
    const spdEl = document.getElementById("spd");
    const restartBtn = document.getElementById("restartBtn");
    const leftBtn = document.getElementById("leftBtn");
    const rightBtn = document.getElementById("rightBtn");

    // Road layout: left grass/hills (0-90), road (90-330), beach/sea (330-420)
    const ROAD_LEFT = 90;
    const ROAD_RIGHT = 330;
    const lanes = [110, 188, 266]; // car width ~44

    let player, enemies, lines, trees, waves, keys, moveLeft, moveRight, score, speed, hillOffset, gameOver, animId;

    const enemyColors = ["#e11d48", "#f59e0b", "#0ea5e9", "#8b5cf6", "#10b981"];

    function resetGame() {
      player = { x: lanes[1], y: 390, w: 44, h: 82 };
      enemies = [];
      lines = [0, 100, 200, 300, 400];
      trees = [];
      for (let i = 0; i < 8; i++) {
        trees.push({ x: Math.random() * 55 + 10, y: i * 70, size: 16 + Math.random() * 10, type: Math.random() > 0.5 ? "pine" : "palm" });
      }
      waves = [];
      for (let i = 0; i < 10; i++) {
        waves.push({ y: i * 55, offset: Math.random() * 20 });
      }
      keys = {};
      moveLeft = false;
      moveRight = false;
      score = 0;
      speed = 5;
      hillOffset = 0;
      gameOver = false;
      scoreEl.textContent = "0";
      spdEl.textContent = "80";
      restartBtn.style.display = "none";
      cancelAnimationFrame(animId);
      loop();
    }

    document.addEventListener("keydown", e => keys[e.key] = true);
    document.addEventListener("keyup", e => keys[e.key] = false);

    function bindHold(btn, setDir) {
      btn.addEventListener("mousedown", () => setDir(true));
      btn.addEventListener("mouseup", () => setDir(false));
      btn.addEventListener("mouseleave", () => setDir(false));
      btn.addEventListener("touchstart", e => { e.preventDefault(); setDir(true); }, { passive: false });
      btn.addEventListener("touchend", e => { e.preventDefault(); setDir(false); }, { passive: false });
      btn.addEventListener("touchcancel", () => setDir(false));
    }
    bindHold(leftBtn, v => moveLeft = v);
    bindHold(rightBtn, v => moveRight = v);

    function spawnEnemy() {
      const last = enemies[enemies.length - 1];
      if (!last || last.y > 160) {
        const lane = lanes[Math.floor(Math.random() * lanes.length)];
        const color = enemyColors[Math.floor(Math.random() * enemyColors.length)];
        enemies.push({ x: lane, y: -100, w: 44, h: 82, color });
      }
    }

    function isColliding(a, b) {
      return (
        a.x + 4 < b.x + b.w - 4 &&
        a.x + a.w - 4 > b.x + 4 &&
        a.y + 4 < b.y + b.h - 4 &&
        a.y + a.h - 4 > b.y + 4
      );
    }

    function drawBackground() {
      // Left side lush hill slope base
      ctx.fillStyle = "#166534";
      ctx.fillRect(0, 0, ROAD_LEFT, canvas.height);

      // Rolling big hills on left
      ctx.fillStyle = "#15803d";
      for (let i = -1; i < 4; i++) {
        const hy = ((i * 180 + hillOffset) % 720) - 180;
        ctx.beginPath();
        ctx.moveTo(0, hy);
        ctx.quadraticCurveTo(68, hy + 60, 0, hy + 150);
        ctx.fill();

        // Lighter hill ridge / highlight
        ctx.fillStyle = "#22c55e";
        ctx.beginPath();
        ctx.moveTo(0, hy + 15);
        ctx.quadraticCurveTo(42, hy + 55, 0, hy + 110);
        ctx.fill();
        ctx.fillStyle = "#15803d";
      }

      // Beach sand strip on right
      ctx.fillStyle = "#fde68a";
      ctx.fillRect(ROAD_RIGHT, 0, 22, canvas.height);

      // Sea / Ocean gradient on right
      const seaGrad = ctx.createLinearGradient(ROAD_RIGHT + 22, 0, canvas.width, 0);
      seaGrad.addColorStop(0, "#0ea5e9");
      seaGrad.addColorStop(1, "#0369a1");
      ctx.fillStyle = seaGrad;
      ctx.fillRect(ROAD_RIGHT + 22, 0, canvas.width - (ROAD_RIGHT + 22), canvas.height);

      // Animated white sea waves & foam
      ctx.strokeStyle = "rgba(255,255,255,0.65)";
      ctx.lineWidth = 2;
      waves.forEach(w => {
        ctx.beginPath();
        ctx.moveTo(ROAD_RIGHT + 24, w.y);
        ctx.quadraticCurveTo(ROAD_RIGHT + 38 + Math.sin(w.y * 0.05) * 6, w.y + 12, ROAD_RIGHT + 26, w.y + 26);
        ctx.stroke();

        ctx.beginPath();
        ctx.moveTo(ROAD_RIGHT + 52, w.y + 15);
        ctx.quadraticCurveTo(ROAD_RIGHT + 68, w.y + 25, ROAD_RIGHT + 54, w.y + 38);
        ctx.stroke();
      });

      // Asphalt highway
      ctx.fillStyle = "#334155";
      ctx.fillRect(ROAD_LEFT, 0, ROAD_RIGHT - ROAD_LEFT, canvas.height);

      // Guardrails / road borders
      ctx.fillStyle = "#f8fafc";
      ctx.fillRect(ROAD_LEFT, 0, 5, canvas.height);
      ctx.fillRect(ROAD_RIGHT - 5, 0, 5, canvas.height);

      // Dashed lane dividers
      ctx.fillStyle = "#fbbf24";
      [170, 250].forEach(lx => {
        lines.forEach(y => ctx.fillRect(lx - 2, y, 4, 42));
      });
    }

    function drawTrees() {
      trees.forEach(t => {
        if (t.type === "pine") {
          // Shadow
          ctx.fillStyle = "rgba(0,0,0,0.25)";
          ctx.beginPath();
          ctx.ellipse(t.x + 6, t.y + 6, t.size * 0.9, t.size * 0.6, 0, 0, Math.PI * 2);
          ctx.fill();
          // Outer pine foliage
          ctx.fillStyle = "#064e3b";
          ctx.beginPath();
          ctx.arc(t.x, t.y, t.size, 0, Math.PI * 2);
          ctx.fill();
          // Inner highlight
          ctx.fillStyle = "#10b981";
          ctx.beginPath();
          ctx.arc(t.x - 3, t.y - 3, t.size * 0.55, 0, Math.PI * 2);
          ctx.fill();
        } else {
          // Palm-like canopy
          ctx.fillStyle = "#14532d";
          for (let a = 0; a < 6; a++) {
            const ang = (a * Math.PI) / 3;
            ctx.beginPath();
            ctx.ellipse(t.x + Math.cos(ang) * 9, t.y + Math.sin(ang) * 9, 10, 4, ang, 0, Math.PI * 2);
            ctx.fill();
          }
          ctx.fillStyle = "#4d7c0f";
          ctx.beginPath();
          ctx.arc(t.x, t.y, 4, 0, Math.PI * 2);
          ctx.fill();
        }
      });
    }

    function drawRealCar(car, bodyColor, isPlayer) {
      const { x, y, w, h } = car;

      // Ground shadow
      ctx.fillStyle = "rgba(0,0,0,0.35)";
      ctx.beginPath();
      ctx.roundRect(x + 4, y + 6, w, h, 10);
      ctx.fill();

      // Wheels
      ctx.fillStyle = "#0f172a";
      ctx.fillRect(x - 3, y + 12, 5, 16);
      ctx.fillRect(x + w - 2, y + 12, 5, 16);
      ctx.fillRect(x - 3, y + h - 28, 5, 16);
      ctx.fillRect(x + w - 2, y + h - 28, 5, 16);

      // Side mirrors
      ctx.fillStyle = bodyColor;
      ctx.fillRect(x - 4, y + 26, 6, 4);
      ctx.fillRect(x + w - 2, y + 26, 6, 4);

      // Main chassis (sleek rounded sports car)
      ctx.fillStyle = bodyColor;
      ctx.beginPath();
      ctx.roundRect(x, y, w, h, 12);
      ctx.fill();

      // Center racing stripe for player car
      if (isPlayer) {
        ctx.fillStyle = "#f8fafc";
        ctx.fillRect(x + w / 2 - 4, y + 2, 8, h - 4);
      }

      // Hood shading
      ctx.fillStyle = "rgba(255,255,255,0.18)";
      ctx.beginPath();
      ctx.roundRect(x + 6, y + 6, w - 12, 18, 6);
      ctx.fill();

      // Front & rear windshields
      ctx.fillStyle = "#0f172a";
      ctx.beginPath();
      ctx.roundRect(x + 5, y + 24, w - 10, 16, 4);
      ctx.fill();

      ctx.beginPath();
      ctx.roundRect(x + 6, y + h - 24, w - 12, 12, 4);
      ctx.fill();

      // Roof
      ctx.fillStyle = bodyColor;
      ctx.beginPath();
      ctx.roundRect(x + 7, y + 40, w - 14, h - 64, 4);
      ctx.fill();

      // Headlights
      ctx.fillStyle = "#fef08a";
      ctx.fillRect(x + 5, y + 1, 9, 4);
      ctx.fillRect(x + w - 14, y + 1, 9, 4);

      // Headlight beam for player
      if (isPlayer) {
        ctx.fillStyle = "rgba(254, 240, 138, 0.14)";
        ctx.beginPath();
        ctx.moveTo(x + 6, y);
        ctx.lineTo(x - 10, y - 55);
        ctx.lineTo(x + w + 10, y - 55);
        ctx.lineTo(x + w - 6, y);
        ctx.closePath();
        ctx.fill();
      }

      // Taillights
      ctx.fillStyle = "#ef4444";
      ctx.fillRect(x + 5, y + h - 4, 9, 4);
      ctx.fillRect(x + w - 14, y + h - 4, 9, 4);
    }

    function update() {
      if (gameOver) return;

      const goLeft = keys["ArrowLeft"] || moveLeft;
      const goRight = keys["ArrowRight"] || moveRight;

      if (goLeft && player.x > ROAD_LEFT + 8) player.x -= 5;
      if (goRight && player.x < ROAD_RIGHT - player.w - 8) player.x += 5;

      hillOffset += speed * 0.6;

      lines.forEach((y, i) => {
        lines[i] += speed + 2;
        if (lines[i] > canvas.height) lines[i] = -50;
      });

      trees.forEach(t => {
        t.y += speed;
        if (t.y > canvas.height + 25) {
          t.y = -25;
          t.x = Math.random() * 55 + 10;
        }
      });

      waves.forEach(w => {
        w.y += speed * 0.5;
        if (w.y > canvas.height + 20) w.y = -30;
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
          if (score % 50 === 0) {
            speed += 0.6;
            spdEl.textContent = Math.round(80 + (speed - 5) * 18);
          }
        }
      }
    }

    function draw() {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      drawBackground();
      drawTrees();
      drawRealCar(player, "#dc2626", true);
      enemies.forEach(e => drawRealCar(e, e.color, false));

      if (gameOver) {
        ctx.fillStyle = "rgba(15, 23, 42, 0.72)";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.fillStyle = "#fff";
        ctx.font = "bold 36px Arial";
        ctx.textAlign = "center";
        ctx.fillText("GAME OVER", canvas.width / 2, canvas.height / 2 - 10);
        ctx.font = "20px Arial";
        ctx.fillText("Final Score: " + score, canvas.width / 2, canvas.height / 2 + 28);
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

components.html(game_html, height=660, scrolling=False)
