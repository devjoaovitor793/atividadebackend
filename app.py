import customtkinter as ctk
from tkinter import *
import sqlite3
import re   # para validar email


class BackEnd():
    # -------- BANCO DE DADOS ----------
    def conecta_db(self):
        self.conn = sqlite3.connect("Sistema_cadastros.db")
        self.cursor = self.conn.cursor()

    def desconecta_db(self):
        self.conn.close()

    def cria_tabela(self):
        self.conecta_db()
        self.cursor.execute(""" 
            CREATE TABLE IF NOT EXISTS Usuarios(
                Id INTEGER PRIMARY KEY AUTOINCREMENT,
                Username TEXT NOT NULL UNIQUE,
                Email TEXT NOT NULL UNIQUE,
                Senha TEXT NOT NULL
            );
        """)
        self.conn.commit()
        self.desconecta_db()


class App(ctk.CTk, BackEnd):
    def __init__(self):
        super().__init__()
        self.configuracoes_da_janela_inicial()
        self.cria_tabela()
        self.tela_de_login()

    def configuracoes_da_janela_inicial(self):
        self.geometry("700x400")
        self.title("Sistema de Login")
        self.resizable(False, False)

    def limpar_telas(self):
        for frame in ["frame_login", "frame_cadastro"]:
            try:
                getattr(self, frame).place_forget()
            except:
                pass

    # ---------------------------------------------------------------------
    #                               LOGIN
    # ---------------------------------------------------------------------
    def tela_de_login(self):
        self.limpar_telas()

        self.frame_login = ctk.CTkFrame(self, width=350, height=380)
        self.frame_login.place(x=175, y=10)

        ctk.CTkLabel(self.frame_login, text="Faça seu login", font=("Arial", 18)).grid(row=0, column=0, pady=10)

        self.username_login_entry = ctk.CTkEntry(self.frame_login, width=300, placeholder_text="Nome de usuário")
        self.username_login_entry.grid(row=1, column=0, pady=10)

        self.senha_login_entry = ctk.CTkEntry(self.frame_login, width=300, placeholder_text="Senha", show="*")
        self.senha_login_entry.grid(row=2, column=0, pady=10)

        # Mostrar senha
        self.ver_senha_login = ctk.CTkCheckBox(self.frame_login, text="Mostrar senha", command=self.toggle_senha_login)
        self.ver_senha_login.grid(row=3, column=0, pady=10)

        ctk.CTkButton(self.frame_login, width=300, text="Entrar",
                      command=self.autenticar_usuario).grid(row=4, column=0, pady=10)

        ctk.CTkLabel(self.frame_login, text="Ainda não tem conta?").grid(row=5, column=0, pady=10)

        ctk.CTkButton(self.frame_login, width=300, text="Criar conta",
                      command=self.tela_de_cadastro).grid(row=6, column=0, pady=10)

    def toggle_senha_login(self):
        if self.ver_senha_login.get() == 1:
            self.senha_login_entry.configure(show="")
        else:
            self.senha_login_entry.configure(show="*")

    # ---------------- LOGIN NO BANCO ----------------
    def autenticar_usuario(self):
        username = self.username_login_entry.get()
        senha = self.senha_login_entry.get()

        self.conecta_db()
        self.cursor.execute("""
            SELECT * FROM Usuarios WHERE Username=? AND Senha=?
        """, (username, senha))
        user = self.cursor.fetchone()
        self.desconecta_db()

        if user:
            print("✔ Login realizado com sucesso!")
        else:
            print("❌ Usuário ou senha incorretos!")

    # ---------------------------------------------------------------------
    #                               CADASTRO
    # ---------------------------------------------------------------------
    def tela_de_cadastro(self):
        self.limpar_telas()

        self.frame_cadastro = ctk.CTkFrame(self, width=350, height=380)
        self.frame_cadastro.place(x=175, y=10)

        ctk.CTkLabel(self.frame_cadastro, text="Criar conta", font=("Arial", 18)).grid(row=0, column=0, pady=10)

        self.username_cadastro_entry = ctk.CTkEntry(self.frame_cadastro, width=300, placeholder_text="Nome de usuário")
        self.username_cadastro_entry.grid(row=1, column=0, pady=10)

        self.email_cadastro_entry = ctk.CTkEntry(self.frame_cadastro, width=300, placeholder_text="E-mail")
        self.email_cadastro_entry.grid(row=2, column=0, pady=10)

        self.senha_cadastro_entry = ctk.CTkEntry(self.frame_cadastro, width=300, placeholder_text="Senha", show="*")
        self.senha_cadastro_entry.grid(row=3, column=0, pady=10)

        self.confirma_senha_entry = ctk.CTkEntry(self.frame_cadastro, width=300, placeholder_text="Confirmar senha", show="*")
        self.confirma_senha_entry.grid(row=4, column=0, pady=10)

        # Mostrar senha
        self.ver_senha_cadastro = ctk.CTkCheckBox(self.frame_cadastro, text="Mostrar senha",
                                                  command=self.toggle_senha_cadastro)
        self.ver_senha_cadastro.grid(row=5, column=0, pady=10)

        # Botão cadastrar
        ctk.CTkButton(self.frame_cadastro, width=300, text="Cadastrar",
                      command=self.cadastrar_usuario).grid(row=6, column=0, pady=10)

        # Voltar
        ctk.CTkButton(self.frame_cadastro, width=300, text="Voltar",
                      command=self.tela_de_login).grid(row=7, column=0, pady=10)

    def toggle_senha_cadastro(self):
        show_char = "" if self.ver_senha_cadastro.get() == 1 else "*"
        self.senha_cadastro_entry.configure(show=show_char)
        self.confirma_senha_entry.configure(show=show_char)

    # ---------------- VALIDAÇÕES ----------------

    def validar_email(self, email):
        padrao = r"[^@]+@[^@]+\.[^@]+"
        return re.match(padrao, email)

    # ---------------- CADASTRAR NO BANCO ----------------
    def cadastrar_usuario(self):
        nome = self.username_cadastro_entry.get()
        email = self.email_cadastro_entry.get()
        senha = self.senha_cadastro_entry.get()
        confirma = self.confirma_senha_entry.get()

        # --------- VALIDAÇÕES ---------
        if not self.validar_email(email):
            print("❌ E-mail inválido!")
            return

        if senha != confirma:
            print("❌ As senhas não coincidem!")
            return

        self.conecta_db()

        # Verificar se o usuário existe
        self.cursor.execute("SELECT * FROM Usuarios WHERE Username=?", (nome,))
        if self.cursor.fetchone():
            print("❌ Nome de usuário já cadastrado!")
            self.desconecta_db()
            return

        # Verificar email existente
        self.cursor.execute("SELECT * FROM Usuarios WHERE Email=?", (email,))
        if self.cursor.fetchone():
            print("❌ Este e-mail já está em uso!")
            self.desconecta_db()
            return

        # Inserir novo usuário
        self.cursor.execute("""
            INSERT INTO Usuarios (Username, Email, Senha)
            VALUES (?, ?, ?)
        """, (nome, email, senha))
        self.conn.commit()
        self.desconecta_db()

        print("✔ Usuário cadastrado com sucesso!")

        self.tela_de_login()



# ---------------------------------------------------------------------
#                               APP
# ---------------------------------------------------------------------

if __name__ == "__main__":
    app = App()
    app.mainloop()



