// Prisma — avatar 2,5D: retrato ilustrado animado (WebGL, sin librerías).
// Lee /retrato/retrato.json (lo crea herramientas/prepara_retrato.py) y dibuja la imagen base con
// las capas encima (ojos cerrados, bocas, pensativa…). Todas pasan por la misma deformación suave:
// la cabeza se balancea y se inclina, y los hombros suben y bajan al respirar.
// Al hablar, la mandíbula también se deforma con la apertura de la boca, así que el movimiento es continuo
// y no solo un fundido entre imágenes.
// Puede haber varios retratos (uno por persona): el servidor dice cuál está activo y, al cambiar,
// el nuevo aparece con un fundido sobre el anterior.
// API común con el avatar 3D: window.avatar.estado(e), .nivel(0..1), .simula(si)
// Además: window.avatar.cambia(nombre), .lista(), .actual()

const caja = document.getElementById("lienzo3d");
const FPS = 60;                         // la pantalla va a 60 Hz: a 30 los balanceos lentos dan saltitos
const MALLA = 72;                       // subdivisiones de la imagen base: finas para que la mandíbula se deforme bien
const MALLA_CAPA = 16;                  // subdivisiones de las capas (ojos, bocas…)
const BOCAS = ["boca_a", "boca_e", "boca_o", "boca_i", "boca_u"];
const EXPRESION = { escucha: "sonrisa", pensando: "piensa", buscando: "piensa", error: "triste" };
const MINIMO = 1.0;                     // segundos que dura como poco una expresión (pensar suele ser muy breve)
const FUNDIDO = 700;                    // ms del fundido al cambiar de retrato

const VS = `
attribute vec2 aPos; attribute vec2 aUv;
uniform vec2 uCentro, uEscala, uCaja;           // encuadre: imagen → píxeles de la caja
uniform vec3 uCabeza; uniform float uCuello, uAng, uRespira;
uniform vec2 uMueve; uniform float uFijo;            // uFijo = 1: el decorado no se deforma
uniform vec4 uMandibula; uniform float uAbre;        // (x, labios, mentón, medio ancho) y cuánto baja
varying vec2 vUv;
void main() {
  vec2 p = aPos;
  // Mandíbula: baja lo que hay entre el labio superior y el mentón; el cuello se estira un poco
  float alto_m = uMandibula.z - uMandibula.y;
  float mx_ = 1.0 - smoothstep(0.55, 1.0, abs(p.x - uMandibula.x) / uMandibula.w);
  float my_ = smoothstep(uMandibula.y - alto_m * 0.05, uMandibula.y + alto_m * 0.35, p.y)
            * (1.0 - smoothstep(uMandibula.z, uMandibula.z + alto_m * 0.7, p.y));
  p.y += uAbre * mx_ * my_;
  float d = length(p - uCabeza.xy) / uCabeza.z;
  float alto = uCabeza.z * 0.35;
  float w = (1.0 - smoothstep(0.55, 1.0, d)) * (1.0 - smoothstep(uCuello - alto, uCuello + alto * 0.4, p.y));
  vec2 piv = vec2(uCabeza.x, uCuello);
  vec2 r = p - piv; float a = uAng * w;
  vec2 q = piv + vec2(r.x * cos(a) - r.y * sin(a), r.x * sin(a) + r.y * cos(a)) + uMueve * w;
  // respiración: sube lo que está por encima de la cintura, más cerca del cuello
  float cuerpo = clamp(1.0 - abs(p.x - uCabeza.x) / (uCabeza.z * 1.6), 0.0, 1.0);
  float sube = max(w, cuerpo * smoothstep(uCuello + uCabeza.z * 1.6, uCuello, p.y));
  q.y -= uRespira * sube;
  if (uFijo > 0.5) q = p;
  vec2 s = (q - uCentro) * uEscala + uCaja * 0.5;
  gl_Position = vec4(s.x / uCaja.x * 2.0 - 1.0, 1.0 - s.y / uCaja.y * 2.0, 0.0, 1.0);
  vUv = aUv;
}`;
const FS = `
precision mediump float;
uniform sampler2D uTex; uniform float uAlfa; varying vec2 vUv;
void main() { vec4 c = texture2D(uTex, vUv); gl_FragColor = vec4(c.rgb, c.a * uAlfa); }`;

