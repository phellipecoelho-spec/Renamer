import customtkinter as ctk
from customtkinter import filedialog
from tkinter import messagebox
import os
import win32com.client
from docx2pdf import convert as convert_docx
from customtkinter import CTkTextbox, CTkScrollableFrame
import threading

EXTENSOES_RECONHECIDAS = [
    # Documentos
    'pdf', 'doc', 'docx', 'odt', 'epub', 'txt', 'html', 'xml', 'ole',
    
    # Planilhas/Apresentações (adicionadas via OLE)
    'xls', 'ppt',
    
    # Imagens
    'jpg', 'png',
    
    # Áudio
    'mp3', 'wav',
    
    # Arquivos compactados (se desejar manter)
    'zip'
]

class ConversaoFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        self.diretorio = ""
        self.eliminar_apos_converter = ctk.BooleanVar(value=False)
        
        # Configuração do grid principal (1 coluna, 3 linhas)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)  # A linha do log expande
        
        # Frame para os botões superiores (centralizado)
        botoes_frame = ctk.CTkFrame(self, fg_color="transparent")
        botoes_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 5))
        
        # Centraliza os botões no frame
        botoes_frame.grid_columnconfigure(0, weight=1)
        botoes_frame.grid_columnconfigure(5, weight=1)
        
        # Botões com espaçamento uniforme
        btn_selecionar = ctk.CTkButton(
            botoes_frame, 
            text="Selecionar Pasta", 
            command=self.selecionar_pasta
        )
        btn_selecionar.grid(row=0, column=1, padx=5, sticky="nsew")
        
        btn_converter = ctk.CTkButton(
            botoes_frame, 
            text="Converter Word para PDF", 
            command=self.converter_pasta_word_pdf
        )
        btn_converter.grid(row=0, column=2, padx=5, sticky="nsew")
        
        btn_eliminar = ctk.CTkButton(
            botoes_frame, 
            text="Eliminar sem extensão", 
            command=self.eliminar_sem_extensao_reconhecida
        )
        btn_eliminar.grid(row=0, column=3, padx=5, sticky="nsew")

        btn_limpar = ctk.CTkButton(
            botoes_frame,
            text="Limpar Log",
            command=self.limpar_log
        )
        btn_limpar.grid(row=0, column=4, padx=5, sticky="nsew")
        
        # Frame para os controles inferiores (centralizado)
        controles_frame = ctk.CTkFrame(self, fg_color="transparent")
        controles_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 5))
        
        # Centraliza os controles no frame
        controles_frame.grid_columnconfigure(0, weight=1)
        controles_frame.grid_columnconfigure(3, weight=1)
        
        # Switch para eliminar após conversão
        self.switch_eliminar = ctk.CTkSwitch(
            controles_frame,
            text="Eliminar arquivos Word após conversão",
            variable=self.eliminar_apos_converter,
            onvalue=True,
            offvalue=False
        )
        self.switch_eliminar.grid(row=0, column=2, padx=5, sticky="nsew")
        
        # Área de log expandida
        self.log_area_converter = CTkTextbox(self)
        self.log_area_converter.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))
        
        # Ajuste de fonte para melhor legibilidade
        self.log_area_converter.configure(font=("Consolas", 12))
    
    def limpar_log(self):
        self.log_area_converter.delete('1.0', ctk.END)
    
    def selecionar_pasta(self):
        pasta = filedialog.askdirectory()
        if pasta:
            self.diretorio = pasta
            mensagem_log = f"[📁] Pasta selecionada: {self.diretorio}\n\n"
            self.log_converter(mensagem_log)
    
    def selecionar_pasta(self):
        pasta = filedialog.askdirectory()
        if pasta:
            self.diretorio = pasta
            for label in getattr(self, "labels_pasta", []):
                label.configure(text=f"Pasta selecionada: {self.diretorio}")

            mensagem_log = f"[📁] Pasta selecionada: {self.diretorio}\n\n"
            for log_attr in [
                "log_area_converter",
                "log_area_extensoes",
                "log_area_arquivos",
                "log_area_pastas"
            ]:
                log_widget = getattr(self, log_attr, None)
                if log_widget:
                    log_widget.insert(ctk.END, mensagem_log)
                    log_widget.see(ctk.END)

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

    def close_progress(self):
        """Fecha a janela de progresso de forma segura"""
        if hasattr(self, 'progress_window') and self.progress_window:
            try:
                if hasattr(self, 'progressbar'):
                    self.progressbar.stop()
                self.progress_window.grab_release()
                self.progress_window.destroy()
                del self.progress_window  # Remove a referência
            except:
                pass
        self.update()

    def converter_pasta_word_pdf(self):
        if not self.diretorio:
            messagebox.showwarning("Aviso", "Selecione uma pasta primeiro.")
            return

        # Mostra a janela ANTES de iniciar o processamento
        self.show_progress("Convertendo arquivos", "Convertendo Word para PDF...")
        
        def worker():
            try:
                # Lista todos os arquivos primeiro
                all_files = []
                for raiz, _, arquivos in os.walk(self.diretorio):
                    for arquivo in arquivos:
                        if arquivo.lower().endswith(('.doc', '.docx')):
                            all_files.append(os.path.join(raiz, arquivo))
                
                # Processa cada arquivo
                for i, caminho_arquivo in enumerate(all_files, 1):
                    self.converter_para_pdf(caminho_arquivo)
                    
                    # Atualiza a interface periodicamente
                    if i % 2 == 0:  # Atualiza a cada 2 arquivos
                        self.after(50, lambda: None)
                
                # Eliminação após conversão (se habilitado)
                if self.eliminar_apos_converter.get():
                    self.eliminar_convertidos_word()
                    
            except Exception as e:
                self.after(0, lambda: self.log_converter(f"[✖] Erro: {str(e)}"))
            finally:
                # Fecha a janela na thread principal
                self.after(0, self.close_progress)
        
        # Inicia a thread de processamento
        threading.Thread(target=worker, daemon=True).start()

    def converter_para_pdf(self, caminho_arquivo):
        nome, ext = os.path.splitext(caminho_arquivo)
        ext = ext.lower()
        success = False

        try:
            if ext == ".docx":
                pdf_path = nome + ".pdf"
                if not os.path.exists(pdf_path):
                    convert_docx(caminho_arquivo, pdf_path)
                    self.log_converter(f"[✔] Convertido com sucesso: {os.path.basename(caminho_arquivo)} → {os.path.basename(pdf_path)}")
                    success = True

            elif ext == ".doc":
                if not os.path.isfile(caminho_arquivo):
                    self.log_converter(f"[✖] Arquivo .doc não encontrado: {caminho_arquivo}")
                    return

                caminho_absoluto = os.path.abspath(caminho_arquivo)
                word = None
                doc = None

                try:
                    word = win32com.client.DispatchEx("Word.Application")
                    word.Visible = False

                    try:
                        doc = word.Documents.Open(caminho_absoluto)
                    except Exception as e:
                        # Tentativa de conversão para docx
                        tentativa_docx = caminho_absoluto + "x"
                        os.rename(caminho_absoluto, tentativa_docx)
                        caminho_absoluto = tentativa_docx
                        nome += "x"
                        doc = word.Documents.Open(caminho_absoluto)

                    if not doc:
                        self.log_converter(f"[✖] Não foi possível abrir o documento: {os.path.basename(caminho_arquivo)}")
                        return

                    docx_path = nome + "_TEMP.docx"
                    pdf_path = nome + ".pdf"

                    doc.SaveAs(os.path.abspath(docx_path), FileFormat=12)
                    doc.Close()
                    doc = None  # Marca como já fechado

                    convert_docx(docx_path, pdf_path)
                    os.remove(docx_path)
                    self.log_converter(f"[✔] Convertido com sucesso: {os.path.basename(caminho_arquivo)} → {os.path.basename(pdf_path)}")
                    success = True

                except Exception as e:
                    # Ignora erros específicos do Word que não são problemas reais
                    if not any(msg in str(e) for msg in ['Quit', 'Operation aborted', 'Server execution failed']):
                        self.log_converter(f"[✖] Falha na conversão de {os.path.basename(caminho_arquivo)}: {str(e)}")
                    
                finally:
                    if doc:
                        try:
                            doc.Close()
                        except:
                            pass
                    if word:
                        try:
                            word.Quit()
                        except Exception as e:
                            # Ignora erros de fechamento do Word
                            if not any(msg in str(e) for msg in ['Operation aborted', 'Server execution failed']):
                                pass

        except Exception as e:
            # Só loga erros que não são relacionados ao fechamento normal
            if not any(msg in str(e) for msg in ['Quit', 'Operation aborted', 'Server execution failed']):
                self.log_converter(f"[✖] Erro ao processar {os.path.basename(caminho_arquivo)}: {str(e)}")
    
        # Atualiza a interface
        if hasattr(self, 'progress_window'):
            self.progress_window.update()

    def eliminar_convertidos_word(self):
        try:
            removidos = 0
            all_files = []
            
            # Lista todos os arquivos Word primeiro
            for raiz, _, arquivos in os.walk(self.diretorio):
                for arquivo in arquivos:
                    if arquivo.lower().endswith(('.doc', '.docx')):
                        all_files.append((raiz, arquivo))
            
            # Processa cada arquivo
            for i, (raiz, arquivo) in enumerate(all_files, 1):
                caminho_completo = os.path.join(raiz, arquivo)
                nome, _ = os.path.splitext(arquivo)
                pdf_path = os.path.join(raiz, nome + ".pdf")
                
                if os.path.exists(pdf_path):
                    try:
                        os.remove(caminho_completo)
                        removidos += 1
                        self.after(0, lambda: self.log_converter(f"[✔] Removido: {arquivo}"))
                    except Exception as e:
                        self.after(0, lambda: self.log_converter(f"[✖] Erro ao remover {arquivo}: {e}"))
                
                # Atualização mais frequente
                if i % 2 == 0:
                    self.after(50, lambda: None)
                    
            if removidos:
                self.after(0, lambda: self.log_converter(f"Total de arquivos removidos: {removidos}"))
                
        except Exception as e:
            self.after(0, lambda: self.log_converter(f"[✖] Erro durante remoção: {str(e)}"))

        #threading.Thread(target=worker, daemon=True).start()

    def eliminar_sem_extensao_reconhecida(self):
        if not self.diretorio:
            messagebox.showwarning("Aviso", "Selecione uma pasta primeiro.")
            return

        self.show_progress("Limpando arquivos", "Removendo arquivos não reconhecidos...")
        
        def worker():
            try:
                removidos = 0
                processed = 0  # Inicializa a variável aqui
                for raiz, _, arquivos in os.walk(self.diretorio):
                    for arquivo in arquivos:
                        if '.' not in arquivo or arquivo.split('.')[-1].lower() not in EXTENSOES_RECONHECIDAS:
                            try:
                                os.remove(os.path.join(raiz, arquivo))
                                removidos += 1
                                self.log_converter(f"[✔]Removido arquivo sem extensão reconhecida: {arquivo}")
                            except Exception as e:
                                self.log_converter(f"[✖]Erro ao remover {arquivo}: {e}")
                    
                    processed += 1
                    if processed % 10 == 0:
                        self.progress_window.update()
                        self.after(100, lambda: None)
                
                self.log_converter(f"Total de arquivos removidos: {removidos}")
                
            except Exception as e:
                self.log_converter(f"[✖] Erro durante operação: {str(e)}")
            finally:
                self.after(0, self.close_progress)

        threading.Thread(target=worker, daemon=True).start()

    def log_converter(self, mensagem):
        self.log_area_converter.insert(ctk.END, mensagem + "\n")
        self.log_area_converter.see(ctk.END)
