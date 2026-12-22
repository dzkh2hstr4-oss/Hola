#!/usr/bin/env node
// Sube un vídeo a Gemini y guarda en revision.md los fallos con su segundo exacto.
// Uso: node scripts/revisar-video.mjs <video.mp4> [--fps 5] [--salida revision.md]
import { createReadStream, existsSync, statSync, writeFileSync } from "node:fs";
import { basename, dirname, extname, resolve } from "node:path";
import { setTimeout as esperar } from "node:timers/promises";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";

const MODELO = "gemini-4-hydrogen";
const API = "https://generativelanguage.googleapis.com";
const MAX_BYTES = 2 * 1024 ** 3; // límite de la File API
const MAX_FOTOGRAMAS = 600; // para no agotar la cuota gratuita con vídeos largos
const TIPOS = {
  ".mp4": "video/mp4",
  ".mov": "video/quicktime",
  ".webm": "video/webm",
  ".avi": "video/x-msvideo",
  ".mpg": "video/mpeg",
  ".mpeg": "video/mpeg",
};

const INSTRUCCIONES = `Eres un revisor técnico de vídeo muy exigente. Mira y escucha el vídeo entero y busca SOLO fallos reales de estos tipos:
1. Textos cortados, ilegibles o que se pisan con otros elementos.
2. Animaciones bruscas: saltos, parpadeos, apariciones o cortes sin transición que parezcan un error.
3. Elementos que se salen de la pantalla o quedan demasiado pegados al borde.
4. Audio desfasado respecto a la imagen, cortado, con chasquidos o que termina de golpe.

Responde en español y en Markdown, con esta estructura exacta:
## Resumen
Dos o tres frases y un veredicto: "Listo para publicar" o "Necesita cambios".
## Fallos
Una tabla con las columnas: Segundo | Tipo | Gravedad (alta/media/baja) | Qué pasa | Cómo arreglarlo
Ordénala por tiempo. Escribe el momento como MM:SS.d (por ejemplo 00:07.4); si dura, inicio–fin.
## Sin problemas
Las categorías de la lista en las que no has encontrado nada.

No inventes fallos para rellenar: si no hay ninguno, dilo. Si dudas de uno, márcalo como "(dudoso)".`;

const raiz = resolve(dirname(fileURLToPath(import.meta.url)), "..");
let clave = "";

async function pedir(url, opciones = {}, intentos = 1) {
  for (let i = 1; ; i++) {
    const r = await fetch(url, {
      ...opciones,
      headers: { "x-goog-api-key": clave, ...opciones.headers },
    });
    if (r.ok) return r;
    const texto = await r.text();
    if (i < intentos && [429, 500, 503].includes(r.status)) {
      console.log(
        `  Gemini está ocupado (${r.status}); reintento en ${i * 20} s…`,
      );
      await esperar(i * 20_000);
      continue;
    }
    let detalle = texto.slice(0, 500);
    try {
      detalle = JSON.parse(texto).error.message;
    } catch {}
    throw new Error(`Gemini respondió ${r.status}: ${detalle}`);
  }
}

async function subir(ruta, bytes, tipo) {
  const inicio = await pedir(`${API}/upload/v1beta/files`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Goog-Upload-Protocol": "resumable",
      "X-Goog-Upload-Command": "start",
      "X-Goog-Upload-Header-Content-Length": String(bytes),
      "X-Goog-Upload-Header-Content-Type": tipo,
    },
    body: JSON.stringify({ file: { display_name: "video" } }),
  });
  const destino = inicio.headers.get("x-goog-upload-url");
  if (!destino) throw new Error("Gemini no devolvió la dirección de subida.");
  const r = await pedir(destino, {
    method: "POST",
    headers: {
      "Content-Length": String(bytes),
      "X-Goog-Upload-Offset": "0",
      "X-Goog-Upload-Command": "upload, finalize",
    },
    body: createReadStream(ruta),
    duplex: "half",
  });
  return (await r.json()).file;
}

async function esperarProcesado(archivo) {
  const limite = Date.now() + 10 * 60_000;
  while (archivo.state !== "ACTIVE") {
    if (archivo.state === "FAILED")
      throw new Error(
        `Gemini no pudo procesar el vídeo: ${archivo.error?.message ?? "sin detalle"}`,
      );
    if (Date.now() > limite)
      throw new Error("Gemini tardó más de 10 minutos en procesar el vídeo.");
    await esperar(3000);
    archivo = await (
      await pedir(`${API}/v1beta/${archivo.name}`, {}, 3)
    ).json();
  }
  return archivo;
}

