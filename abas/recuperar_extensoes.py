import os
import sys

# Configura o caminho para o magic.dll no Windows (subindo um diretório com '..')
if sys.platform == 'win32':
    # Define o caminho base corretamente para desenvolvimento e para o executável empacotado
    if getattr(sys, 'frozen', False):
        # Se estiver rodando como executável empacotado (ex: PyInstaller)
        base_dir = os.path.dirname(sys.executable)
    else:
        # Se estiver rodando no código fonte durante o desenvolvimento
        base_dir = os.path.dirname(os.path.dirname(__file__))
    #print(f"Caminho do magic1.dll: {os.environ.get('MAGIC')}")
    magic_dll_path = os.path.join(base_dir, "libmagic", "magic1.dll")
    os.environ['MAGIC'] = magic_dll_path
    print(f"[DEBUG] Caminho do magic1.dll: {os.environ.get('MAGIC')}")  # <--- ADICIONE AQUI

import customtkinter as ctk
from tkinter import filedialog, messagebox
import os, zipfile
from customtkinter import CTkTextbox
import threading
import magic
import filetype
import olefile

class RecuperarExtensoesFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.diretorio = ""

        # Configuração do grid principal
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Frame para os botões (lado a lado)
        botoes_frame = ctk.CTkFrame(self, fg_color="transparent")
        botoes_frame.grid(row=0, column=0, sticky="nsew", pady=(0,10))
        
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
        
        self.botao_recuperar = ctk.CTkButton(
            botoes_frame, 
            text="Recuperar Extensões", 
            command=self.recuperar_extensoes
        )
        self.botao_recuperar.grid(row=0, column=2, padx=5, sticky="nsew")
        
        self.botao_limpar = ctk.CTkButton(
            botoes_frame,
            text="Limpar Log",
            command=self.limpar_log,
            # fg_color="#D35B58",
            # hover_color="#C34C49"
        )
        self.botao_limpar.grid(row=0, column=3, padx=5, sticky="nsew")

        # Área de log (usando CTkTextbox)
        self.log_area = CTkTextbox(self)
        self.log_area.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0,10))
        self.log_area.configure(font=("Consolas", 12))

    def limpar_log(self):
        self.log_area.delete('1.0', ctk.END)

    def selecionar_pasta(self):
        pasta = filedialog.askdirectory()
        if pasta:
            self.diretorio = pasta
            mensagem = f"[📁] Pasta selecionada: {self.diretorio}\n\n"
            self.log_area.insert(ctk.END, mensagem)
            self.log_area.see(ctk.END)

    def show_progress_window(self, title="Processando", message="Aguarde..."):
        """Mostra a janela de progresso"""
        self.progress_window = ctk.CTkToplevel(self)
        self.progress_window.title(title)
        self.progress_window.geometry("350x120")
        self.progress_window.resizable(False, False)
        self.progress_window.attributes('-toolwindow', True)
        self.progress_window.protocol("WM_DELETE_WINDOW", lambda: None)
        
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
        self.progressbar.start()
        
        self.progress_window.grab_set()
        self.progress_window.focus_set()
        self.progress_window.update()

    def close_progress_window(self):
        """Fecha a janela de progresso"""
        if hasattr(self, 'progress_window') and self.progress_window:
            try:
                self.progressbar.stop()
                self.progress_window.grab_release()
                self.progress_window.destroy()
            except:
                pass
        self.update()

    def recuperar_extensoes(self):
        if not self.diretorio:
            messagebox.showwarning("Aviso", "Selecione uma pasta primeiro.")
            return

        self.show_progress_window("Recuperando extensões", "Analisando arquivos...")

        def worker():
            try:
                log = f"[📁] Pasta selecionada: {self.diretorio}\n\n"
                files_to_process = []
                
                print("\n[TESTE] Tentando carregar python-magic...")
                mime = magic.Magic(mime=True)  # Tenta criar uma instância do Magic
                print("[TESTE] python-magic carregado com sucesso!")

                # Primeiro lista todos os arquivos
                for root_dir, _, files in os.walk(self.diretorio):
                    for file in files:
                        if '.' not in file:
                            files_to_process.append((root_dir, file))
                
                # Processa cada arquivo
                for i, (root_dir, file) in enumerate(files_to_process, 1):
                    caminho = os.path.join(root_dir, file)
                    nova_ext = self.detectar_extensao_por_assinatura(caminho)
                    
                    if nova_ext:
                        novo_caminho = caminho + nova_ext
                        try:
                            os.rename(caminho, novo_caminho)
                            log += f"[✔] {file} → {os.path.basename(novo_caminho)}\n"
                        except Exception as e:
                            log += f"[✖] Falha ao renomear {file}: {e}\n"
                    else:
                        log += f"[✖] Tipo desconhecido: {file}\n"
                    
                    # Atualiza a interface periodicamente
                    if i % 5 == 0:
                        self.after(50, lambda: None)
                
                # Atualiza o log na thread principal
                self.after(0, lambda l=log: [  # Captura o valor atual de log
                    self.log_area.insert(ctk.END, l),
                    self.log_area.see(ctk.END)
                ])
                
            except Exception as e:
                print(f"[ERRO] Falha ao carregar python-magic: {str(e)}")
                #print(f"Erro durante recuperação: {e}")  # Debug no console
                self.after(0, lambda msg=str(e): self.log_area.insert(ctk.END, f"[✖] Erro durante recuperação: {msg}\n"))
                #self.after(0, lambda: self.log_area.insert(ctk.END, f"[✖] Erro durante recuperação: {str(e)}\n"))
            finally:
                self.after(0, self.close_progress_window)

        # Inicia a thread de processamento
        threading.Thread(target=worker, daemon=True).start()

    def detectar_extensao_por_assinatura(self, caminho):
        """Detecta a extensão usando múltiplas estratégias"""
        try:
            # 1. Primeiro tenta com filetype (rápido para formatos conhecidos)
            kind = filetype.guess(caminho)
            if kind is not None:
                return f".{kind.extension}"

            # 2. Usa python-magic para análise mais profunda
            mime = magic.Magic(mime=True)
            mime_type = mime.from_file(caminho)
            
            # Mapeamento de MIME types para extensões
            mime_map = {
                'application/pdf': '.pdf',
                'application/msword': '.doc',
                'application/vnd.openxmlformats-officedocument.wordprocessingml.document': '.docx',
                'application/epub+zip': '.epub',
                'application/vnd.oasis.opendocument.text': '.odt',
                'text/plain': '.txt',
                'text/html': '.html',
                'application/xml': '.xml',
                'image/jpeg': '.jpg',
                'image/png': '.png',
                'audio/mpeg': '.mp3',
                'audio/wav': '.wav',
                'application/x-mobipocket-ebook': '.mobi',
                'application/vnd.amazon.ebook': '.azw',
                'application/x-fictionbook+xml': '.fb2'
            }
            
            if mime_type in mime_map:
                return mime_map[mime_type]
            
            # 3. Análise específica para arquivos OLE (Word antigo)
            if olefile.isOleFile(caminho):
                try:
                    ole = olefile.OleFileIO(caminho)
                    if ole.exists('WordDocument'):
                        return '.doc'
                    elif ole.exists('Workbook'):
                        return '.xls'
                    elif ole.exists('PowerPoint Document'):
                        return '.ppt'
                finally:
                    ole.close()
                return '.ole'  # Fallback para OLE genérico
            
            # 4. Verificação de arquivos ZIP personalizados
            if self._is_zip_file(caminho):
                return self._detectar_tipo_zip(caminho)
            
            # 5. Análise heurística de conteúdo textual
            if self._is_text_file(caminho):
                return self._detectar_tipo_textual(caminho)

            # 6. Fallback para binários
            if not self._is_text_file(caminho) and not self._is_zip_file(caminho):
                return ".bin"

        except UnicodeDecodeError:
            return None  # Ignora arquivos não-texto sem erro

        except Exception as e:
            #print(f"[AVISO] Erro ao analisar {caminho}: {str(e)}")
            print(f"Erro ao analisar arquivo {caminho}: {str(e)}")
            return None
        return None

    def _is_zip_file(self, caminho):
        """Verifica se é um arquivo ZIP válido"""
        try:
            return zipfile.is_zipfile(caminho)
        except:
            return False

    def _detectar_tipo_zip(self, caminho):
        """Detecta tipos específicos de arquivos ZIP"""
        try:
            with zipfile.ZipFile(caminho, 'r') as zip_ref:
                # Verifica para DOCX
                if "[Content_Types].xml" in zip_ref.namelist():
                    return ".docx"
                
                # Verifica para EPUB
                if 'mimetype' in zip_ref.namelist():
                    with zip_ref.open('mimetype') as f:
                        if f.read().decode('utf-8').strip() == 'application/epub+zip':
                            return ".epub"
                
                # Verifica para ODT (OpenDocument)
                if any(name.startswith('content.xml') for name in zip_ref.namelist()):
                    return ".odt"
                
        except:
            pass
        return ".zip"

    def _is_text_file(self, caminho):
        """Verifica se o arquivo parece ser texto (mais robusto)"""
        try:
            with open(caminho, 'rb') as f:
                chunk = f.read(1024)
                if b'\x00' in chunk:  # Arquivo binário
                    return False
                try:
                    chunk.decode('utf-8')
                    return True
                except UnicodeDecodeError:
                    return False
        except:
            return False
        # """Verifica se o arquivo parece ser texto"""
        # try:
        #     with open(caminho, 'rb') as f:
        #         chunk = f.read(1024)
        #         return b'\x00' not in chunk  # Arquivos binários geralmente contêm null bytes
        # except:
        #     return False

    def _is_utf8_compatible(self, data):
        """Verifica se os dados são compatíveis com UTF-8"""
        try:
            data.decode('utf-8', errors='strict')
            return True
        except UnicodeDecodeError:
            return False

    def _detectar_tipo_textual(self, caminho):
        """Detecta tipos de arquivos textuais"""
        try:
            with open(caminho, 'r', encoding='utf-8', errors='ignore') as f:
                first_lines = [f.readline() for _ in range(5)]
                
                # Verifica documentos XML/HTML
                if any('<?xml' in line for line in first_lines):
                    return ".xml"
                if any('<html' in line.lower() for line in first_lines):
                    return ".html"
                
                # Análise de conteúdo
                content = ' '.join(first_lines).lower()
                if any(keyword in content for keyword in ['capítulo', 'sumário', 'bibliografia']):
                    return ".doc"  # Provavelmente documento
                
                # Verifica código fonte
                if any(keyword in content for keyword in ['function', 'class', 'import ', 'def ']):
                    return self._detectar_tipo_codigo(first_lines)
                
        except:
            pass
        return ".txt"
