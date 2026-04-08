import { useCallback, useEffect, useRef, useState } from "react";

type Point = { x: number; y: number };
type Direction = "UP" | "DOWN" | "LEFT" | "RIGHT";

const GRID_SIZE = 20;
const CELL_SIZE = 20;
const INITIAL_SPEED = 300;

export default function SnakeGame({ onClose }: { onClose: () => void }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [score, setScore] = useState(0);
  const [highScore, setHighScore] = useState(() =>
    Number(localStorage.getItem("snake_high_score") || 0)
  );
  const [gameOver, setGameOver] = useState(false);
  const [paused, setPaused] = useState(false);
  const [started, setStarted] = useState(false);

  const snakeRef = useRef<Point[]>([{ x: 10, y: 10 }]);
  const dirRef = useRef<Direction>("RIGHT");
  const nextDirRef = useRef<Direction>("RIGHT");
  const foodRef = useRef<Point>(randomFood());
  const speedRef = useRef(INITIAL_SPEED);
  const loopRef = useRef<number | null>(null);

  function randomFood(): Point {
    return {
      x: Math.floor(Math.random() * GRID_SIZE),
      y: Math.floor(Math.random() * GRID_SIZE),
    };
  }

  const draw = useCallback(() => {
    const ctx = canvasRef.current?.getContext("2d");
    if (!ctx) return;
    const W = GRID_SIZE * CELL_SIZE;

    // Background
    ctx.fillStyle = "#1a1a2e";
    ctx.fillRect(0, 0, W, W);

    // Grid lines
    ctx.strokeStyle = "#16213e";
    ctx.lineWidth = 0.5;
    for (let i = 0; i <= GRID_SIZE; i++) {
      ctx.beginPath();
      ctx.moveTo(i * CELL_SIZE, 0);
      ctx.lineTo(i * CELL_SIZE, W);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(0, i * CELL_SIZE);
      ctx.lineTo(W, i * CELL_SIZE);
      ctx.stroke();
    }

    // Food
    const food = foodRef.current;
    ctx.fillStyle = "#e74c3c";
    ctx.beginPath();
    ctx.arc(
      food.x * CELL_SIZE + CELL_SIZE / 2,
      food.y * CELL_SIZE + CELL_SIZE / 2,
      CELL_SIZE / 2 - 2,
      0,
      Math.PI * 2
    );
    ctx.fill();

    // Snake
    const snake = snakeRef.current;
    snake.forEach((seg, i) => {
      const isHead = i === 0;
      const brightness = 1 - (i / snake.length) * 0.4;
      ctx.fillStyle = isHead
        ? "#2ecc71"
        : `rgba(46, 204, 113, ${brightness})`;
      const r = isHead ? 4 : 2;
      ctx.beginPath();
      ctx.roundRect(
        seg.x * CELL_SIZE + 1,
        seg.y * CELL_SIZE + 1,
        CELL_SIZE - 2,
        CELL_SIZE - 2,
        r
      );
      ctx.fill();
    });
  }, []);

  const tick = useCallback(() => {
    dirRef.current = nextDirRef.current;
    const snake = [...snakeRef.current];
    const head = { ...snake[0] };

    switch (dirRef.current) {
      case "UP": head.y -= 1; break;
      case "DOWN": head.y += 1; break;
      case "LEFT": head.x -= 1; break;
      case "RIGHT": head.x += 1; break;
    }

    // Wall collision
    if (head.x < 0 || head.x >= GRID_SIZE || head.y < 0 || head.y >= GRID_SIZE) {
      setGameOver(true);
      return;
    }

    // Self collision
    if (snake.some((s) => s.x === head.x && s.y === head.y)) {
      setGameOver(true);
      return;
    }

    snake.unshift(head);

    // Eat food
    if (head.x === foodRef.current.x && head.y === foodRef.current.y) {
      const newScore = score + 10;
      setScore(newScore);
      if (newScore > highScore) {
        setHighScore(newScore);
        localStorage.setItem("snake_high_score", String(newScore));
      }
      // New food not on snake
      let newFood: Point;
      do {
        newFood = randomFood();
      } while (snake.some((s) => s.x === newFood.x && s.y === newFood.y));
      foodRef.current = newFood;
      // Gradual speed up: starts slow, gets faster every 30 points
      speedRef.current = Math.max(80, INITIAL_SPEED - Math.floor(newScore / 30) * 15);
    } else {
      snake.pop();
    }

    snakeRef.current = snake;
    draw();
  }, [score, highScore, draw]);

  // Game loop
  useEffect(() => {
    if (!started || gameOver || paused) return;
    const id = window.setInterval(tick, speedRef.current);
    loopRef.current = id;
    return () => window.clearInterval(id);
  }, [started, gameOver, paused, tick]);

  // Keyboard controls
  useEffect(() => {
    const handleKey = (e: KeyboardEvent) => {
      const dir = dirRef.current;
      switch (e.key) {
        case "ArrowUp": case "w":
          if (dir !== "DOWN") nextDirRef.current = "UP"; break;
        case "ArrowDown": case "s":
          if (dir !== "UP") nextDirRef.current = "DOWN"; break;
        case "ArrowLeft": case "a":
          if (dir !== "RIGHT") nextDirRef.current = "LEFT"; break;
        case "ArrowRight": case "d":
          if (dir !== "LEFT") nextDirRef.current = "RIGHT"; break;
        case " ":
          e.preventDefault();
          if (gameOver) restart();
          else if (!started) setStarted(true);
          else setPaused((p) => !p);
          break;
        case "Escape":
          onClose(); break;
      }
    };
    window.addEventListener("keydown", handleKey);
    return () => window.removeEventListener("keydown", handleKey);
  }, [gameOver, started, onClose]);

  // Touch controls
  const touchStart = useRef<Point | null>(null);
  const handleTouchStart = (e: React.TouchEvent) => {
    touchStart.current = { x: e.touches[0].clientX, y: e.touches[0].clientY };
  };
  const handleTouchEnd = (e: React.TouchEvent) => {
    if (!touchStart.current) return;
    const dx = e.changedTouches[0].clientX - touchStart.current.x;
    const dy = e.changedTouches[0].clientY - touchStart.current.y;
    const dir = dirRef.current;
    if (Math.abs(dx) > Math.abs(dy)) {
      if (dx > 30 && dir !== "LEFT") nextDirRef.current = "RIGHT";
      else if (dx < -30 && dir !== "RIGHT") nextDirRef.current = "LEFT";
    } else {
      if (dy > 30 && dir !== "UP") nextDirRef.current = "DOWN";
      else if (dy < -30 && dir !== "DOWN") nextDirRef.current = "UP";
    }
    if (!started) setStarted(true);
  };

  const restart = () => {
    snakeRef.current = [{ x: 10, y: 10 }];
    dirRef.current = "RIGHT";
    nextDirRef.current = "RIGHT";
    foodRef.current = randomFood();
    speedRef.current = INITIAL_SPEED;
    setScore(0);
    setGameOver(false);
    setPaused(false);
    setStarted(true);
  };

  // Initial draw
  useEffect(() => { draw(); }, [draw]);

  return (
    <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-4" data-testid="snake-game">
      <div className="bg-[#0f3460] rounded-2xl shadow-2xl p-6 flex flex-col items-center gap-4 max-w-[460px]">
        <div className="flex items-center justify-between w-full">
          <div className="text-white">
            <span className="text-sm opacity-60">Score</span>
            <span className="ml-2 text-xl font-bold text-green-400">{score}</span>
            <span className="ml-4 text-sm opacity-60">Best</span>
            <span className="ml-2 text-lg font-semibold text-yellow-400">{highScore}</span>
          </div>
          <button
            onClick={onClose}
            className="text-white/50 hover:text-white text-2xl min-w-[44px] min-h-[44px] flex items-center justify-center"
            data-testid="snake-close"
          >
            X
          </button>
        </div>

        <div className="relative" onTouchStart={handleTouchStart} onTouchEnd={handleTouchEnd}>
          <canvas
            ref={canvasRef}
            width={GRID_SIZE * CELL_SIZE}
            height={GRID_SIZE * CELL_SIZE}
            className="rounded-lg border-2 border-[#16213e]"
          />
          {!started && !gameOver && (
            <div className="absolute inset-0 flex flex-col items-center justify-center bg-black/50 rounded-lg">
              <p className="text-white text-2xl font-bold mb-2">Snake Game</p>
              <p className="text-white/60 text-sm mb-4">Swipe or use arrow keys</p>
              <button
                onClick={() => setStarted(true)}
                className="px-8 py-3 bg-green-500 text-white rounded-xl font-bold hover:bg-green-600 min-h-[44px]"
                data-testid="snake-start"
              >
                Play
              </button>
            </div>
          )}
          {paused && (
            <div className="absolute inset-0 flex items-center justify-center bg-black/50 rounded-lg">
              <p className="text-white text-3xl font-bold">Paused</p>
            </div>
          )}
          {gameOver && (
            <div className="absolute inset-0 flex flex-col items-center justify-center bg-black/60 rounded-lg">
              <p className="text-red-400 text-2xl font-bold mb-1">Game Over</p>
              <p className="text-white text-lg mb-4">Score: {score}</p>
              <button
                onClick={restart}
                className="px-8 py-3 bg-green-500 text-white rounded-xl font-bold hover:bg-green-600 min-h-[44px]"
                data-testid="snake-restart"
              >
                Play Again
              </button>
            </div>
          )}
        </div>

        {/* Touch D-pad for mobile */}
        <div className="grid grid-cols-3 gap-1 w-40 md:hidden">
          <div />
          <button onClick={() => { nextDirRef.current = "UP"; if (!started) setStarted(true); }}
            className="bg-white/10 text-white rounded-lg py-3 text-xl active:bg-white/20">^</button>
          <div />
          <button onClick={() => { nextDirRef.current = "LEFT"; if (!started) setStarted(true); }}
            className="bg-white/10 text-white rounded-lg py-3 text-xl active:bg-white/20">&lt;</button>
          <button onClick={() => { nextDirRef.current = "DOWN"; if (!started) setStarted(true); }}
            className="bg-white/10 text-white rounded-lg py-3 text-xl active:bg-white/20">v</button>
          <button onClick={() => { nextDirRef.current = "RIGHT"; if (!started) setStarted(true); }}
            className="bg-white/10 text-white rounded-lg py-3 text-xl active:bg-white/20">&gt;</button>
        </div>
      </div>
    </div>
  );
}
