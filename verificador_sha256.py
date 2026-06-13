import tkinter as tk
from tkinter import filedialog, messagebox
import hashlib
import threading
import os

class HashCheckerXP:
    def __init__(self, root):
        self.root = root
        self.root.title("SHA256 Hash Checker - XP Edition")
        self.root.geometry("550x450")
        
        # Cor de fundo clássica das janelas do Windows XP (Tema Luna)
        self.xp_bg = "#ECE9D8" 
        self.root.configure(bg=self.xp_bg)
        self.root.resizable(False, False)

        self.filepath = None
        self.calculated_hash = None

        self.create_widgets()

    def create_widgets(self):
        # Estilo de fonte padrão da era XP
        fonte_titulo = ("Tahoma", 14, "bold")
        fonte_padrao = ("Tahoma", 10)
        
        # Frame Principal
        main_frame = tk.Frame(self.root, bg=self.xp_bg, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Título
        lbl_titulo = tk.Label(main_frame, text="Verificador de Integridade (SHA256)", 
                              font=fonte_titulo, bg=self.xp_bg, fg="#003399")
        lbl_titulo.pack(pady=(0, 20))

        # --- SEÇÃO DE ARQUIVO ---
        frame_arquivo = tk.LabelFrame(main_frame, text=" 1. Selecione o Arquivo ", 
                                      font=fonte_padrao, bg=self.xp_bg, padx=10, pady=10)
        frame_arquivo.pack(fill=tk.X, pady=5)

        self.btn_arquivo = tk.Button(frame_arquivo, text="Procurar Arquivo...", font=fonte_padrao, 
                                     command=self.selecionar_arquivo, width=20, relief=tk.RAISED)
        self.btn_arquivo.pack(side=tk.LEFT, padx=5)

        self.lbl_caminho = tk.Label(frame_arquivo, text="Nenhum arquivo selecionado.", 
                                    font=("Tahoma", 8), bg=self.xp_bg, fg="gray", wraplength=300)
        self.lbl_caminho.pack(side=tk.LEFT, padx=5)

        # --- SEÇÃO DE GERAÇÃO ---
        frame_gerar = tk.LabelFrame(main_frame, text=" 2. Gerar Hash do Arquivo ", 
                                    font=fonte_padrao, bg=self.xp_bg, padx=10, pady=10)
        frame_gerar.pack(fill=tk.X, pady=5)

        self.btn_gerar = tk.Button(frame_gerar, text="Gerar SHA256", font=fonte_padrao, 
                                   command=self.iniciar_geracao_hash, width=20, state=tk.DISABLED, relief=tk.RAISED)
        self.btn_gerar.pack(side=tk.LEFT, padx=5)

        self.entry_gerado = tk.Entry(frame_gerar, font=("Courier New", 10), width=40, state="readonly")
        self.entry_gerado.pack(side=tk.LEFT, padx=5)

        # --- SEÇÃO DE VALIDAÇÃO ---
        frame_validar = tk.LabelFrame(main_frame, text=" 3. Validar Hash ", 
                                      font=fonte_padrao, bg=self.xp_bg, padx=10, pady=10)
        frame_validar.pack(fill=tk.X, pady=5)

        lbl_colar = tk.Label(frame_validar, text="Cole o SHA256 do site:", font=fonte_padrao, bg=self.xp_bg)
        lbl_colar.pack(anchor=tk.W, padx=5)

        self.entry_site = tk.Entry(frame_validar, font=("Courier New", 10), width=55)
        self.entry_site.pack(padx=5, pady=5)

        self.btn_checar = tk.Button(frame_validar, text="Checar Alteração", font=fonte_padrao, 
                                    command=self.checar_hash, width=20, relief=tk.RAISED)
        self.btn_checar.pack(pady=5)

        # --- RODAPÉ E BOTÃO SAIR ---
        frame_rodape = tk.Frame(main_frame, bg=self.xp_bg)
        frame_rodape.pack(fill=tk.X, side=tk.BOTTOM, pady=(10, 0))

        lbl_autoria = tk.Label(frame_rodape, text="Desenvolvido por github oldboy465", 
                               font=("Tahoma", 8, "italic"), bg=self.xp_bg, fg="#555555")
        lbl_autoria.pack(side=tk.LEFT)

        btn_sair = tk.Button(frame_rodape, text="Sair", font=fonte_padrao, 
                             command=self.root.destroy, width=10, relief=tk.RAISED)
        btn_sair.pack(side=tk.RIGHT)

    def selecionar_arquivo(self):
        self.filepath = filedialog.askopenfilename(title="Selecione o arquivo para verificar")
        if self.filepath:
            nome_arquivo = os.path.basename(self.filepath)
            self.lbl_caminho.config(text=nome_arquivo, fg="black")
            self.btn_gerar.config(state=tk.NORMAL)
            
            # Limpa campos anteriores
            self.entry_gerado.config(state=tk.NORMAL)
            self.entry_gerado.delete(0, tk.END)
            self.entry_gerado.config(state="readonly")
            self.calculated_hash = None

    def iniciar_geracao_hash(self):
        # Desabilita botões para evitar duplo clique
        self.btn_gerar.config(state=tk.DISABLED)
        self.btn_arquivo.config(state=tk.DISABLED)
        self.btn_checar.config(state=tk.DISABLED)
        
        self.entry_gerado.config(state=tk.NORMAL)
        self.entry_gerado.delete(0, tk.END)
        self.entry_gerado.insert(0, "Calculando... Aguarde.")
        self.entry_gerado.config(state="readonly")

        # Inicia o cálculo em uma thread separada para não congelar a UI WinXP
        thread = threading.Thread(target=self.calcular_sha256)
        thread.daemon = True
        thread.start()

    def calcular_sha256(self):
        sha256_hash = hashlib.sha256()
        try:
            # Lê o arquivo em blocos de 4MB para otimizar arquivos grandes (ISOs)
            with open(self.filepath, "rb") as f:
                for byte_block in iter(lambda: f.read(4096 * 1024), b""):
                    sha256_hash.update(byte_block)
            
            self.calculated_hash = sha256_hash.hexdigest()
            
            # Atualiza a interface (deve ser thread-safe no tkinter simples)
            self.entry_gerado.config(state=tk.NORMAL)
            self.entry_gerado.delete(0, tk.END)
            self.entry_gerado.insert(0, self.calculated_hash)
            self.entry_gerado.config(state="readonly")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao ler o arquivo:\n{e}")
            self.entry_gerado.config(state=tk.NORMAL)
            self.entry_gerado.delete(0, tk.END)
            self.entry_gerado.config(state="readonly")
        finally:
            # Reabilita os botões
            self.btn_gerar.config(state=tk.NORMAL)
            self.btn_arquivo.config(state=tk.NORMAL)
            self.btn_checar.config(state=tk.NORMAL)

    def checar_hash(self):
        hash_site = self.entry_site.get().strip().lower()
        
        if not self.calculated_hash:
            messagebox.showwarning("Atenção", "Por favor, gere o SHA256 do arquivo primeiro.")
            return
            
        if not hash_site:
            messagebox.showwarning("Atenção", "Por favor, cole o SHA256 do site para comparar.")
            return

        if self.calculated_hash == hash_site:
            messagebox.showinfo("Sucesso!", "O arquivo está ÍNTEGRO e AUTÊNTICO.\n\nO Hash gerado bate perfeitamente com o do site. Não houve alteração.")
        else:
            messagebox.showerror("ALERTA DE SEGURANÇA", "O Hash NÃO BATE!\n\nO arquivo pode estar corrompido ou ter sofrido alteração maliciosa. Não o utilize!")

if __name__ == "__main__":
    root = tk.Tk()
    app = HashCheckerXP(root)
    root.mainloop()