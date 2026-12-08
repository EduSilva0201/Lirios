# -*- coding: utf-8 -*-
"""Buquê holográfico de lírios. Execute com: python lirios.py"""

import math
import random
import time
import tkinter as tk
from tkinter import font


FUNDO = "#050711"
FRASE = "Nunca se esqueça da pessoa especial e amada que você é"
ABERTURA = 6.5
DURACAO_HOLOGRAMA = 15.0
DEDICATORIA = (
    "Que nunca lhe faltem motivos para florescer, nem olhos capazes de enxergar "
    "a beleza que existe em você. Afinal, algumas pessoas são como flores raras: "
    "não precisam de uma primavera para tornar o mundo mais bonito"
)


def suave(valor):
    valor = min(1.0, max(0.0, valor))
    return valor * valor * (3 - 2 * valor)


def buque():
    """Gera a superfície das flores e do vaso como uma nuvem de pontos."""
    pontos = []
    rng = random.Random(29)

    def ponto(x, y, z, cor, luz=1.0):
        pontos.append((x, y, z, cor, luz))

    for linha in range(37):
        t = linha / 36
        y = -2.73 + 1.47 * t
        raio = 0.61 + 0.21 * math.sin(math.pi * t) - 0.19 * t
        raio += 0.10 * math.exp(-((t - 0.97) / 0.06) ** 2)
        for coluna in range(76):
            a = math.tau * (coluna + 0.5 * (linha % 2)) / 76
            luz = 0.66 + 0.18 * math.cos(a * 12) + 0.16 * math.cos(a - 0.8)
            ponto(raio * math.cos(a), y, raio * math.sin(a), (95, 172, 255), luz)

    flores = [
        (-1.17, 0.62, 0.51, -0.65, 0.48, 0.72, (255, 156, 224)),
        (0.10, 1.58, 0.00, 0.12, 0.62, 0.79, (237, 222, 255)),
        (1.19, 0.70, 0.50, 0.62, 0.45, 0.77, (255, 179, 225)),
        (-0.13, 0.23, 1.03, -0.04, 0.31, 0.98, (242, 225, 255)),
        (-0.79, 1.12, -0.77, -0.52, 0.57, -0.63, (249, 184, 238)),
        (0.69, 1.27, -0.80, 0.56, 0.52, -0.70, (226, 220, 255)),
    ]
    for cx, cy, cz, nx, ny, nz, cor in flores:
        norma = math.sqrt(nx * nx + ny * ny + nz * nz)
        nx, ny, nz = nx / norma, ny / norma, nz / norma
        horizontal = math.hypot(nx, nz)
        ux, uz = nz / horizontal, -nx / horizontal
        vx, vy, vz = ny * uz, nz * ux - nx * uz, -ny * ux

        def flor(u, v, w, tom, luz=1.0):
            ponto(cx + u * ux + v * vx + w * nx,
                  cy + v * vy + w * ny,
                  cz + u * uz + v * vz + w * nz, tom, luz)

        for i in range(81):
            t = i / 80
            for lado in (-1, 1):
                ponto(cx * t ** 1.22 + lado * 0.014, -1.4 + (cy + 1.4) * t,
                      cz * t ** 1.18, (107, 238, 165), 0.68)

        for altura, lado in ((0.29, 1), (0.56, -1)):
            giro = math.atan2(cz, cx) + lado * 0.75
            for i in range(22):
                t = i / 21
                largura = 0.135 * math.sin(math.pi * t) ** 0.8
                for j in range(-3, 4):
                    margem = j * largura / 3
                    ponto(cx * altura ** 1.22 + 0.81 * t * math.cos(giro) - margem * math.sin(giro),
                          -1.4 + (cy + 1.4) * altura + 0.48 * t + 0.08 * math.sin(math.pi * t),
                          cz * altura ** 1.18 + 0.81 * t * math.sin(giro) + margem * math.cos(giro),
                          (91, 237, 157), 0.55 + 0.32 * (1 - abs(j) / 3))

        giro = rng.uniform(0, math.tau)
        for petala in range(6):
            a = giro + petala * math.tau / 6
            ca, sa = math.cos(a), math.sin(a)
            tamanho = rng.uniform(0.88, 1.07)
            for i in range(1, 30):
                t = i / 29
                raio = 0.05 + tamanho * 0.86 * t
                largura = 0.27 * math.sin(math.pi * t) ** 0.82
                for j in range(-5, 6):
                    borda = j / 5
                    s = largura * borda
                    curva = 0.49 * math.sin(2.15 * t) - 0.55 * t ** 3
                    curva += 0.14 * borda ** 2 * math.sin(math.pi * t)
                    luz = 0.63 + 0.25 * t + 0.12 * max(0, 1 - abs(borda) * 3)
                    flor(raio * ca - s * sa, raio * sa + s * ca, curva, cor, luz)
            for i in range(17):
                t = i / 16
                flor(0.26 * t * ca, 0.26 * t * sa, 0.61 * t,
                     (251, 234, 142), 0.88)
            for i in range(8):
                k = math.tau * i / 8
                flor(0.26 * ca + 0.048 * math.cos(k), 0.26 * sa + 0.048 * math.sin(k),
                     0.61, (255, 173, 72))
        for i in range(23):
            t = i / 22
            flor(0.02 * t, 0, t * 0.76, (187, 255, 160))
    return pontos