function carga(src) {
  return new Promise((ok, mal) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => mal(new Error("No carga " + src)); i.src = src; });
}

// Un retrato: su lienzo, su bucle y su API. «para()» lo detiene y libera la GPU.
async function crea(raiz) {
  const datos = await (await fetch(raiz + "retrato.json", { cache: "no-store" })).json();
  const lienzo = document.createElement("canvas");
  const gl = lienzo.getContext("webgl", { alpha: true, premultipliedAlpha: false, antialias: false });
  if (!gl) throw new Error("Sin WebGL");
  let vivo = true;

  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o);
    if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
  const prog = gl.createProgram();
  gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS));
  gl.linkProgram(prog); gl.useProgram(prog);
  const U = n => gl.getUniformLocation(prog, n);
  const aPos = gl.getAttribLocation(prog, "aPos"), aUv = gl.getAttribLocation(prog, "aUv");
  gl.enable(gl.BLEND);   // el alfa del lienzo se queda opaco: si no, las capas dejan ver el fondo de la página
  gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);

  // Una capa = textura + malla de su rectángulo en coordenadas de la imagen base
  function capa(img, x, y, w, h, n) {
    const tex = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR],
                          [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]])
      gl.texParameteri(gl.TEXTURE_2D, k, v);
    const v = [];
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const q = [[i, j], [i + 1, j], [i, j + 1], [i, j + 1], [i + 1, j], [i + 1, j + 1]];
      for (const [a, b] of q) v.push(x + w * a / n, y + h * b / n, a / n, b / n);
    }
    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STATIC_DRAW);
    return { tex, buf, n: n * n * 6, alfa: 0, meta: 0 };
  }

  const base = capa(await carga(raiz + datos.base), 0, 0, datos.ancho, datos.alto, MALLA);
  base.alfa = 1;
  // Decorado aparte (la persona va recortada delante): no se deforma y tiene su propio encuadre
  const df = datos.fondo;
  const fondo = df ? capa(await carga(raiz + df.archivo), 0, 0, df.ancho, df.alto, 1) : null;
  if (fondo) fondo.alfa = 1;
  const centroF = df ? { ...(df.centro || { x: df.ancho / 2, y: df.alto / 2 }) } : null;
  const capas = {};
  await Promise.all(Object.entries(datos.capas || {}).map(async ([nombre, c]) => {
    try { capas[nombre] = capa(await carga(raiz + c.archivo), c.x, c.y, c.w, c.h, MALLA_CAPA); }
    catch (e) { console.warn(e.message); }
  }));
  const bocas = BOCAS.filter(b => capas[b]);
  const orden = ["sonrisa", "triste", "piensa", "ojos_derecha", "ojos_izquierda", "ojos_cerrados", ...BOCAS].filter(n => capas[n]);

  const cab = datos.cabeza, cuello = datos.cuello_y;
  const centro = datos.centro || { x: cab.x, y: cab.y + cab.r * 0.55 };
  const sustituyen = Object.keys(datos.capas || {}).filter(n => datos.capas[n].sustituye && capas[n]);
  // Mandíbula: de retrato.json («mandibula») o deducida de la ventana de la boca (como prepara_retrato.py)
  const vb = bocas.length ? datos.capas[bocas[0]] : null;
  const labiosY = vb ? vb.y + vb.h * 0.27 : cab.y + cab.r * 0.3;
  const mand = Object.assign(vb ? {
    x: vb.x + vb.w / 2, labios_y: labiosY,
    menton_y: labiosY + (cuello - labiosY) * 0.63, ancho: vb.w * 0.4,
  } : { x: cab.x, labios_y: labiosY, menton_y: labiosY + cab.r * 0.25, ancho: cab.r * 0.3 }, datos.mandibula || {});
  const bajaMax = (mand.menton_y - mand.labios_y) * (mand.baja ?? 0.12);   // px que baja con la boca abierta del todo
  let W = 1, H = 1, esc = 1, escF = 1;
  function ajusta() {
    W = caja.clientWidth; H = caja.clientHeight;
    lienzo.width = W; lienzo.height = H; gl.viewport(0, 0, W, H);
    // Cubre la caja, con la cara un poco por encima del centro, sin dejar huecos
    esc = Math.max(W / datos.ancho, H / datos.alto) * (datos.zoom || 1);
    if (df) escF = Math.max(W / df.ancho, H / df.alto) * (df.zoom || 1);
  }
  addEventListener("resize", ajusta);

  let estado = "reposo", nivelVoz = 0, simulado = false;
  // Mirada: de vez en cuando aparta la vista a un lado un momento (si hay «ojos_derecha/izquierda»)
  const miradas = ["ojos_derecha", "ojos_izquierda"].filter(n => capas[n]);
  let mirada = null, proxMirada = 3 + Math.random() * 4, finMirada = 0;
  let proxParpadeo = 2, parpadeo = -1, apertura = 0, visema = bocas[0], proxVisema = 0;
  // Postura: cada pocos segundos busca otra posición de reposo y va hacia ella despacio
  let proxPostura = 3, postura = { ang: 0, x: 0, y: 0 }, pose = { ang: 0, x: 0, y: 0 };
  const desde = {};
  let frase = 1, ang = 0, mx = 0, my = 0, acumulado = 0, ultimo = performance.now();
  const t0 = performance.now();

  // Ruido suave (valor interpolado): movimientos que no se repiten como una suma de senos
  const azar = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return (s - Math.floor(s)) * 2 - 1; };
  const ruido = (t, semilla) => {
    const f = Math.floor(t), u = t - f, k = u * u * (3 - 2 * u);
    return azar(f + semilla * 57) * (1 - k) + azar(f + 1 + semilla * 57) * k;
  };
  const suave = (t, s) => ruido(t * 0.35, s) * 0.7 + ruido(t * 0.9, s + 11) * 0.3;
  // Parpadeo: cierra en 70 ms, se queda 50 ms y abre en 110 ms
  const CIERRA = 0.07, CERRADO = 0.05, ABRE = 0.11;
  const ojos = tp => tp < 0 ? 0 : tp < CIERRA ? tp / CIERRA : tp < CIERRA + CERRADO ? 1
    : tp < CIERRA + CERRADO + ABRE ? 1 - (tp - CIERRA - CERRADO) / ABRE : 0;

  function dibuja(c) {
    if (c.alfa < 0.01) return;
    gl.bindTexture(gl.TEXTURE_2D, c.tex);
    gl.bindBuffer(gl.ARRAY_BUFFER, c.buf);
    gl.enableVertexAttribArray(aPos); gl.vertexAttribPointer(aPos, 2, gl.FLOAT, false, 16, 0);
    gl.enableVertexAttribArray(aUv); gl.vertexAttribPointer(aUv, 2, gl.FLOAT, false, 16, 8);
    gl.uniform1f(U("uAlfa"), Math.min(1, c.alfa));
    gl.drawArrays(gl.TRIANGLES, 0, c.n);
  }

  function bucle(ahora) {
    if (!vivo) return;
    requestAnimationFrame(bucle);
    acumulado += (ahora - ultimo) / 1000; ultimo = ahora;
    if (acumulado < 0.9 / FPS) return;          // margen: los fotogramas no llegan exactos
    const paso = Math.min(acumulado, 0.2); acumulado = 0;
    const t = (ahora - t0) / 1000;
    const piensa = estado === "pensando" || estado === "buscando";

    // Postura de reposo: cambia cada 4–9 s y se va hacia ella despacio
    proxPostura -= paso;
    if (proxPostura <= 0) {
      proxPostura = 4 + Math.random() * 5;
      postura = { ang: (Math.random() * 2 - 1) * 0.012, x: (Math.random() * 2 - 1) * 0.008, y: (Math.random() * 2 - 1) * 0.005 };
    }
    for (const k in pose) pose[k] += (postura[k] - pose[k]) * Math.min(1, paso * 0.8);

    // Cabeza: deriva suave + postura; al escuchar se inclina; al pensar se ladea hacia arriba;
    // al hablar asiente un poco con cada sílaba
    const habla = estado === "hablando";
    const angObj = suave(t, 1) * 0.010 + pose.ang + (estado === "escucha" ? 0.035 : 0) + (piensa ? -0.025 : 0)
      + (habla ? suave(t * 2.2, 5) * 0.006 : 0);
    ang += (angObj - ang) * Math.min(1, paso * 3);
    mx += ((suave(t, 2) * 0.006 + pose.x) * cab.r - mx) * Math.min(1, paso * 3);
    my += (((piensa ? -0.02 : 0) + suave(t, 3) * 0.003 + pose.y + apertura * 0.004) * cab.r - my) * Math.min(1, paso * 4);
    const respira = (Math.sin(t * 1.55 + suave(t * 0.2, 4) * 1.5) * 0.5 + 0.5) * cab.r * 0.012;

    // Parpadeo (no al pensar si hay imagen «piensa»)
    proxParpadeo -= paso;
    if (proxParpadeo <= 0) {
      parpadeo = 0;
      // A veces, dos seguidos
      proxParpadeo = Math.random() < 0.15 ? 0.32 : 2.5 + Math.random() * 4;
    }
    if (parpadeo >= 0) parpadeo += paso;
    if (parpadeo > CIERRA + CERRADO + ABRE) parpadeo = -1;
    if (capas.ojos_cerrados) capas.ojos_cerrados.alfa = (piensa && capas.piensa) ? 0 : ojos(parpadeo);

    // Mirada a un lado: en reposo y hablando (al escuchar te mira; al pensar ya mira arriba)
    const puedeMirar = (estado === "reposo" || estado === "hablando") && !(piensa && capas.piensa);
    if (mirada && (t > finMirada || !puedeMirar)) {
      mirada = null;
      proxMirada = 3 + Math.random() * 6;
      if (parpadeo < 0 && Math.random() < 0.4) parpadeo = 0;           // al volver, a veces parpadea
    } else if (!mirada && miradas.length && puedeMirar && (proxMirada -= paso) <= 0) {
      mirada = miradas[Math.floor(Math.random() * miradas.length)];
      finMirada = t + 0.6 + Math.random() * 1.0;
    }
    for (const n of miradas) capas[n].alfa += ((n === mirada ? 1 : 0) - capas[n].alfa) * Math.min(1, paso * 14);

    // Expresión del estado, con fundido
    for (const n of ["sonrisa", "triste", "piensa"]) if (capas[n]) {
      if (EXPRESION[estado] === n && !(n in desde)) desde[n] = t;      // empieza la expresión
      const sigue = n in desde && t - desde[n] < MINIMO;                // aunque el estado ya haya cambiado
      if (EXPRESION[estado] !== n && !sigue) delete desde[n];
      const meta = EXPRESION[estado] === n || sigue ? 1 : 0;
      // Las que cambian la postura se funden rápido (≈0,25 s): un fundido lento deja ver dos manos a la vez
      const vel = datos.capas[n].sustituye ? 9 : 3.5;
      capas[n].alfa += (meta - capas[n].alfa) * Math.min(1, paso * vel);
    }

    // Labios. Para que parezca habla y no gesticulación:
    // - ritmo de sílabas (≈4 por segundo) con pausas entre palabras, no un temblor rápido;
    // - la boca solo cambia de forma cuando está casi cerrada (abierta → cerrada → otra forma),
    //   así nunca se funden dos bocas abiertas distintas;
    // - las bocas abiertas del todo («a») salen menos que las medias («e», «o»).
    let v = 0;
    if (estado === "hablando") {
      if (simulado) {
        const silaba = Math.pow(Math.max(0, Math.sin(t * 2 * Math.PI * 4.1)), 0.8);
        const palabra = Math.sin(t * 1.9) + Math.sin(t * 0.83 + 1) > -0.7 ? 1 : 0;
        frase += (palabra - frase) * Math.min(1, paso * 8);
        v = silaba * frase * (0.55 + 0.45 * Math.sin(t * 0.9 + 2) ** 2);
      } else v = nivelVoz;
    }
    apertura += (v - apertura) * Math.min(1, paso * 14);
    if (apertura < 0.12 && bocas.length) {
      const r = Math.random();
      visema = r < 0.45 && capas.boca_e ? "boca_e" : r < 0.75 && capas.boca_o ? "boca_o" : bocas[Math.floor(Math.random() * bocas.length)];
    }
    for (const b of bocas) {
      const otraPostura = sustituyen.reduce((m, n) => Math.max(m, capas[n].alfa), 0);
      const meta = b === visema ? Math.min(1, Math.max(0, (apertura - 0.12) * 1.6)) * (1 - otraPostura) : 0;
      capas[b].alfa += (meta - capas[b].alfa) * Math.min(1, paso * 12);
    }

    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.uniform2f(U("uCentro"), centro.x, centro.y);
    gl.uniform2f(U("uEscala"), esc, esc);
    gl.uniform2f(U("uCaja"), W, H);
    gl.uniform3f(U("uCabeza"), cab.x, cab.y, cab.r);
    gl.uniform1f(U("uCuello"), cuello);
    gl.uniform1f(U("uAng"), ang);
    gl.uniform2f(U("uMueve"), mx, my);
    gl.uniform1f(U("uRespira"), respira);
    gl.uniform4f(U("uMandibula"), mand.x, mand.labios_y, mand.menton_y, mand.ancho);
    gl.uniform1f(U("uAbre"), 0);
    if (fondo) {
      gl.uniform1f(U("uFijo"), 1); gl.uniform2f(U("uCentro"), centroF.x, centroF.y); gl.uniform2f(U("uEscala"), escF, escF);
      dibuja(fondo);
      gl.uniform1f(U("uFijo"), 0); gl.uniform2f(U("uCentro"), centro.x, centro.y); gl.uniform2f(U("uEscala"), esc, esc);
    }
    gl.uniform1f(U("uAbre"), bajaMax * Math.min(1, apertura));
    // Una variante con otra postura (p. ej. «piensa» con la mano) tapa a la base solo cuando ya es opaca
    base.alfa = sustituyen.some(n => capas[n].alfa > 0.99) ? 0 : 1;
    dibuja(base);
    for (const n of orden) dibuja(capas[n]);
  }

  // El encuadre no debe dejar ver bordes vacíos: limita el centro
  const lim = () => {
    const mw = W / esc / 2, mh = H / esc / 2;
    centro.x = Math.min(Math.max(centro.x, mw), datos.ancho - mw);
    centro.y = Math.min(Math.max(centro.y, mh), datos.alto - mh);
    if (df) {
      const fw = W / escF / 2, fh = H / escF / 2;
      centroF.x = Math.min(Math.max(centroF.x, fw), df.ancho - fw);
      centroF.y = Math.min(Math.max(centroF.y, fh), df.alto - fh);
    }
  };
  addEventListener("resize", lim);
  // Todas las imágenes ya están cargadas: ahora entra en la caja (invisible hasta el fundido)
  lienzo.style.opacity = "0";
  caja.appendChild(lienzo);
  ajusta(); lim();
  requestAnimationFrame(bucle);

  return {
    lienzo,
    para() {
      vivo = false;
      removeEventListener("resize", ajusta); removeEventListener("resize", lim);
      const ext = gl.getExtension("WEBGL_lose_context"); if (ext) ext.loseContext();
      lienzo.remove();
    },
    estado(e) { estado = e; },
    nivel(x) { nivelVoz = x; simulado = false; },
    simula(si) { simulado = si; },
    info: () => ({ estado, apertura, visema, mirada, mandibula: mand, bocas, capas: Object.fromEntries(Object.entries(capas).map(([k, c]) => [k, +c.alfa.toFixed(2)])) }),
  };
}

