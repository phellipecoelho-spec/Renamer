import os
import customtkinter as ctk
from PIL import Image

class LayoutFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        # Configura caminhos das imagens
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        img_dir = os.path.join(base_dir, "img")
        
        # Layout (mantendo o mesmo grid da versão anterior)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.label = ctk.CTkLabel(self, text="Escolha o tema:", font=("Arial", 16, "bold"))
        self.label.grid(row=0, column=0, pady=(20, 30))
        
        botoes_frame = ctk.CTkFrame(self, fg_color="transparent")
        botoes_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        botoes_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        # Carrega imagens com tratamento de erro
        try:
            img_size = (100, 100)
            self.imagens = {
                'claro': ctk.CTkImage(Image.open(os.path.join(img_dir, "sol.png")), size=img_size),
                'escuro': ctk.CTkImage(Image.open(os.path.join(img_dir, "lua.png")), size=img_size),
                'sistema': ctk.CTkImage(Image.open(os.path.join(img_dir, "sys.png")), size=img_size)
            }
        except Exception as e:
            print(f"Erro ao carregar imagens: {e}")
            self.imagens = None
        
        # Cria botões
        temas = [
            ("Claro", "Light", 'claro'),
            ("Escuro", "Dark", 'escuro'),
            ("Sistema", "System", 'sistema')
        ]
        
        for col, (texto, modo, img_key) in enumerate(temas):
            img = self.imagens[img_key] if self.imagens else None
            btn = ctk.CTkButton(
                botoes_frame,
                text=texto,
                image=img,
                command=lambda m=modo: self.mudar_tema(m),
                width=160,
                height=160,
                compound="top",
                font=("Arial", 14, "bold"),
                corner_radius=10,
                fg_color="MidnightBlue"
            )
            btn.grid(row=0, column=col, padx=10, pady=10)

    def mudar_tema(self, modo):
        ctk.set_appearance_mode(modo)
        # Atualiza a interface conforme necessário
