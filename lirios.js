"use strict";

const canvas = document.querySelector("canvas");
const ctx = canvas.getContext("2d");
const camada = document.createElement("canvas");
const grade = camada.getContext("2d");
const abertura = document.querySelector(".inicio");
const final = document.querySelector(".final");
const estado = document.querySelector(".estado");
const reiniciar = document.querySelector("button");
const reduzido = matchMedia("(prefers-reduced-motion: reduce)");
const estrelas = Array.from({ length: 72 }, () => [Math.random(), Math.random(), Math.random()]);
const duracaoAbertura = 6.5;
const duracaoBuque = 9;
let inicio = 0;
let pontos, profundidades, imagem;
let largura, altura, passo;

function suave(valor) {
  const t = Math.max(0, Math.min(1, valor));
  return t * t * (3 - 2 * t);
}

function redimensionar() {
  largura = canvas.clientWidth;
  altura = canvas.clientHeight;
  if (canvas.width === largura && canvas.height === altura && imagem) return;
  canvas.width = largura;
  canvas.height = altura;
  passo = Math.max(3, Math.round(Math.min(largura, altura) / 160));
  camada.width = Math.ceil(largura / passo);
  camada.height = Math.ceil(altura / passo);
  imagem = grade.createImageData(camada.width, camada.height);
  profundidades = new Float32Array(camada.width * camada.height);
  ctx.imageSmoothingEnabled = false;
}

function desenharBuque(tempo, alturaBuque) {
  const fase = tempo * 0.58;
  const cos = Math.cos(fase), sin = Math.sin(fase);
  const escala = Math.min(largura / 4.95, alturaBuque / 6.7);
  const centroX = largura / 2, centroY = alturaBuque * 0.45;
  const alturaVisivel = -2.74 + 5.9 * suave(tempo / 3.35);
  const formando = tempo < 3.35;
  const brilho = suave(tempo / 0.45);
  const flutuar = Math.sin(tempo * 1.4) * 0.065;

  for (let i = 4; i > 0; i--) {
    const raio = escala * (0.58 + 0.17 * i);
    ctx.beginPath();
    ctx.ellipse(centroX, centroY + escala * 2.92, raio, raio * 0.15, 0, 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(29,${75 - i * 9},${123 - i * 13},${brilho})`;
    ctx.stroke();
  }

  imagem.data.fill(0);
  profundidades.fill(-Infinity);
  for (let offset = 0; offset < pontos.byteLength; offset += 10) {
    const indice = offset / 10;
    let x = pontos.getInt16(offset, true) / 10000;
    let y = pontos.getInt16(offset + 2, true) / 10000;
    let z = pontos.getInt16(offset + 4, true) / 10000;
    let luz = pontos.getUint8(offset + 9) / 255;
    if (formando) {
      const chegada = alturaVisivel - y + ((indice * 37) % 101) / 101 * 0.32;
      if (chegada <= 0) continue;
      const dispersao = 1 - suave(chegada / 0.66);
      const angulo = indice * 2.39996 + tempo * 2.4;
      const onda = Math.sin(angulo);
      x += 0.36 * dispersao * Math.cos(angulo);
      z += 0.36 * dispersao * onda;
      y += dispersao * (0.10 + 0.20 * onda);
      luz *= suave(chegada / 0.21) * (1 + 0.35 * dispersao);
    }
    const fundo = z * cos - x * sin;
    const perspectiva = escala * 8.5 / (8.5 - fundo);
    const coluna = Math.round((centroX + (x * cos + z * sin) * perspectiva) / passo);
    const linha = Math.round((centroY - (y + flutuar) * perspectiva) / passo);
    if (coluna < 0 || coluna >= camada.width || linha < 0 || linha >= camada.height) continue;
    const pixel = linha * camada.width + coluna;
    if (fundo <= profundidades[pixel]) continue;
    profundidades[pixel] = fundo;
    const varredura = ((y + tempo * 1.55) % 4.9 + 4.9) % 4.9;
    const distancia = (varredura - 0.4) / 0.22;
    const pulso = 0.18 * Math.exp(-distancia * distancia);
    const fator = (coluna * 7 + linha * 13) % 11 === 0 ? 0.56 : 1;
    const intensidade = brilho * fator * Math.min(1, luz * (0.79 + 0.13 * fundo + pulso));
    const cor = pixel * 4;
    imagem.data[cor] = pontos.getUint8(offset + 6) * intensidade;
    imagem.data[cor + 1] = pontos.getUint8(offset + 7) * intensidade;
    imagem.data[cor + 2] = pontos.getUint8(offset + 8) * intensidade;
    imagem.data[cor + 3] = 255;
  }
  grade.putImageData(imagem, 0, 0);
  for (let linha = 0; linha < camada.height; linha++) {
    ctx.drawImage(camada, 0, linha, camada.width, 1,
      0, linha * passo, camada.width * passo, Math.max(1, passo / 3));
  }
}

let quadroAnterior = -Infinity;
function quadro(agora) {
  requestAnimationFrame(quadro);
  if (agora - quadroAnterior < 1000 / 32) return;
  quadroAnterior = agora;
  redimensionar();
  const tempo = (agora - inicio) / 1000;
  const tempoBuque = tempo - duracaoAbertura;
  const mostrarFinal = tempoBuque >= duracaoBuque;
  abertura.hidden = tempo >= duracaoAbertura;
  final.hidden = !mostrarFinal;
  abertura.style.opacity = suave(tempo / 1.35) * suave((duracaoAbertura - tempo) / 0.85);
  ctx.clearRect(0, 0, largura, altura);
  for (const [x, y, fase] of estrelas) {
    const luz = Math.round(26 + 9 * Math.sin((reduzido.matches ? 0 : tempo) + fase * 2 * Math.PI));
    ctx.fillStyle = `rgb(${luz},${luz},${luz + 18})`;
    ctx.fillRect(x * largura, y * altura, 1, 1);
  }
  if (tempoBuque >= 0) {
    const progresso = suave((tempoBuque - duracaoBuque + 1.35) / 1.35);
    const fase = reduzido.matches ? duracaoBuque : tempoBuque;
    desenharBuque(fase, altura * (1 - 0.44 * progresso));
  }
}

async function carregar() {
  try {
    const resposta = await fetch("./pontos.bin");
    if (!resposta.ok) throw new Error(`HTTP ${resposta.status}`);
    const dados = await resposta.arrayBuffer();
    if (!dados.byteLength || dados.byteLength % 10 !== 0) throw new Error("Dados inválidos");
    pontos = new DataView(dados);
    estado.hidden = true;
    reiniciar.hidden = false;
    inicio = performance.now();
    reiniciar.addEventListener("click", () => {
      inicio = performance.now();
      trilha.currentTime = 0;
      tocarTrilha();
    });
    requestAnimationFrame(quadro);
  } catch (erro) {
    estado.textContent = "Não foi possível carregar a animação. Recarregue a página para tentar novamente.";
    console.error(erro);
  }
}

const trilha = new Audio("./trilha-piano.mp3");
const interacoes = ["touchend", "click", "keydown"];

function tocarTrilha() {
  trilha.play().then(() => {
    for (const evento of interacoes) {
      document.removeEventListener(evento, tocarTrilha);
    }
  }).catch((erro) => {
    if (erro.name !== "NotAllowedError") {
      console.error(erro);
    }
  });
}

for (const evento of interacoes) {
  document.addEventListener(evento, tocarTrilha);
}
tocarTrilha();
carregar();