// ---- Varios retratos ----
const raizDe = n => n ? `/retratos/${encodeURIComponent(n)}/` : "/retrato/";
let actual = null, nombreActual = null, lista = [], cola = Promise.resolve();
const ultimo = { estado: "reposo", nivel: null, simula: true };

async function pide() {
  try { return await (await fetch("/api/retratos", { cache: "no-store" })).json(); } catch (e) { return null; }
}

// Cambia en pantalla (sin avisar al servidor). Los cambios van en cola: nunca dos fundidos a la vez.
function muestra(nombre) {
  cola = cola.then(async () => {
    if (actual && nombre === nombreActual) return;
    let nuevo;
    try { nuevo = await crea(raizDe(nombre)); }
    catch (e) { console.warn("No carga el retrato", nombre, e.message); return; }
    nuevo.estado(ultimo.estado); nuevo.simula(ultimo.simula);
    if (ultimo.nivel !== null && !ultimo.simula) nuevo.nivel(ultimo.nivel);
    const viejo = actual;
    actual = nuevo; nombreActual = nombre;
    nuevo.lienzo.getBoundingClientRect();          // para que la transición arranque desde 0
    nuevo.lienzo.style.opacity = "1";
    if (viejo) await new Promise(ok => setTimeout(() => { viejo.para(); ok(); }, FUNDIDO));
  });
  return cola;
}

