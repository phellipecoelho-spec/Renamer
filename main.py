#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Nome do Projeto: Projeto Renamer

Descrição:
    Projeto pensado para facilitar e agilizar a reomeação de pastas e arquivos em lotes.

Desenvolvedor:
    Nome: Felipe Coelho
    E-mail: coelhologica@gmail.com
    GitHub: [https://github.com/seu-usuario] (opcional)

Versão: 1.0.0
Data de Criação: 20/06/2025
Última Modificação: 25/06/2025

Licença: 
    [Tipo de Licença - MIT, GPL, Apache, etc.] (opcional)
    [Texto completo ou referência à licença] (opcional)

Dependências:
    - Python 3.x
    - Aplicativo Word do Mircrosoft Office 

Exemplo de Uso:
    Precisa converter multiplos arquivos .doc ou .docx para pdf para facilitar a orgaização da sua biblioteca 
    digital?
    1) Comece pela aba Conversão e Limpeza.
        - Clique no botão selecionar pasta para escolher o diretório aonde se encontram seus arquivos. Você
        Observará que o caminho da pasta selecionada aparece no log.
        - Clique no botão Converter Word para PDF e aguarde a mágica acontecer. Você pode optar por eliminar os
        arquivos .doc ou .docx após a conversão selecionando o  botão Eliminar arquivos Word após a conversão.

    Para o uso das demais abas e funcionalidades, tudo segue o mesmo princípio. Selecione uma pasta no seu diretório
    local, escolha a ação que deverá ser realizada de acordo com as entradas e clique nos botões de ação para aplicar.

Notas:
    [Quaisquer observações adicionais]
"""

__author__ = "[Seu Nome] <seu-email@dominio.com>"
__version__ = "1.0.0"
__copyright__ = "Copyright (c) [AAAA] [Seu Nome]"
__license__ = "[Tipo de Licença]"


# main.py

import customtkinter as ctk
from abas.conversao import ConversaoFrame
from abas.renomear_pastas import RenomearPastasFrame
from abas.renomear_arquivos import RenomearArquivosFrame
from abas.recuperar_extensoes import RecuperarExtensoesFrame
from abas.layout import LayoutFrame

class RenomeadorApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Renamer")
        self.geometry("1000x750")
        self.resizable(True, False)

        # Ícone opcional
        self.iconbitmap("renamer_icon.ico")

        # Configurar a fonte para os botões das abas
        tab_font = ctk.CTkFont(size=16, weight="bold")  # Ajuste o tamanho conforme necessário

        # Notebook
        self.notebook = ctk.CTkTabview(self, width=980, height=700)
        self.notebook.pack(pady=10, padx=10, expand=True, fill="both")

        # Abas
        aba_conversao = self.notebook.add("Conversão e Limpeza")
        aba_renomear_pastas = self.notebook.add("Renomear Pastas")
        aba_renomear_arquivos = self.notebook.add("Renomear Arquivos")
        aba_recuperar_ext = self.notebook.add("Recuperar Extensões")
        aba_layout = self.notebook.add("Layout")

        # Frames dentro das abas
        ConversaoFrame(master=aba_conversao).pack(expand=True, fill="both")
        RenomearPastasFrame(master=aba_renomear_pastas).pack(expand=True, fill="both")
        RenomearArquivosFrame(master=aba_renomear_arquivos).pack(expand=True, fill="both")
        RecuperarExtensoesFrame(master=aba_recuperar_ext).pack(expand=True, fill="both")
        LayoutFrame(master=aba_layout).pack(expand=True, fill="both")


if __name__ == '__main__':
    ctk.set_appearance_mode("System")  # ou 'Dark' ou 'Light'
    ctk.set_default_color_theme("blue")  # pode ser 'dark-blue', 'green' ou outros
    app = RenomeadorApp()
    app.mainloop()
