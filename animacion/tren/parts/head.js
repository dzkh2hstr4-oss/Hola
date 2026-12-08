<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>El tren de las 3:17</title>
<style>
  html,body{margin:0;background:#000;display:grid;place-items:center;height:100vh}
  canvas{height:min(100vh,177.7vw);width:auto}
</style>
</head>
<body>
<canvas id="c" width="1080" height="1920"></canvas>
<script>
// "El tren de las 3:17" — a second-person night horror short. Every pixel is computed.
// Look: flat low-poly night (faceted mountains, parallax), rain, fog, pools of light.
// draw(frame) is a pure function of the frame; the recorded narration is muxed afterwards
// and its word timings (WORDS) drive the cuts, the captions and the score.
const W = 1080, H = 1920, FPS = 30;
const cv = document.getElementById('c');
cv.width = W; cv.height = H;
let ctx = cv.getContext('2d');
// palette: night blues, one warm light (sodium), headlight white, and red for danger
const PAPER = '#0b1118', INK = '#05080c', SODIUM = '#ffc874', HEAD = '#f4f1e6', DANGER = '#ff2b2b',
      JACKET = '#e8b020', SHADOW = 'rgba(0,0,0,0.3)', RED = DANGER, BLUE = '#1b2733', YELLOW = JACKET;
const LOOK = { ground: 'flat', wobble: 0, boil: 0, font: '700 {s}px Inter, sans-serif', labelStyle: 'plain', guideColor: '#fff' };
