"""
Gerador de Senhas Seguras — Interface Gráfica (Tkinter)
--------------------------------------------------------
Reaproveita toda a lógica de 'gerador_senhas.py' e adiciona uma janela
simples com checkboxes, campos e botões.

Para rodar, os dois arquivos precisam estar na mesma pasta:
  gerador_senhas.py
  gerador_senhas_gui.py
"""

import tkinter as tk
from tkinter import ttk, messagebox

from gerador_senhas import (
    montar_conjunto_caracteres,
    gerar_senha,
    gerar_passphrase,
    calcular_entropia,
    calcular_entropia_passphrase,
    classificar_forca,
    copiar_para_area_de_transferencia,
    salvar_em_arquivo,
)


class GeradorSenhasGUI:
    def __init__(self, raiz):
        self.raiz = raiz
        raiz.title("Gerador de Senhas Seguras")
        raiz.resizable(False, False)

        self.senhas_geradas = []

        self._montar_layout()

    def _montar_layout(self):
        margem = {"padx": 10, "pady": 5}

        # --- Modo: senha aleatória ou passphrase ---
        self.modo = tk.StringVar(value="senha")
        quadro_modo = ttk.LabelFrame(self.raiz, text="Modo")
        quadro_modo.grid(row=0, column=0, columnspan=2, sticky="ew", **margem)
        ttk.Radiobutton(
            quadro_modo, text="Senha aleatória", variable=self.modo,
            value="senha", command=self._atualizar_estado_campos
        ).grid(row=0, column=0, padx=10, pady=5)
        ttk.Radiobutton(
            quadro_modo, text="Passphrase (palavras)", variable=self.modo,
            value="passphrase", command=self._atualizar_estado_campos
        ).grid(row=0, column=1, padx=10, pady=5)

        # --- Tamanho / número de palavras ---
        ttk.Label(self.raiz, text="Tamanho da senha:").grid(row=1, column=0, sticky="w", **margem)
        self.var_tamanho = tk.IntVar(value=16)
        self.campo_tamanho = ttk.Spinbox(self.raiz, from_=1, to=128, textvariable=self.var_tamanho, width=10)
        self.campo_tamanho.grid(row=1, column=1, sticky="w", **margem)

        ttk.Label(self.raiz, text="Nº de palavras (passphrase):").grid(row=2, column=0, sticky="w", **margem)
        self.var_palavras = tk.IntVar(value=4)
        self.campo_palavras = ttk.Spinbox(self.raiz, from_=2, to=10, textvariable=self.var_palavras, width=10)
        self.campo_palavras.grid(row=2, column=1, sticky="w", **margem)

        # --- Critérios da senha aleatória ---
        quadro_criterios = ttk.LabelFrame(self.raiz, text="Critérios (senha aleatória)")
        quadro_criterios.grid(row=3, column=0, columnspan=2, sticky="ew", **margem)

        self.var_maiusculas = tk.BooleanVar(value=True)
        self.var_minusculas = tk.BooleanVar(value=True)
        self.var_numeros = tk.BooleanVar(value=True)
        self.var_simbolos = tk.BooleanVar(value=True)
        self.var_sem_ambiguos = tk.BooleanVar(value=False)
        self.var_numero_passphrase = tk.BooleanVar(value=True)

        ttk.Checkbutton(quadro_criterios, text="Maiúsculas (A-Z)", variable=self.var_maiusculas).grid(row=0, column=0, sticky="w", padx=10)
        ttk.Checkbutton(quadro_criterios, text="Minúsculas (a-z)", variable=self.var_minusculas).grid(row=0, column=1, sticky="w", padx=10)
        ttk.Checkbutton(quadro_criterios, text="Números (0-9)", variable=self.var_numeros).grid(row=1, column=0, sticky="w", padx=10)
        ttk.Checkbutton(quadro_criterios, text="Símbolos (!@#...)", variable=self.var_simbolos).grid(row=1, column=1, sticky="w", padx=10)
        ttk.Checkbutton(quadro_criterios, text="Remover ambíguos (l,1,I,O,0)", variable=self.var_sem_ambiguos).grid(row=2, column=0, columnspan=2, sticky="w", padx=10, pady=(0, 5))
        ttk.Checkbutton(quadro_criterios, text="Incluir número no final (passphrase)", variable=self.var_numero_passphrase).grid(row=3, column=0, columnspan=2, sticky="w", padx=10, pady=(0, 5))

        # --- Quantidade ---
        ttk.Label(self.raiz, text="Quantas senhas gerar:").grid(row=4, column=0, sticky="w", **margem)
        self.var_quantidade = tk.IntVar(value=1)
        ttk.Spinbox(self.raiz, from_=1, to=50, textvariable=self.var_quantidade, width=10).grid(row=4, column=1, sticky="w", **margem)

        # --- Botão gerar ---
        ttk.Button(self.raiz, text="Gerar senha(s)", command=self._gerar).grid(
            row=5, column=0, columnspan=2, sticky="ew", padx=10, pady=10
        )

        # --- Resultado ---
        self.caixa_resultado = tk.Text(self.raiz, width=45, height=8, wrap="word")
        self.caixa_resultado.grid(row=6, column=0, columnspan=2, padx=10, pady=5)
        self.caixa_resultado.configure(state="disabled")

        self.label_forca = ttk.Label(self.raiz, text="Força estimada: —")
        self.label_forca.grid(row=7, column=0, columnspan=2, sticky="w", padx=10)

        # --- Botões finais ---
        quadro_acoes = ttk.Frame(self.raiz)
        quadro_acoes.grid(row=8, column=0, columnspan=2, pady=10)
        ttk.Button(quadro_acoes, text="Copiar última senha", command=self._copiar).grid(row=0, column=0, padx=5)
        ttk.Button(quadro_acoes, text="Salvar em arquivo", command=self._salvar).grid(row=0, column=1, padx=5)

        self._atualizar_estado_campos()

    def _atualizar_estado_campos(self):
        """Habilita/desabilita campos conforme o modo escolhido (senha ou passphrase)."""
        eh_passphrase = self.modo.get() == "passphrase"
        estado_senha = "disabled" if eh_passphrase else "normal"
        estado_passphrase = "normal" if eh_passphrase else "disabled"

        self.campo_tamanho.configure(state=estado_senha)
        self.campo_palavras.configure(state=estado_passphrase)

    def _gerar(self):
        try:
            quantidade = self.var_quantidade.get()
            self.senhas_geradas = []

            if self.modo.get() == "passphrase":
                numero_palavras = self.var_palavras.get()
                incluir_numero = self.var_numero_passphrase.get()
                for _ in range(quantidade):
                    self.senhas_geradas.append(gerar_passphrase(numero_palavras, incluir_numero))
                bits = calcular_entropia_passphrase(numero_palavras, incluir_numero)
            else:
                categorias = montar_conjunto_caracteres(
                    self.var_maiusculas.get(),
                    self.var_minusculas.get(),
                    self.var_numeros.get(),
                    self.var_simbolos.get(),
                    self.var_sem_ambiguos.get(),
                )
                if not categorias:
                    messagebox.showwarning("Atenção", "Selecione pelo menos um tipo de caractere.")
                    return

                tamanho = self.var_tamanho.get()
                for _ in range(quantidade):
                    self.senhas_geradas.append(gerar_senha(tamanho, categorias))
                bits = calcular_entropia(tamanho, categorias)

            self.caixa_resultado.configure(state="normal")
            self.caixa_resultado.delete("1.0", tk.END)
            self.caixa_resultado.insert(tk.END, "\n".join(self.senhas_geradas))
            self.caixa_resultado.configure(state="disabled")

            self.label_forca.configure(
                text=f"Força estimada: {classificar_forca(bits)} (~{bits:.1f} bits de entropia)"
            )

        except ValueError as erro:
            messagebox.showerror("Erro", str(erro))

    def _copiar(self):
        if not self.senhas_geradas:
            messagebox.showinfo("Aviso", "Gere uma senha primeiro.")
            return
        if copiar_para_area_de_transferencia(self.senhas_geradas[-1]):
            messagebox.showinfo("Copiado", "Última senha copiada para a área de transferência!")
        else:
            messagebox.showwarning(
                "Aviso", "Não foi possível copiar (instale 'pyperclip' com pip install pyperclip)."
            )

    def _salvar(self):
        if not self.senhas_geradas:
            messagebox.showinfo("Aviso", "Gere uma senha primeiro.")
            return
        caminho = salvar_em_arquivo(self.senhas_geradas)
        messagebox.showinfo("Salvo", f"Senhas salvas em: {caminho}")


def main():
    raiz = tk.Tk()
    GeradorSenhasGUI(raiz)
    raiz.mainloop()


if __name__ == "__main__":
    main()