class Animacao:
    def __init__(self, janela):
        self.janela = janela
        janela.title("Lírios")
        janela.geometry("560x760")
        janela.minsize(320, 390)
        self.tela = tk.Canvas(janela, bg=FUNDO, highlightthickness=0)
        self.tela.pack(fill="both", expand=True)
        self.fonte = font.Font(family="Georgia", size=-29)
        self.pontos = buque()
        rng = random.Random(12)
        self.estrelas = [(rng.random(), rng.random(), rng.random()) for _ in range(78)]
        self.inicio = time.monotonic()
        janela.bind("<Escape>", lambda _: janela.destroy())
        janela.bind("<space>", self.reiniciar)
        self.quadro()

    def reiniciar(self, _):
        self.inicio = time.monotonic()

    def abertura(self, tempo, largura, altura):
        opacidade = suave(tempo / 1.35) * suave((ABERTURA - tempo) / 0.85)
        tamanho = max(20, min(35, largura // 17))
        self.texto_holografico(FRASE, largura, altura * 0.47, tamanho, opacidade)

    def encerramento(self, largura, altura, altura_buque):
        tamanho = max(13, min(23, largura // 23, altura // 29))
        centro_y = (altura_buque + altura) / 2
        self.texto_holografico(DEDICATORIA + "\n\n-Dudu", largura, centro_y, tamanho)

    def texto_holografico(self, mensagem, largura, centro_y, tamanho, opacidade=1.0):
        self.fonte.configure(size=-tamanho, weight="bold")
        tom = tuple(round(base + (alvo - base) * opacidade)
                    for base, alvo in zip((5, 7, 17), (198, 220, 255)))
        texto = self.tela.create_text(largura / 2, centro_y,
                                     text=mensagem,
                                     width=int(largura * 0.87), justify="center",
                                     font=self.fonte, fill="#%02x%02x%02x" % tom)
        esquerda, topo, direita, base = self.tela.bbox(texto)
        for y in range(topo + 3, base, 5):
            self.tela.create_line(esquerda, y, direita, y, fill=FUNDO)

    def holograma(self, tempo, largura, altura):
        fase = tempo * 0.58
        ca, sa = math.cos(fase), math.sin(fase)
        escala = min(largura / 4.95, altura / 6.7)
        centro_x, centro_y = largura / 2, altura * 0.45
        flutuar = math.sin(tempo * 1.4) * 0.065
        passo_x, passo_y = max(3, round(escala / 32)), max(3, round(escala / 29))
        fim_formacao = 3.35
        revelacao = -2.74 + 5.9 * suave(tempo / fim_formacao)
        brilho = suave(tempo / 0.45)
        grade = {}
        for indice, (x, y, z, cor, luz) in enumerate(self.pontos):
            if tempo < fim_formacao:
                chegada = revelacao - y + ((indice * 37) % 101) / 101 * 0.32
                if chegada <= 0:
                    continue
                montagem = suave(chegada / 0.66)
                dispersao = 1 - montagem
                angulo = indice * 2.39996 + tempo * 2.4
                x += 0.36 * dispersao * math.cos(angulo)
                z += 0.36 * dispersao * math.sin(angulo)
                y += dispersao * (0.10 + 0.20 * math.sin(angulo))
                luz *= suave(chegada / 0.21) * (1 + 0.35 * dispersao)
            x_girado, profundidade = x * ca + z * sa, z * ca - x * sa
            perspectiva = escala * 8.5 / (8.5 - profundidade)
            coluna = round((centro_x + x_girado * perspectiva) / passo_x)
            linha = round((centro_y - (y + flutuar) * perspectiva) / passo_y)
            celula = coluna, linha
            anterior = grade.get(celula)
            if anterior is None or profundidade > anterior[0]:
                grade[celula] = profundidade, y, cor, luz

        base_y = centro_y + escala * 2.92
        for i in range(4, 0, -1):
            raio = escala * (0.58 + 0.17 * i)
            cor = (round(29 * brilho), round((75 - i * 9) * brilho),
                   round((123 - i * 13) * brilho))
            self.tela.create_oval(centro_x - raio, base_y - raio * 0.15,
                                  centro_x + raio, base_y + raio * 0.15,
                                  outline="#%02x%02x%02x" % cor)

        for (coluna, linha), (z, y, cor, luz) in grade.items():
            varredura = (y + tempo * 1.55) % 4.9
            pulso = 0.18 * math.exp(-((varredura - 0.4) / 0.22) ** 2)
            intensidade = brilho * min(1, luz * (0.79 + 0.13 * z) + pulso * luz)
            if (coluna * 7 + linha * 13) % 11 == 0:
                intensidade *= 0.56
            tom = tuple(round(max(0, canal * intensidade)) for canal in cor)
            x, sy = coluna * passo_x, linha * passo_y
            self.tela.create_line(x, sy, x + passo_x - 1, sy,
                                  fill="#%02x%02x%02x" % tom, width=1)

    def quadro(self):
        tempo = time.monotonic() - self.inicio
        largura, altura = self.tela.winfo_width(), self.tela.winfo_height()
        self.tela.delete("all")
        for x, y, fase in self.estrelas:
            luz = round(18 + 24 * (0.5 + 0.5 * math.sin(tempo * 0.9 + fase * math.tau)))
            sx, sy = x * largura, y * altura
            self.tela.create_line(sx, sy, sx + 1, sy, fill="#%02x%02x%02x" % (luz, luz, luz + 18))
        if tempo < ABERTURA:
            self.abertura(tempo, largura, altura)
        else:
            tempo_buque = tempo - ABERTURA
            transicao = suave((tempo_buque - DURACAO_HOLOGRAMA + 1.35) / 1.35)
            altura_buque = altura * (1 - 0.44 * transicao)
            self.holograma(tempo_buque, largura, altura_buque)
            if tempo_buque >= DURACAO_HOLOGRAMA:
                self.encerramento(largura, altura, altura_buque)
        self.janela.after(25, self.quadro)


if __name__ == "__main__":
    janela = tk.Tk()
    Animacao(janela)
    janela.mainloop()

