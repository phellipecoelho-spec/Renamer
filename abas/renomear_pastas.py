import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
from customtkinter import CTkTextbox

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

class RenomearPastasFrame(ctk.CTkFrame):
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
            command=self.executar_renomear_pastas
        )
        self.botao_executar.grid(row=0, column=2, padx=5, sticky="nsew")
        
        self.botao_limpar = ctk.CTkButton(
            botoes_frame,
            text="Limpar Log",
            command=self.limpar_log
        )
        self.botao_limpar.grid(row=0, column=3, padx=5, sticky="nsew")

        # Frame para os switches (ocupando as duas colunas)
        switches_frame = ctk.CTkFrame(self, fg_color="transparent")
        switches_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(0, 10))
        
        # Configuração do grid para centralizar os switches
        switches_frame.grid_columnconfigure(0, weight=1)
        switches_frame.grid_columnconfigure(7, weight=1)
        
        # Variáveis de controle
        self.renomear_pastas = ctk.BooleanVar(value=False)
        self.renomear_subpastas = ctk.BooleanVar(value=False)
        self.maiusculas = ctk.BooleanVar(value=False)
        self.minusculas = ctk.BooleanVar(value=False)
        self.inserir_inicio = ctk.BooleanVar(value=False)
        self.inserir_fim = ctk.BooleanVar(value=False)

        # Switches
        ctk.CTkSwitch(
            switches_frame, 
            text="Pastas", 
            variable=self.renomear_pastas
        ).grid(row=0, column=1, padx=5, sticky="nsew")
        
        ctk.CTkSwitch(
            switches_frame, 
            text="Subpastas", 
            variable=self.renomear_subpastas
        ).grid(row=0, column=2, padx=5, sticky="nsew")
        
        ctk.CTkSwitch(
            switches_frame, 
            text="MAIÚSCULAS", 
            variable=self.maiusculas
        ).grid(row=0, column=3, padx=5, sticky="nsew")
        
        ctk.CTkSwitch(
            switches_frame, 
            text="minúsculas", 
            variable=self.minusculas
        ).grid(row=0, column=4, padx=5, sticky="nsew")
        
        ctk.CTkSwitch(
            switches_frame, 
            text="Inserir início", 
            variable=self.inserir_inicio
        ).grid(row=0, column=5, padx=5, sticky="nsew")
        
        ctk.CTkSwitch(
            switches_frame, 
            text="Inserir fim", 
            variable=self.inserir_fim
        ).grid(row=0, column=6, padx=5, sticky="nsew")

        # Campos de entrada - Coluna 1
        entradas_col1 = ctk.CTkFrame(self, fg_color="transparent")
        entradas_col1.grid(row=2, column=0, sticky="nsew", padx=(10,5), pady=(0,10))
        
        self.entrada_eliminar = ctk.CTkEntry(entradas_col1, placeholder_text="Caracteres a eliminar")
        self.entrada_eliminar.pack(fill='x', pady=2)
        ToolTip(self.entrada_eliminar,
               "Todos os caracteres digitados aqui serão removidos dos nomes das pastas")
        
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
        
        self.entrada_excluir = ctk.CTkEntry(entradas_col2, placeholder_text="Texto a excluir do nome da pasta")
        self.entrada_excluir.pack(fill='x', pady=2)
        ToolTip(self.entrada_excluir,
               "Remove todas as ocorrências exatas deste texto nos nomes das pastas")
        
        self.entrada_inserir = ctk.CTkEntry(entradas_col2, placeholder_text="Texto a inserir")
        self.entrada_inserir.pack(fill='x', pady=2)
        ToolTip(self.entrada_inserir,
               "Texto que será adicionado ao nome\nUse os switches para definir a posição (início/fim)")

        # Área de log (ocupando as duas colunas)
        self.log_area = CTkTextbox(self)
        self.log_area.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=10, pady=(0, 10))
        self.log_area.configure(font=("Consolas", 12))

    def limpar_log(self):
        """Limpa a área de log"""
        self.log_area.delete('1.0', ctk.END)

    def selecionar_pasta(self):
        """Seleciona a pasta para renomear"""
        pasta = filedialog.askdirectory()
        if pasta:
            self.diretorio = pasta
            self.log_area.insert(ctk.END, f"[📁] Pasta selecionada: {pasta}\n\n")
            self.log_area.see(ctk.END)

    def executar_renomear_pastas(self):
        """Executa o renomeamento das pastas com todas as transformações"""
        if not self.diretorio:
            messagebox.showwarning("Aviso", "Selecione uma pasta primeiro.")
            return

        # Mostra a janela de progresso
        self.show_progress("Renomeando Pastas", "Processando pastas, aguarde...")
        
        try:
            log = ""
            success_count = 0
            error_count = 0
            skipped_count = 0
            
            # Obter todas as configurações
            cadeia_excluir = self.entrada_excluir.get().strip()
            texto_inserir = self.entrada_inserir.get().strip()
            opcoes = {
                'somente_pastas': self.renomear_pastas.get(),
                'somente_subpastas': self.renomear_subpastas.get(),
                'maiusculas': self.maiusculas.get(),
                'minusculas': self.minusculas.get(),
                'caracteres_eliminar': self.entrada_eliminar.get(),
                'caracteres_substituir': self.entrada_substituir.get(),
                'caracteres_substituto': self.entrada_por.get(),
                'caracteres_espaco': self.entrada_espaco.get(),
                'inserir_inicio': self.inserir_inicio.get(),
                'inserir_fim': self.inserir_fim.get(),
                'texto_inserir': texto_inserir
            }

            # Verificação de conflitos
            if opcoes['maiusculas'] and opcoes['minusculas']:
                messagebox.showwarning("Conflito", "Não é possível converter para MAIÚSCULAS e minúsculas simultaneamente!")
                return
            if opcoes['inserir_inicio'] and opcoes['inserir_fim']:
                messagebox.showwarning("Conflito", "Selecione apenas uma posição para inserção (início ou fim)!")
                return

            # Primeiro contamos quantas pastas serão processadas
            total_pastas = 0
            for root_dir, dirs, _ in os.walk(self.diretorio, topdown=False):
                if opcoes['somente_pastas'] and not opcoes['somente_subpastas']:
                    total_pastas += 1 if root_dir != self.diretorio else 0
                elif opcoes['somente_subpastas']:
                    total_pastas += len(dirs)
                else:
                    total_pastas += 1 if root_dir == self.diretorio else len(dirs)

            if total_pastas == 0:
                self.close_progress_window()
                messagebox.showinfo("Informação", "Nenhuma pasta encontrada para renomear com os filtros atuais.")
                return

            # Agora processamos as pastas
            processed = 0
            for root_dir, dirs, _ in os.walk(self.diretorio, topdown=False):
                # Determinar quais pastas processar
                if opcoes['somente_pastas'] and not opcoes['somente_subpastas']:
                    itens = [os.path.basename(root_dir)] if root_dir != self.diretorio else []
                elif opcoes['somente_subpastas']:
                    itens = dirs
                else:
                    itens = [os.path.basename(root_dir)] if root_dir == self.diretorio else dirs

                for nome in itens:
                    caminho_antigo = os.path.join(root_dir, nome)
                    nome_novo = nome

                    # Aplicar todas as transformações
                    if opcoes['caracteres_eliminar']:
                        nome_novo = ''.join([c for c in nome_novo if c not in opcoes['caracteres_eliminar']])

                    if opcoes['caracteres_substituir'] and opcoes['caracteres_substituto']:
                        for antigo, novo in zip(opcoes['caracteres_substituir'], opcoes['caracteres_substituto']):
                            nome_novo = nome_novo.replace(antigo, novo)

                    if opcoes['caracteres_espaco']:
                        for c in opcoes['caracteres_espaco']:
                            nome_novo = nome_novo.replace(c, ' ')

                    if cadeia_excluir:
                        nome_novo = nome_novo.replace(cadeia_excluir, '').strip()

                    # Conversão de caixa
                    if opcoes['maiusculas']:
                        nome_novo = nome_novo.upper()
                    elif opcoes['minusculas']:
                        nome_novo = nome_novo.lower()

                    # Inserção de texto
                    if opcoes['texto_inserir']:
                        if opcoes['inserir_inicio']:
                            nome_novo = f"{opcoes['texto_inserir']}{nome_novo}"
                        elif opcoes['inserir_fim']:
                            nome_novo = f"{nome_novo}{opcoes['texto_inserir']}"

                    # Verificar se houve mudança
                    if nome_novo and nome_novo != nome:
                        caminho_novo = os.path.join(root_dir, nome_novo)
                        
                        try:
                            # Atualiza a barra de progresso
                            processed += 1
                            progress = processed / total_pastas
                            self.progressbar.set(progress)
                            self.progress_window.update()
                            
                            # Caso especial para apenas mudança de caixa
                            if caminho_novo.lower() == caminho_antigo.lower() and caminho_novo != caminho_antigo:
                                temp_path = caminho_antigo + "_temp"
                                os.rename(caminho_antigo, temp_path)
                                os.rename(temp_path, caminho_novo)
                                log += f"[✔] {nome} → {nome_novo}\n"
                                success_count += 1
                            elif not os.path.exists(caminho_novo):
                                os.rename(caminho_antigo, caminho_novo)
                                log += f"[✔] {nome} → {nome_novo}\n"
                                success_count += 1
                            else:
                                log += f"[⚠] Já existe: {nome_novo} (ignorado)\n"
                                skipped_count += 1
                        except Exception as e:
                            log += f"[✖] Erro em {nome}: {str(e)}\n"
                            error_count += 1

            # Mensagem de resumo
            if success_count == 0 and error_count == 0:
                log += "ℹ Nenhuma pasta foi renomeada (nenhuma transformação aplicada ou pastas já estão com os nomes desejados)\n"
            else:
                log += f"\n✅ Resumo: {success_count} pastas renomeadas | {error_count} erros | {skipped_count} ignoradas\n"

            self.log_area.insert(ctk.END, log)
            self.log_area.see(ctk.END)

        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro durante o processamento: {str(e)}")
        finally:
            self.close_progress_window()

    def show_progress(self, title="Processando", message="Executando alterações, aguarde..."):
        """Cria e mostra a janela de progresso"""
        self.progress_window = ctk.CTkToplevel(self)
        self.progress_window.title(title)
        self.progress_window.geometry("350x120")
        self.progress_window.resizable(False, False)
        
        # Desabilita fechar/minimizar
        self.progress_window.attributes('-toolwindow', True)
        self.progress_window.protocol("WM_DELETE_WINDOW", lambda: None)
        
        # Configura ícone
        try:
            self.progress_window.iconbitmap('logo_min.ico')
        except:
            pass
        
        # Centraliza
        self.progress_window.update_idletasks()
        width = self.progress_window.winfo_width()
        height = self.progress_window.winfo_height()
        x = (self.progress_window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.progress_window.winfo_screenheight() // 2) - (height // 2)
        self.progress_window.geometry(f"+{x}+{y}")
        
        # Widgets
        ctk.CTkLabel(self.progress_window, 
                    text=message,
                    font=("Arial", 12)).pack(pady=(15,5))
        
        self.progressbar = ctk.CTkProgressBar(self.progress_window, 
                                            mode="indeterminate",
                                            height=20)
        self.progressbar.pack(pady=10, padx=20, fill="x")

        # Torna modal e foca
        self.progress_window.grab_set()
        self.progress_window.focus_set()
        
        # Inicia animação e força exibição
        self.progressbar.start()
        self.progress_window.update()
        self.update()
        # self.progressbar.set(0)
        
        # # Torna modal e foca
        # self.progress_window.grab_set()
        # self.progress_window.focus_set()
        # self.progress_window.update()

    def close_progress_window(self):
        """Fecha a janela de progresso"""
        if hasattr(self, 'progress_window') and self.progress_window:
            try:
                self.progress_window.grab_release()
                self.progress_window.destroy()
            except:
                pass
        self.update()