export async function inicia() {
  const r = await pide();
  lista = r?.lista || [];
  await muestra(r?.activo ?? null);
  if (!actual) throw new Error("Sin retrato");
  window.avatar = {
    estado(e) { ultimo.estado = e; actual.estado(e); },
    nivel(x) { ultimo.nivel = x; ultimo.simula = false; actual.nivel(x); },
    simula(si) { ultimo.simula = si; actual.simula(si); },
    // Elige otro retrato (lo guarda el servidor, así lo recuerda al reiniciar)
    async cambia(nombre) {
      const resp = await fetch("/api/retrato", { method: "POST", headers: { "Content-Type": "application/json" },
                                                 body: JSON.stringify({ nombre }) }).then(x => x.json()).catch(() => null);
      if (!resp?.ok) { console.warn("No existe el retrato", nombre, resp?.lista); return false; }
      await muestra(nombre); return true;
    },
    siguiente() {
      if (lista.length < 2) return;
      return this.cambia(lista[(lista.indexOf(nombreActual) + 1) % lista.length]);
    },
    lista: () => lista.slice(),
    actual: () => nombreActual,
    info: () => ({ retrato: nombreActual, ...actual.info() }),
  };
  window.avatar.simula(true);
  // Lo puede cambiar otra parte de Prisma (p. ej. al reconocer quién habla): mira cada 2 s
  setInterval(async () => {
    const r = await pide();
    if (!r) return;
    lista = r.lista || lista;
    if (r.activo !== nombreActual) muestra(r.activo);
    window.dispatchEvent(new CustomEvent("prisma-retratos", { detail: r }));   // la página sigue el modo
  }, 2000);
  // Doble toque sobre el retrato: el siguiente (sirve para probar en la pantalla táctil)
  caja.addEventListener("dblclick", () => window.avatar.siguiente());
  return true;
}
