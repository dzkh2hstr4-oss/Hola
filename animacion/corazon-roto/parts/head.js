<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>¿Por qué duele ver a tu ex con otro?</title>
<style>
  html,body{margin:0;background:#1d1916;display:grid;place-items:center;height:100vh}
  canvas{height:min(100vh,177.7vw);width:auto}
</style>
</head>
<body>
<canvas id="c" width="1080" height="1920"></canvas>
<script>
// "¿Por qué duele ver a tu ex con otro?" — an anatomy sketchbook of a broken heart.
// Every pixel is computed; nothing is loaded. draw(frame) is a pure function of the frame.
// The narration is a separate recorded track muxed afterwards (see README.md); its word
// timings are the data below, so the pictures, captions and score are cut to the voice.
const W = 1080, H = 1920, FPS = 30, DUR = 57.6, FRAMES = Math.round(FPS * DUR);
const cv = document.getElementById('c');
cv.width = W; cv.height = H;
let ctx = cv.getContext('2d');

// LOOK — an anatomist's sketchbook: sepia ink that boils, cross-hatched shadow on warm
// laid paper, and ONE colour that matters: the red of the heart, which also becomes the
// red thread that ties every drawing on the page together. Ochre is the nervous system /
// chemistry (secondary), slate blue is the clinic (tertiary, used thinly).
const PAPER = '#efe5cf', INK = '#2b231d', RED = '#c3263a', OCHRE = '#c98a22', SLATE = '#3f5874',
      SKIN = '#f0d2b2', SHADOW = 'rgba(60,35,20,0.16)';
const LOOK = {
  ground: 'paper', wobble: 1, boil: 4,
  font: 'italic 700 {s}px "Bitstream Charter", "Caladea", Georgia, serif',
  labelStyle: 'plain', guideColor: INK,
};
