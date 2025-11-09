import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
from customtkinter import CTkTextbox
import customtkinter as ctk
import threading

class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip_window = None
        self.widget.bind("<Enter>", self.show_tip)
        self.widget.bind("<Leave>", self.hide_tip)

    def show_tip(self, event=None):
        if self.tip_window:
            return
        x, y, _, _ = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25
        
        self.tip_window = ctk.CTkToplevel(self.widget)
        self.tip_window.wm_overrideredirect(True)
        self.tip_window.wm_geometry(f"+{x}+{y}")
        
        label = ctk.CTkLabel(self.tip_window, text=self.text, 
                           corner_radius=10, fg_color="RoyalBlue",
                           padx=10, pady=5)
        label.pack()

    def hide_tip(self, event=None):
        if self.tip_window:
            self.tip_window.destroy()
        self.tip_window = None

class RenomearArquivosFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.diretorio = ""

        # Configuração do grid principal (2 colunas)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(3, weight=1)  # Linha do log expande

        # Frame para os botões (ocupando as duas colunas)
        botoes_frame = ctk.CTkFrame(self, fg_color="transparent")
        botoes_frame.grid(row=0, column=0, columnspan=2, sticky="nsew", pady=(0, 10))
        
        # Configuração do grid para centralizar os botões
        botoes_frame.grid_columnconfigure(0, weight=1)
        botoes_frame.grid_columnconfigure(4, weight=1)
        
        # Botões principais
        self.botao_selecionar = ctk.CTkButton(
            botoes_frame, 
            text="Selecionar Pasta", 
            command=self.selecionar_pasta
        )
        self.botao_selecionar.grid(row=0, column=1, padx=5, sticky="nsew")
        
        self.botao_executar = ctk.CTkButton(
            botoes_frame, 
            text="Executar Renomeação", 
            command=self.executar_renomear_arquivos
        )
        self.botao_executar.grid(row=0, column=2, padx=5, sticky="nsew")
        
        self.botao_limpar = ctk.CTkButton(
            botoes_frame,
            text="Limpar Log",
            command=self.limpar_log,
            # fg_color="#D35B58",
            # hover_color="#C34C49"
        )
        self.botao_limpar.grid(row=0, column=3, padx=5, sticky="nsew")

        # Frame para os switches (ocupando as duas colunas)
        switches_frame = ctk.CTkFrame(self, fg_color="transparent")
        switches_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(0, 10))
        
        # Configuração do grid para centralizar os switches
        switches_frame.grid_columnconfigure(0, weight=1)
        switches_frame.grid_columnconfigure(5, weight=1)
        
        # Variáveis de controle
        self.maiusculas = ctk.BooleanVar(value=False)
        self.minusculas = ctk.BooleanVar(value=False)
        self.inserir_inicio = ctk.BooleanVar(value=False)
        self.inserir_fim = ctk.BooleanVar(value=False)

        # Switches
        ctk.CTkSwitch(
            switches_frame, 
            text="MAIÚSCULAS", 
            variable=self.maiusculas
        ).grid(row=0, column=1, padx=5, sticky="nsew")
        
        ctk.CTkSwitch(
            switches_frame, 
            text="minúsculas", 
            variable=self.minusculas
        ).grid(row=0, column=2, padx=5, sticky="nsew")
        
        ctk.CTkSwitch(
            switches_frame, 
            text="Inserir no início", 
            variable=self.inserir_inicio
        ).grid(row=0, column=3, padx=5, sticky="nsew")
        
        ctk.CTkSwitch(
            switches_frame, 
            text="Inserir no final", 
            variable=self.inserir_fim
        ).grid(row=0, column=4, padx=5, sticky="nsew")

        # Campos de entrada - Coluna 1
        entradas_col1 = ctk.CTkFrame(self, fg_color="transparent")
        entradas_col1.grid(row=2, column=0, sticky="nsew", padx=(10,5), pady=(0,10))
        
        self.entrada_eliminar = ctk.CTkEntry(entradas_col1, placeholder_text="Caracteres a eliminar")
        self.entrada_eliminar.pack(fill='x', pady=2)
        ToolTip(self.entrada_eliminar,
               "Todos os caracteres digitados aqui serão removidos dos nomes dos arquivos\n(exceto o ponto antes da extensão)")
        
        self.entrada_substituir = ctk.CTkEntry(entradas_col1, placeholder_text="Caracteres a substituir")
        self.entrada_substituir.pack(fill='x', pady=2)
        ToolTip(self.entrada_substituir,
               "Caracteres que serão substituídos (um por um)\nCorresponde à ordem do campo 'Substituir por'")
        
        self.entrada_por = ctk.CTkEntry(entradas_col1, placeholder_text="Substituir por")
        self.entrada_por.pack(fill='x', pady=2)
        ToolTip(self.entrada_por,
               "Novos caracteres para substituição\nCada caractere substituirá o correspondente no campo anterior")
        
        # Campos de entrada - Coluna 2
        entradas_col2 = ctk.CTkFrame(self, fg_color="transparent")
        entradas_col2.grid(row=2, column=1, sticky="nsew", padx=(5,10), pady=(0,10))
        
        self.entrada_espaco = ctk.CTkEntry(entradas_col2, placeholder_text="Caracteres a substituir por espaço")
        self.entrada_espaco.pack(fill='x', pady=2)
        ToolTip(self.entrada_espaco,
               "Todos os caracteres digitados aqui serão convertidos para espaços")
        
        self.entrada_inserir = ctk.CTkEntry(entradas_col2, placeholder_text="Texto a inserir no nome do arquivo")
        self.entrada_inserir.pack(fill='x', pady=2)
        ToolTip(self.entrada_inserir,
               "Texto que será adicionado ao nome\nUse os switches para definir a posição (início/fim)")
        
        self.entrada_excluir = ctk.CTkEntry(entradas_col2, placeholder_text="Texto específico a excluir do nome")
        self.entrada_excluir.pack(fill='x', pady=2)
        ToolTip(self.entrada_excluir,
               "Remove todas as ocorrências exatas deste texto nos nomes")

        # Área de log (ocupando as duas colunas)
        self.log_area = CTkTextbox(self)
        self.log_area.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=10, pady=(0, 10))
        self.log_area.configure(font=("Consolas", 12))

    def limpar_log(self):
        self.log_area.delete('1.0', ctk.END)

    def selecionar_pasta(self):
        pasta = filedialog.askdirectory()
        if pasta:
            self.diretorio = pasta
            mensagem_log = f"[📁] Pasta selecionada: {self.diretorio}\n\n"
            self.log_area.insert(ctk.END, mensagem_log)
            self.log_area.see(ctk.END)

    def update_log(self, log_text):
        """Atualiza a área de log com o texto fornecido"""
        self.log_area.insert(ctk.END, log_text)
        self.log_area.see(ctk.END)

    def executar_renomear_arquivos(self):
        if not self.diretorio:
            messagebox.showwarning("Aviso", "Selecione uma pasta primeiro.")
            return

        # Cria e configura a janela de progresso
        self.progress_window = ctk.CTkToplevel(self)
        self.progress_window.title("Renomeando Arquivos")
        self.progress_window.geometry("350x120")
        self.progress_window.resizable(False, False)
        
        # Desabilita minimizar e fechar
        self.progress_window.attributes('-toolwindow', True)
        self.progress_window.protocol("WM_DELETE_WINDOW", lambda: None)
        
        # Configura o ícone (ajuste o caminho conforme necessário)
        try:
            self.progress_window.iconbitmap('logo_min.ico')
        except:
            pass
        
        # Centraliza a janela
        self.progress_window.update_idletasks()
        width = self.progress_window.winfo_width()
        height = self.progress_window.winfo_height()
        x = (self.progress_window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.progress_window.winfo_screenheight() // 2) - (height // 2)
        self.progress_window.geometry(f"+{x}+{y}")
        
        # Adiciona widgets
        ctk.CTkLabel(self.progress_window, 
                    text="Renomeando arquivos, aguarde...",
                    font=("Arial", 12)).pack(pady=(15,5))
        
        self.progressbar = ctk.CTkProgressBar(self.progress_window, 
                                            mode="indeterminate",
                                            height=20)
        self.progressbar.pack(pady=10, padx=20, fill="x")
        self.progressbar.start()
        
        # Torna a janela modal
        self.progress_window.grab_set()
        self.progress_window.focus_set()
        self.progress_window.update()
        
        # Usa threading para manter a interface responsiva
        def worker():
            try:
                log = ""
                texto_inserir = self.entrada_inserir.get()
                cadeia_excluir = self.entrada_excluir.get().strip()
                total_files = sum([len(files) for _, _, files in os.walk(self.diretorio)])
                processed = 0

                for root_dir, _, files in os.walk(self.diretorio):
                    for file in files:
                        # Processamento do arquivo (mantém o código original)
                        nome_antigo = file
                        nome_novo = file
                        # ... (restante da lógica de renomeação)
                        if self.entrada_eliminar.get():
                            for c in self.entrada_eliminar.get():
                                if c != '.' or '.' not in os.path.splitext(nome_novo)[1]:
                                    nome_novo = nome_novo.replace(c, '')

                        for c, sub in zip(self.entrada_substituir.get(), self.entrada_por.get()):
                            nome_novo = nome_novo.replace(c, sub)

                        for c in self.entrada_espaco.get():
                            nome_novo = nome_novo.replace(c, ' ')

                        if self.maiusculas.get():
                            nome_novo = nome_novo.upper()
                        elif self.minusculas.get():
                            nome_novo = nome_novo.lower()

                        nome_base, ext = os.path.splitext(nome_novo)

                        if texto_inserir:
                            if self.inserir_inicio.get():
                                nome_base = texto_inserir + nome_base
                            if self.inserir_fim.get():
                                nome_base = nome_base + texto_inserir

                        if cadeia_excluir:
                            nome_base = nome_base.replace(cadeia_excluir, '')

                        nome_novo = nome_base + ext

                        caminho_antigo = os.path.join(root_dir, nome_antigo)
                        caminho_novo = os.path.join(root_dir, nome_novo)

                        try:
                            os.rename(caminho_antigo, caminho_novo)
                            log += f"[✔] {nome_antigo} → {nome_novo}\n"
                        except Exception as e:
                            log += f"[✖] Falha ao renomear {nome_antigo}: {e}\n"
                            
                        processed += 1
                        # Atualiza periodicamente
                        if processed % 5 == 0:
                            self.after(100, lambda: None)
                    
                # Atualiza o log na thread principal
                self.after(0, lambda: self.update_log(log))
                    
            except Exception as e:
                self.after(0, lambda: self.log_area.insert(ctk.END, f"[✖] Erro durante renomeação: {str(e)}\n"))
            finally:
                # Fecha a janela de progresso na thread principal
                self.after(0, self.close_progress_window)

        # def update_log(log_text):
        #         self.log_area.insert(ctk.END, log_text)
        #         self.log_area.see(ctk.END)

        # Inicia a thread de processamento
        threading.Thread(target=worker, daemon=True).start()

    def close_progress_window(self):
        """Fecha a janela de progresso de forma segura"""
        if hasattr(self, 'progress_window') and self.progress_window:
            try:
                self.progressbar.stop()
                self.progress_window.grab_release()
                self.progress_window.destroy()
            except:
                pass
        self.update()