async function revisar(archivo, fps) {
  const r = await pedir(
    `${API}/v1beta/models/${MODELO}:generateContent`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        contents: [
          {
            role: "user",
            parts: [
              {
                fileData: { fileUri: archivo.uri, mimeType: archivo.mimeType },
                videoMetadata: { fps },
              },
              { text: INSTRUCCIONES },
            ],
          },
        ],
        generationConfig: { mediaResolution: "MEDIA_RESOLUTION_HIGH" },
      }),
    },
    4,
  );
  const datos = await r.json();
  const candidato = datos.candidates?.[0];
  const texto = (candidato?.content?.parts ?? [])
    .filter((p) => p.text && !p.thought)
    .map((p) => p.text)
    .join("")
    .trim();
  const motivo =
    candidato?.finishReason ??
    datos.promptFeedback?.blockReason ??
    "desconocido";
  if (!texto || motivo !== "STOP")
    throw new Error(`Gemini no terminó la revisión (motivo: ${motivo}).`);
  return texto;
}

async function main() {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: { fps: { type: "string" }, salida: { type: "string" } },
  });
  if (positionals.length !== 1)
    throw new Error(
      "Uso: node scripts/revisar-video.mjs <video.mp4> [--fps 5] [--salida revision.md]",
    );

  const ruta = resolve(positionals[0]);
  if (!existsSync(ruta) || !statSync(ruta).isFile())
    throw new Error(`No encuentro el vídeo: ${ruta}`);
  const tipo = TIPOS[extname(ruta).toLowerCase()];
  if (!tipo)
    throw new Error(
      `Formato no admitido. Usa: ${Object.keys(TIPOS).join(", ")}`,
    );
  const { size } = statSync(ruta);
  if (size === 0) throw new Error("El vídeo está vacío.");
  if (size > MAX_BYTES)
    throw new Error("El vídeo pasa de 2 GB, el máximo de la File API.");
  const fpsPedido = values.fps === undefined ? undefined : Number(values.fps);
  if (fpsPedido !== undefined && !(fpsPedido > 0 && fpsPedido <= 24))
    throw new Error("--fps debe ser mayor que 0 y como mucho 24.");

  const env = resolve(raiz, ".env");
  if (existsSync(env)) process.loadEnvFile(env);
  clave = process.env.GEMINI_API_KEY?.trim() ?? "";
  if (!clave)
    throw new Error(
      "Falta la clave: pégala en el archivo .env, detrás de GEMINI_API_KEY=",
    );

  console.log(
    `Subiendo ${basename(ruta)} (${(size / 1024 ** 2).toFixed(1)} MB)…`,
  );
  let archivo = await subir(ruta, size, tipo);
  const nombre = archivo.name;
  try {
    console.log("Procesando el vídeo…");
    archivo = await esperarProcesado(archivo);
    const segundos = parseFloat(archivo.videoMetadata?.videoDuration) || 60;
    const fps =
      fpsPedido ??
      Math.min(
        5,
        Math.max(0.5, Math.floor((MAX_FOTOGRAMAS / segundos) * 10) / 10),
      );
    console.log(`Revisando con ${MODELO} a ${fps} fotogramas por segundo…`);
    const texto = await revisar(archivo, fps);
    const salida = resolve(values.salida ?? resolve(raiz, "revision.md"));
    const fecha = new Date().toLocaleString("es-ES");
    writeFileSync(
      salida,
      `# Revisión de ${basename(ruta)}\n\n_${fecha} · ${MODELO} · ${fps} fps analizados_\n\n${texto}\n`,
    );
    console.log(`Informe guardado en ${salida}`);
  } finally {
    // Google los borra a las 48 h; lo quitamos ya para no dejar el vídeo allí.
    await pedir(`${API}/v1beta/${nombre}`, { method: "DELETE" }).catch(() =>
      console.warn(
        "Aviso: no pude borrar el vídeo de Gemini; se borra solo en 48 h.",
      ),
    );
  }
}

main().catch((e) => {
  const causa = e.cause?.message ? ` (${e.cause.message})` : "";
  let mensaje = `${e.message}${causa}`;
  if (clave) mensaje = mensaje.replaceAll(clave, "***");
  console.error(`Error: ${mensaje}`);
  process.exitCode = 1;
});
