// Precalcula los trazados del mapa (Natural Earth vía world-atlas, dominio público)
// Uso: node build_map.mjs land-10m.json salida.json
import fs from "node:fs";
import { geoMercator, geoPath } from "d3-geo";
import { feature } from "topojson-client";
const [, , landFile, out] = process.argv;
const topo = JSON.parse(fs.readFileSync(landFile, "utf8"));
const land = feature(topo, topo.objects.land);
const W = 4000, H = 4000;
const bbox = { type: "MultiPoint", coordinates: [[-6.2, 48.4], [3.6, 48.4], [3.6, 55.6], [-6.2, 55.6]] };
const proj = geoMercator().fitExtent([[0, 0], [W, H]], bbox);
proj.clipExtent([[-50, -50], [W + 50, H + 50]]);
const path = geoPath(proj);
const r = (s) => s.replace(/(\d+)\.\d+/g, "$1");
const places = {
  rochester: [0.501, 51.389], london: [-0.127, 51.499], orford: [1.53, 52.094], framlingham: [1.343, 52.224],
  bungay: [1.437, 52.456], dover: [1.322, 51.129], gaillard: [1.403, 49.238], rouen: [1.099, 49.443],
  caen: [-0.37, 49.182], conwy: [-3.826, 53.28], caernarfon: [-4.277, 53.139], harlech: [-4.109, 52.86],
  beaumaris: [-4.09, 53.264], rhuddlan: [-3.464, 53.289], flint: [-3.13, 53.248], kenilworth: [-1.564, 52.349],
  paris: [2.35, 48.86], york: [-1.08, 53.96], winchester: [-1.31, 51.06], norwich: [1.297, 52.63],
  lincoln: [-0.54, 53.23], exeter: [-3.53, 50.72], bristol: [-2.59, 51.45], chester: [-2.89, 53.19],
};
const P = Object.fromEntries(Object.entries(places).map(([k, v]) => [k, proj(v).map((n) => Math.round(n))]));
const line = (pts) => "M" + pts.map((p) => proj(p).map((n) => n.toFixed(0)).join(",")).join("L");
const rivers = {
  seine: line([[2.35, 48.86], [2.0, 49.0], [1.7, 49.05], [1.403, 49.24], [1.2, 49.35], [1.099, 49.443], [0.8, 49.42], [0.4, 49.45], [0.11, 49.48]]),
  thames: line([[-1.26, 51.75], [-1.1, 51.6], [-0.97, 51.46], [-0.6, 51.48], [-0.3, 51.47], [-0.127, 51.5], [0.2, 51.48], [0.5, 51.5], [0.75, 51.5]]),
  medway: line([[0.25, 51.2], [0.4, 51.3], [0.501, 51.389], [0.6, 51.43], [0.7, 51.45]]),
  conwy: line([[-3.8, 53.05], [-3.81, 53.15], [-3.826, 53.28], [-3.85, 53.31]]),
  ore: line([[1.35, 52.17], [1.45, 52.12], [1.53, 52.094], [1.56, 52.06], [1.48, 52.0]]),
};
fs.writeFileSync(out, JSON.stringify({ W, H, land: r(path(land)), places: P, rivers }));
console.log("ok", fs.statSync(out).size);
