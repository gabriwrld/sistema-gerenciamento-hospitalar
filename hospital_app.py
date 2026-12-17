
# ============================ PARTE 1 - CONEXAO ============================
import psycopg2


def conectar(host="localhost", port="5432", database="hospital",
             user="usuario_admin", password="123"):
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            database=database,
            user=user,
            password=password
        )
        print("Conectado com sucesso!")
        return conn
    except Exception as e:
        print(f"Erro: {e}")
        raise


class Banco:
    def __init__(self):
        self.conn = None

    def conectar(self, host, porta, banco, usuario, senha):
        self.conn = conectar(host, porta, banco, usuario, senha)

    def consultar(self, sql, params=None):
        try:
            with self.conn.cursor() as cur:
                cur.execute(sql, params)
                colunas = [d[0] for d in cur.description]
                linhas = cur.fetchall()
            self.conn.commit()
            return colunas, linhas
        except Exception:
            self.conn.rollback()
            raise

    def executar(self, comandos):
        try:
            with self.conn.cursor() as cur:
                for sql, params in comandos:
                    cur.execute(sql, params)
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise

    def executar_livre(self, sql):
        try:
            with self.conn.cursor() as cur:
                cur.execute(sql)  
                if cur.description:
                    colunas = [d[0] for d in cur.description]
                    linhas = cur.fetchall()
                    msg = f"{len(linhas)} linha(s) retornada(s)."
                else:
                    colunas, linhas = [], []
                    msg = f"Comando executado com sucesso ({cur.statusmessage})."
            self.conn.commit()
            return colunas, linhas, msg
        except Exception:
            self.conn.rollback()
            raise

    def fechar(self):
        if self.conn:
            self.conn.close()


# ======================= PARTE 2 - INTERFACE GRAFICA =======================

HOST, PORTA, BANCO = "localhost", "5432", "hospital"
PERFIS = {
    "Administrador (usuario_admin)": ("usuario_admin", "123"),
    "Somente leitura (usuario_leitura)": ("usuario_leitura", "321"),
}

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from decimal import Decimal, InvalidOperation

# ----------------------------------------------------------------------------
# Consultas prontas da aba "Relatórios" (as 8 consultas do trabalho + a visão)
# Obs.: "FROM ONLY" evita linhas duplicadas por causa da herança (INHERITS).
# ----------------------------------------------------------------------------
RELATORIOS = {
    "1. Internações ativas": """
        SELECT i.ID_INTERNACAO, p.NOME_PESSOA AS PACIENTE, i.DATA_ENTRADA, l.NUMERO_LEITO AS LEITO, q.NUMERO_QUARTO AS QUARTO, s.NOME_SETOR AS SETOR, COALESCE(cv.NOME_CONVENIO, 'Particular') AS CONVENIO
        FROM INTERNACAO i
        INNER JOIN PACIENTE p ON p.ID_PACIENTE = i.ID_PACIENTE
        INNER JOIN LEITO l ON l.NUMERO_LEITO = i.ID_LEITO
        INNER JOIN QUARTO q ON q.NUMERO_QUARTO = l.NUMERO_QUARTO
        INNER JOIN SETOR s ON s.ID_SETOR = q.ID_SETOR
        LEFT OUTER JOIN CONVENIO cv ON cv.ID_CONVENIO = i.ID_CONVENIO
        WHERE i.STATUS = 'Ativa'
        ORDER BY i.DATA_ENTRADA, i.ID_INTERNACAO""",

    "2. Ocupação de leitos por setor": """
        SELECT s.NOME_SETOR AS SETOR, COUNT(l.NUMERO_LEITO) AS TOTAL_LEITOS,
          COUNT(l.NUMERO_LEITO) FILTER (WHERE l.STATUS = 'Ocupado') AS OCUPADOS,
          COUNT(l.NUMERO_LEITO) FILTER (WHERE l.STATUS = 'Disponivel') AS DISPONIVEIS,
          COALESCE(ROUND(100.0 * COUNT(l.NUMERO_LEITO) FILTER (WHERE l.STATUS = 'Ocupado') / NULLIF(COUNT(l.NUMERO_LEITO), 0), 1), 0) AS PERC_OCUPACAO
        FROM SETOR s
        LEFT OUTER JOIN QUARTO q ON q.ID_SETOR = s.ID_SETOR
        LEFT OUTER JOIN LEITO l ON l.NUMERO_QUARTO = q.NUMERO_QUARTO
        GROUP BY s.ID_SETOR, s.NOME_SETOR
        ORDER BY s.NOME_SETOR""",

    "3. Internações por tipo de leito": """
        SELECT l.TIPO_LEITO, COUNT(*) AS INTERNACOES_ATIVAS
        FROM INTERNACAO i
        INNER JOIN LEITO l ON l.NUMERO_LEITO = i.ID_LEITO
        WHERE i.STATUS = 'Ativa'
        GROUP BY l.TIPO_LEITO
        HAVING COUNT(*) >= 2
        ORDER BY INTERNACOES_ATIVAS DESC, l.TIPO_LEITO""",

    "4. Prescrições de antibióticos": """
        SELECT DISTINCT p.NOME_PESSOA AS PACIENTE, c.ID_CONSULTA, c.DATA_CONSULTA
        FROM CONSULTA c
        INNER JOIN PACIENTE p ON p.ID_PACIENTE = c.ID_PACIENTE
        INNER JOIN PRESCRICAO pr ON pr.ID_CONSULTA = c.ID_CONSULTA
        WHERE pr.ID_PRESCRICAO IN (
            SELECT pm.ID_PRESCRICAO FROM PRESCRICAO_MEDICAMENTO pm
            INNER JOIN MEDICAMENTO m ON m.ID_MEDICAMENTO = pm.ID_MEDICAMENTO
            WHERE m.TIPO_MEDICAMENTO = 'Antibiotico')
        ORDER BY c.DATA_CONSULTA, c.ID_CONSULTA""",

    "5. Cirurgias de pacientes com internação ativa": """
        SELECT ci.ID_CIRURGIA, ci.TIPO_CIRURGIA, ci.DATA_CIRURGIA, p.NOME_PESSOA AS PACIENTE
        FROM CIRURGIA ci
        INNER JOIN SUBMETE_SE ss ON ss.ID_CIRURGIA = ci.ID_CIRURGIA
        INNER JOIN PACIENTE p ON p.ID_PACIENTE = ss.ID_PACIENTE
        WHERE EXISTS (SELECT 1 FROM INTERNACAO i WHERE i.ID_PACIENTE = p.ID_PACIENTE AND i.STATUS = 'Ativa')
        ORDER BY ci.DATA_CIRURGIA, ci.ID_CIRURGIA""",

    "6. Equipes cirúrgicas": """
        SELECT e.ID_EQUIPE, e.NOME_EQUIPE AS EQUIPE, COUNT(DISTINCT co.ID_FUNCIONARIO) AS INTEGRANTES
        FROM EQUIPE_MEDICA e
        INNER JOIN CIRURGIA ci ON ci.ID_EQUIPE = e.ID_EQUIPE
        INNER JOIN COMPOSICAO co ON co.ID_EQUIPE = e.ID_EQUIPE
        GROUP BY e.ID_EQUIPE, e.NOME_EQUIPE
        HAVING COUNT(DISTINCT co.ID_FUNCIONARIO) >= 2
        ORDER BY e.ID_EQUIPE""",

    "7. Comparação de salários": """
        SELECT DISTINCT m.ID_FUNCIONARIO, m.NOME_PESSOA AS MEDICO, m.SALARIO
        FROM MEDICO m
        INNER JOIN COMPOSICAO co ON co.ID_FUNCIONARIO = m.ID_FUNCIONARIO
        WHERE m.SALARIO > ALL (SELECT SALARIO FROM ENFERMEIRO)
        ORDER BY m.SALARIO DESC, m.ID_FUNCIONARIO""",

    "8. Capacidade dos quartos": """
        SELECT q.NUMERO_QUARTO AS QUARTO, q.CAPACIDADE, q.TIPO_QUARTO, s.NOME_SETOR AS SETOR,
               STRING_AGG(l.NUMERO_LEITO::text, ', ' ORDER BY l.NUMERO_LEITO) AS LEITOS
        FROM QUARTO q
        INNER JOIN SETOR s ON s.ID_SETOR = q.ID_SETOR
        INNER JOIN LEITO l ON l.NUMERO_QUARTO = q.NUMERO_QUARTO
        WHERE q.CAPACIDADE > ANY (SELECT CAPACIDADE FROM QUARTO WHERE TIPO_QUARTO = 'Individual')
        GROUP BY q.NUMERO_QUARTO, q.CAPACIDADE, q.TIPO_QUARTO, s.NOME_SETOR
        ORDER BY q.NUMERO_QUARTO""",

    "Visão: resumo dos pacientes (VW_RESUMO_PACIENTES)":
        "SELECT * FROM VW_RESUMO_PACIENTES ORDER BY ID_PACIENTE",
}


# ----------------------------------------------------------------------------
# Exemplos prontos para a Query Tool (testes que um professor costuma fazer)
# ----------------------------------------------------------------------------
EXEMPLOS_SQL = {
    "Listar tabelas e visões do banco":
        "SELECT table_name, table_type FROM information_schema.tables\n"
        "WHERE table_schema = 'public' ORDER BY table_type, table_name;",
    "Visão: resumo dos pacientes":
        "SELECT * FROM VW_RESUMO_PACIENTES ORDER BY ID_PACIENTE;",
    "Inserir um convênio":
        "INSERT INTO CONVENIO (ID_CONVENIO, NOME_CONVENIO, CNPJ)\n"
        "VALUES (11, 'Novo Plano', '11000000000011');\n"
        "SELECT * FROM CONVENIO ORDER BY ID_CONVENIO;",
    "Remover o convênio inserido":
        "DELETE FROM CONVENIO WHERE ID_CONVENIO = 11;\n"
        "SELECT * FROM CONVENIO ORDER BY ID_CONVENIO;",
    "Procedimento: mudar status de uma consulta":
        "CALL ATUALIZAR_STATUS_CONSULTA(2, 'Cancelada');\n"
        "SELECT ID_CONSULTA, STATUS FROM CONSULTA WHERE ID_CONSULTA = 2;",
    "Gatilho: alterar internação e ver o log":
        "UPDATE INTERNACAO SET STATUS = 'Alta' WHERE ID_INTERNACAO = 4;\n"
        "SELECT * FROM LOG_INTERNACAO ORDER BY ID_LOG DESC;",
    "Integridade: excluir paciente com vínculos (deve falhar)":
        "DELETE FROM PACIENTE WHERE ID_PACIENTE = 1;",
    "Integridade: CNPJ duplicado (deve falhar)":
        "INSERT INTO CONVENIO (ID_CONVENIO, NOME_CONVENIO, CNPJ)\n"
        "VALUES (12, 'Duplicado', '11000000000001');",
    "Herança: quantas linhas em cada tabela de PESSOA":
        "SELECT tableoid::regclass AS tabela, COUNT(*) AS total\n"
        "FROM PESSOA GROUP BY tableoid ORDER BY tabela;",
    "Permissões dos papéis na tabela CONSULTA":
        "SELECT grantee, privilege_type FROM information_schema.role_table_grants\n"
        "WHERE table_name = 'consulta' AND grantee IN ('admin_hospital', 'leitura_hospital')\n"
        "ORDER BY grantee, privilege_type;",
}

# ----------------------------------------------------------------------------
# Tema laranja
# ----------------------------------------------------------------------------
LARANJA, LARANJA_ESC, LARANJA_CLARO, FUNDO = "#F57C00", "#E65100", "#FFE0B2", "#FFF3E0"


def aplicar_tema(root):
    st = ttk.Style(root)
    st.theme_use("clam")
    root.configure(bg=FUNDO)
    root.option_add("*TCombobox*Listbox.selectBackground", LARANJA)
    root.option_add("*TCombobox*Listbox.selectForeground", "white")
    st.configure(".", background=FUNDO, foreground="#3E2723")
    st.configure("TFrame", background=FUNDO)
    st.configure("TLabel", background=FUNDO, foreground="#3E2723")
    st.configure("TLabelframe", background=FUNDO, bordercolor=LARANJA)
    st.configure("TLabelframe.Label", background=FUNDO, foreground=LARANJA_ESC,
                 font=("", 10, "bold"))
    st.configure("TButton", background=LARANJA, foreground="white", padding=(10, 5),
                 borderwidth=0, focusthickness=0)
    st.map("TButton", background=[("active", LARANJA_ESC), ("pressed", LARANJA_ESC)])
    st.configure("TNotebook", background=FUNDO, borderwidth=0)
    st.configure("TNotebook.Tab", background=LARANJA_CLARO, foreground="#3E2723",
                 padding=(14, 6))
    st.map("TNotebook.Tab", background=[("selected", LARANJA)],
           foreground=[("selected", "white")])
    st.configure("Treeview", background="white", fieldbackground="white", rowheight=24)
    st.configure("Treeview.Heading", background=LARANJA, foreground="white",
                 font=("", 9, "bold"), relief="flat")
    st.map("Treeview.Heading", background=[("active", LARANJA_ESC)])
    st.map("Treeview", background=[("selected", LARANJA_ESC)],
           foreground=[("selected", "white")])
    st.configure("TEntry", fieldbackground="white")
    st.configure("TCombobox", fieldbackground="white", background=LARANJA_CLARO)
    st.map("TCombobox", fieldbackground=[("readonly", "white")])
    st.configure("Titulo.TLabel", font=("", 16, "bold"), foreground=LARANJA_ESC)
    st.configure("Numero.TLabel", font=("", 26, "bold"), foreground=LARANJA, background="white")
    st.configure("Card.TFrame", background="white", relief="solid", borderwidth=1)
    st.configure("CardTxt.TLabel", background="white", foreground="#6D4C41")


def mensagem_erro(e):
    """Traduz erros do PostgreSQL para mensagens amigáveis."""
    if isinstance(e, psycopg2.errors.InsufficientPrivilege):
        return "Seu usuário não tem permissão para esta operação."
    if isinstance(e, psycopg2.errors.ForeignKeyViolation):
        return ("Operação bloqueada por integridade referencial: existem registros "
                "relacionados (ou o valor informado não existe na tabela de origem).")
    if isinstance(e, psycopg2.errors.UniqueViolation):
        return "Já existe um registro com esse valor (chave duplicada)."
    if isinstance(e, psycopg2.errors.NotNullViolation):
        return "Há um campo obrigatório sem preenchimento."
    return (getattr(e, "pgerror", None) or str(e)).strip()


def parse_data(texto):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(texto.strip(), fmt).date()
        except ValueError:
            pass
    raise ValueError("Data inválida. Use AAAA-MM-DD ou DD/MM/AAAA.")


def parse_hora(texto):
    for fmt in ("%H:%M", "%H:%M:%S"):
        try:
            return datetime.strptime(texto.strip(), fmt).time()
        except ValueError:
            pass
    raise ValueError("Hora inválida. Use HH:MM.")


def id_do_combo(texto):
    """'3 - Fulano' -> 3"""
    return int(texto.split(" - ")[0])


# ----------------------------------------------------------------------------
# Widget de tabela reutilizável
# ----------------------------------------------------------------------------
class Tabela(ttk.Frame):
    def __init__(self, master, altura=10):
        super().__init__(master)
        self.tree = ttk.Treeview(self, show="headings", height=altura, selectmode="browse")
        vs = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        hs = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vs.set, xscrollcommand=hs.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vs.grid(row=0, column=1, sticky="ns")
        hs.grid(row=1, column=0, sticky="ew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

    def carregar(self, colunas, linhas):
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = colunas
        for c in colunas:
            self.tree.heading(c, text=c.upper())
            self.tree.column(c, width=max(90, len(c) * 11), minwidth=60, stretch=True)
        for linha in linhas:
            self.tree.insert("", "end", values=["" if v is None else str(v) for v in linha])

    def selecionado(self):
        sel = self.tree.selection()
        return self.tree.item(sel[0], "values") if sel else None


# ----------------------------------------------------------------------------
# Tela de login
# ----------------------------------------------------------------------------
class Login(ttk.Frame):
    def __init__(self, master, ao_conectar):
        super().__init__(master, padding=20)
        self.ao_conectar = ao_conectar
        self.vars = {k: tk.StringVar(value=v) for k, v in
                     {"host": HOST, "porta": PORTA, "banco": BANCO}.items()}
        self.perfil = tk.StringVar(value=list(PERFIS)[0])
        self.usuario = tk.StringVar(value="usuario_admin")
        self.senha = tk.StringVar(value="123")

        ttk.Label(self, text="Sistema Hospitalar", style="Titulo.TLabel").grid(
            row=0, column=0, columnspan=2, pady=(0, 12))
        linhas = [("Servidor", ttk.Entry(self, textvariable=self.vars["host"])),
                  ("Porta", ttk.Entry(self, textvariable=self.vars["porta"])),
                  ("Banco", ttk.Entry(self, textvariable=self.vars["banco"]))]
        cb = ttk.Combobox(self, textvariable=self.perfil, values=list(PERFIS),
                          state="readonly", width=32)
        cb.bind("<<ComboboxSelected>>", self.escolher_perfil)
        linhas += [("Perfil", cb),
                   ("Usuário", ttk.Entry(self, textvariable=self.usuario)),
                   ("Senha", ttk.Entry(self, textvariable=self.senha, show="*"))]
        for i, (rotulo, w) in enumerate(linhas, start=1):
            ttk.Label(self, text=rotulo).grid(row=i, column=0, sticky="e", padx=6, pady=3)
            w.grid(row=i, column=1, sticky="ew", pady=3)
        ttk.Button(self, text="Conectar", command=self.conectar).grid(
            row=len(linhas) + 1, column=0, columnspan=2, pady=14)

    def escolher_perfil(self, _=None):
        u, s = PERFIS[self.perfil.get()]
        self.usuario.set(u)
        self.senha.set(s)

    def conectar(self):
        banco = Banco()
        try:
            banco.conectar(self.vars["host"].get(), self.vars["porta"].get(),
                           self.vars["banco"].get(), self.usuario.get(), self.senha.get())
        except Exception as e:
            messagebox.showerror("Erro de conexão", mensagem_erro(e))
            return
        self.ao_conectar(banco, self.usuario.get())


# ----------------------------------------------------------------------------
# Aplicação principal
# ----------------------------------------------------------------------------
class App(ttk.Frame):
    def __init__(self, master, db, usuario):
        super().__init__(master)
        self.db = db
        self.pack(fill="both", expand=True)

        ttk.Label(self, text=f"Conectado como: {usuario}", anchor="e").pack(
            fill="x", padx=10, pady=(6, 0))
        abas = ttk.Notebook(self)
        abas.pack(fill="both", expand=True, padx=8, pady=8)

        self.abas = abas
        self.aba_inicio = ttk.Frame(abas, padding=8)
        self.aba_pacientes = ttk.Frame(abas, padding=8)
        self.aba_consultas = ttk.Frame(abas, padding=8)
        self.aba_internacoes = ttk.Frame(abas, padding=8)
        self.aba_relatorios = ttk.Frame(abas, padding=8)
        abas.add(self.aba_inicio, text="Início")
        abas.add(self.aba_pacientes, text="Pacientes")
        abas.add(self.aba_consultas, text="Consultas")
        abas.add(self.aba_internacoes, text="Internações")
        self.aba_func = ttk.Frame(abas, padding=8)
        abas.add(self.aba_func, text="Funcionários")
        abas.add(self.aba_relatorios, text="Relatórios")
        self.aba_query = ttk.Frame(abas, padding=8)
        abas.add(self.aba_query, text="Query Tool (SQL)")

        self.montar_inicio()
        self.montar_pacientes()
        self.montar_consultas()
        self.montar_internacoes()
        self.montar_funcionarios()
        self.montar_relatorios()
        self.montar_query()
        abas.bind("<<NotebookTabChanged>>", self.ao_trocar_aba)

    # ---------- utilitários ----------
    def erro(self, e):
        messagebox.showerror("Erro", mensagem_erro(e))

    def aviso(self, texto):
        messagebox.showinfo("Sucesso", texto)

    @staticmethod
    def campo(frame, rotulo, linha, coluna, widget):
        ttk.Label(frame, text=rotulo).grid(row=linha, column=coluna * 2, sticky="e", padx=4, pady=3)
        widget.grid(row=linha, column=coluna * 2 + 1, sticky="ew", padx=4, pady=3)
        return widget

    # =====================================================================
    # ABA PACIENTES  (visão VW_RESUMO_PACIENTES + INSERT + DELETE)
    # =====================================================================
    def montar_pacientes(self):
        f = self.aba_pacientes
        topo = ttk.Frame(f)
        topo.pack(fill="x")
        ttk.Label(topo, text="Buscar por nome:").pack(side="left")
        self.busca_pac = tk.StringVar()
        e = ttk.Entry(topo, textvariable=self.busca_pac, width=30)
        e.pack(side="left", padx=6)
        e.bind("<Return>", lambda _: self.listar_pacientes())
        ttk.Button(topo, text="Buscar", command=self.listar_pacientes).pack(side="left")
        ttk.Button(topo, text="Mostrar todos", command=self.limpar_busca_pac).pack(side="left", padx=6)

        self.tab_pac = Tabela(f, altura=9)
        self.tab_pac.pack(fill="both", expand=True, pady=8)

        form = ttk.LabelFrame(f, text="Cadastrar novo paciente", padding=8)
        form.pack(fill="x")
        self.p_cpf, self.p_nome = tk.StringVar(), tk.StringVar()
        self.p_sexo, self.p_nasc = tk.StringVar(value="Feminino"), tk.StringVar()
        self.p_tel, self.p_rua, self.p_cep = tk.StringVar(), tk.StringVar(), tk.StringVar()
        self.campo(form, "CPF (11 dígitos)", 0, 0, ttk.Entry(form, textvariable=self.p_cpf))
        self.campo(form, "Nome", 0, 1, ttk.Entry(form, textvariable=self.p_nome))
        self.campo(form, "Sexo", 1, 0, ttk.Combobox(form, textvariable=self.p_sexo, state="readonly",
                                                   values=["Feminino", "Masculino", "Outro"]))
        self.campo(form, "Nascimento", 1, 1, ttk.Entry(form, textvariable=self.p_nasc))
        self.campo(form, "Telefones (separe por vírgula)", 2, 0, ttk.Entry(form, textvariable=self.p_tel))
        self.campo(form, "Rua", 2, 1, ttk.Entry(form, textvariable=self.p_rua))
        self.campo(form, "CEP (8 dígitos)", 3, 0, ttk.Entry(form, textvariable=self.p_cep))
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        botoes = ttk.Frame(f)
        botoes.pack(fill="x", pady=6)
        ttk.Button(botoes, text="Cadastrar paciente", command=self.cadastrar_paciente).pack(side="left")
        ttk.Button(botoes, text="Excluir paciente selecionado",
                   command=self.excluir_paciente).pack(side="left", padx=8)
        self.listar_pacientes()

    def limpar_busca_pac(self):
        self.busca_pac.set("")
        self.listar_pacientes()

    def listar_pacientes(self):
        try:
            cols, rows = self.db.consultar(
                "SELECT * FROM VW_RESUMO_PACIENTES WHERE PACIENTE ILIKE %s ORDER BY ID_PACIENTE",
                (f"%{self.busca_pac.get().strip()}%",))
            self.tab_pac.carregar(cols, rows)
        except Exception as e:
            self.erro(e)

    def cadastrar_paciente(self):
        try:
            cpf = "".join(c for c in self.p_cpf.get() if c.isdigit())
            cep = "".join(c for c in self.p_cep.get() if c.isdigit())
            nome, rua = self.p_nome.get().strip(), self.p_rua.get().strip()
            if len(cpf) != 11:
                raise ValueError("O CPF deve ter 11 dígitos.")
            if len(cep) != 8:
                raise ValueError("O CEP deve ter 8 dígitos.")
            if not nome or not rua:
                raise ValueError("Nome e rua são obrigatórios.")
            nasc = parse_data(self.p_nasc.get())
            tels = [t.strip() for t in self.p_tel.get().split(",") if t.strip()]
            dados = (cpf, nome, self.p_sexo.get(), nasc, tels, rua, cep)
        except ValueError as e:
            messagebox.showwarning("Dados inválidos", str(e))
            return
        try:
            novo_id = self.db.consultar(
                "SELECT COALESCE(MAX(ID_PACIENTE), 0) + 1 FROM PACIENTE")[1][0][0]
            # PACIENTE tem FK para PESSOA(CPF): insere em PESSOA e em PACIENTE na mesma transação
            self.db.executar([
                ("INSERT INTO PESSOA (CPF, NOME_PESSOA, SEXO, DATA_NASCIMENTO, TELEFONE, RUA, CEP) "
                 "VALUES (%s, %s, %s, %s, %s, %s, %s)", dados),
                ("INSERT INTO PACIENTE (CPF, NOME_PESSOA, SEXO, DATA_NASCIMENTO, TELEFONE, RUA, CEP, "
                 "ID_PACIENTE) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)", dados + (novo_id,)),
            ])
            self.aviso(f"Paciente cadastrado com ID {novo_id}.")
            for v in (self.p_cpf, self.p_nome, self.p_nasc, self.p_tel, self.p_rua, self.p_cep):
                v.set("")
            self.listar_pacientes()
            self.carregar_combos()
        except Exception as e:
            self.erro(e)

    def excluir_paciente(self):
        sel = self.tab_pac.selecionado()
        if not sel:
            messagebox.showwarning("Atenção", "Selecione um paciente na tabela.")
            return
        id_pac, nome = int(sel[0]), sel[1]
        if not messagebox.askyesno("Confirmar", f"Excluir o paciente {id_pac} - {nome}?"):
            return
        try:
            cpf = self.db.consultar("SELECT CPF FROM PACIENTE WHERE ID_PACIENTE = %s", (id_pac,))[1][0][0]
            self.db.executar([
                ("DELETE FROM PACIENTE WHERE ID_PACIENTE = %s", (id_pac,)),
                ("DELETE FROM ONLY PESSOA WHERE CPF = %s", (cpf,)),
            ])
            self.aviso("Paciente excluído.")
            self.listar_pacientes()
            self.carregar_combos()
        except Exception as e:
            self.erro(e)

    # =====================================================================
    # ABA CONSULTAS  (JOIN + INSERT + DELETE + PROCEDIMENTO armazenado)
    # =====================================================================
    def montar_consultas(self):
        f = self.aba_consultas
        topo = ttk.Frame(f)
        topo.pack(fill="x")
        ttk.Label(topo, text="Filtrar por status:").pack(side="left")
        self.filtro_cons = tk.StringVar(value="Todos")
        cb = ttk.Combobox(topo, textvariable=self.filtro_cons, state="readonly", width=14,
                          values=["Todos", "Agendada", "Realizada", "Cancelada"])
        cb.pack(side="left", padx=6)
        cb.bind("<<ComboboxSelected>>", lambda _: self.listar_consultas())
        ttk.Button(topo, text="Atualizar lista", command=self.listar_consultas).pack(side="left")

        self.tab_cons = Tabela(f, altura=9)
        self.tab_cons.pack(fill="both", expand=True, pady=8)

        form = ttk.LabelFrame(f, text="Agendar nova consulta", padding=8)
        form.pack(fill="x")
        self.c_pac, self.c_med = tk.StringVar(), tk.StringVar()
        self.c_mod = tk.StringVar(value="Presencial")
        self.c_data, self.c_hora = tk.StringVar(), tk.StringVar(value="09:00")
        self.combo_pac = self.campo(form, "Paciente", 0, 0,
                                    ttk.Combobox(form, textvariable=self.c_pac, state="readonly"))
        self.combo_med = self.campo(form, "Médico", 0, 1,
                                    ttk.Combobox(form, textvariable=self.c_med, state="readonly"))
        self.campo(form, "Modalidade", 1, 0, ttk.Combobox(form, textvariable=self.c_mod, state="readonly",
                                                         values=["Presencial", "Teleconsulta"]))
        self.campo(form, "Data", 2, 0, ttk.Entry(form, textvariable=self.c_data))
        self.campo(form, "Hora (HH:MM)", 2, 1, ttk.Entry(form, textvariable=self.c_hora))
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        botoes = ttk.Frame(f)
        botoes.pack(fill="x", pady=6)
        ttk.Button(botoes, text="Agendar consulta", command=self.cadastrar_consulta).pack(side="left")
        ttk.Button(botoes, text="Excluir selecionada", command=self.excluir_consulta).pack(side="left", padx=8)
        ttk.Separator(botoes, orient="vertical").pack(side="left", fill="y", padx=8)
        ttk.Label(botoes, text="Novo status:").pack(side="left")
        self.novo_status_cons = tk.StringVar(value="Realizada")
        ttk.Combobox(botoes, textvariable=self.novo_status_cons, state="readonly", width=12,
                     values=["Agendada", "Realizada", "Cancelada"]).pack(side="left", padx=4)
        ttk.Button(botoes, text="Atualizar status (procedimento)",
                   command=self.atualizar_status_consulta).pack(side="left", padx=4)

        self.carregar_combos()
        self.listar_consultas()

    def carregar_combos(self):
        try:
            _, pacs = self.db.consultar(
                "SELECT ID_PACIENTE, NOME_PESSOA FROM PACIENTE ORDER BY ID_PACIENTE")
            _, meds = self.db.consultar(
                "SELECT ID_FUNCIONARIO, NOME_PESSOA, CRM FROM MEDICO ORDER BY ID_FUNCIONARIO")
            self.combo_pac["values"] = [f"{i} - {n}" for i, n in pacs]
            self.combo_med["values"] = [f"{i} - {n} ({crm})" for i, n, crm in meds]
        except Exception as e:
            self.erro(e)

    def listar_consultas(self):
        sql = """SELECT c.ID_CONSULTA, p.NOME_PESSOA AS PACIENTE, m.NOME_PESSOA AS MEDICO,
                        c.MODALIDADE, c.STATUS, c.DATA_CONSULTA, c.HORA_CONSULTA
                 FROM CONSULTA c
                 JOIN PACIENTE p ON p.ID_PACIENTE = c.ID_PACIENTE
                 JOIN MEDICO m ON m.ID_FUNCIONARIO = c.ID_MEDICO"""
        params = None
        if self.filtro_cons.get() != "Todos":
            sql += " WHERE c.STATUS = %s"
            params = (self.filtro_cons.get(),)
        sql += " ORDER BY c.DATA_CONSULTA, c.HORA_CONSULTA, c.ID_CONSULTA"
        try:
            self.tab_cons.carregar(*self.db.consultar(sql, params))
        except Exception as e:
            self.erro(e)

    def cadastrar_consulta(self):
        try:
            if not self.c_pac.get() or not self.c_med.get():
                raise ValueError("Selecione o paciente e o médico.")
            id_pac, id_med = id_do_combo(self.c_pac.get()), id_do_combo(self.c_med.get())
            data, hora = parse_data(self.c_data.get()), parse_hora(self.c_hora.get())
        except ValueError as e:
            messagebox.showwarning("Dados inválidos", str(e))
            return
        try:
            novo_id = self.db.consultar(
                "SELECT COALESCE(MAX(ID_CONSULTA), 0) + 1 FROM CONSULTA")[1][0][0]
            self.db.executar([(
                "INSERT INTO CONSULTA (ID_CONSULTA, MODALIDADE, STATUS, DATA_CONSULTA, HORA_CONSULTA, "
                "ID_PACIENTE, ID_MEDICO) VALUES (%s, %s, 'Agendada', %s, %s, %s, %s)",
                (novo_id, self.c_mod.get(), data, hora, id_pac, id_med))])
            self.aviso(f"Consulta {novo_id} agendada.")
            self.listar_consultas()
        except Exception as e:
            self.erro(e)

    def excluir_consulta(self):
        sel = self.tab_cons.selecionado()
        if not sel:
            messagebox.showwarning("Atenção", "Selecione uma consulta na tabela.")
            return
        if not messagebox.askyesno("Confirmar", f"Excluir a consulta {sel[0]}?"):
            return
        try:
            self.db.executar([("DELETE FROM CONSULTA WHERE ID_CONSULTA = %s", (int(sel[0]),))])
            self.aviso("Consulta excluída.")
            self.listar_consultas()
        except Exception as e:
            self.erro(e)

    def atualizar_status_consulta(self):
        sel = self.tab_cons.selecionado()
        if not sel:
            messagebox.showwarning("Atenção", "Selecione uma consulta na tabela.")
            return
        try:
            self.db.executar([("CALL ATUALIZAR_STATUS_CONSULTA(%s, %s)",
                               (int(sel[0]), self.novo_status_cons.get()))])
            self.aviso("Status atualizado pelo procedimento ATUALIZAR_STATUS_CONSULTA.")
            self.listar_consultas()
        except Exception as e:
            self.erro(e)

    # =====================================================================
    # ABA INTERNAÇÕES  (UPDATE que dispara o gatilho de log)
    # =====================================================================
    def montar_internacoes(self):
        f = self.aba_internacoes
        topo = ttk.Frame(f)
        topo.pack(fill="x")
        ttk.Label(topo, text="Filtrar por status:").pack(side="left")
        self.filtro_int = tk.StringVar(value="Todas")
        cb = ttk.Combobox(topo, textvariable=self.filtro_int, state="readonly", width=12,
                          values=["Todas", "Ativa", "Alta"])
        cb.pack(side="left", padx=6)
        cb.bind("<<ComboboxSelected>>", lambda _: self.listar_internacoes())
        ttk.Button(topo, text="Atualizar lista", command=self.listar_internacoes).pack(side="left")

        self.tab_int = Tabela(f, altura=8)
        self.tab_int.pack(fill="both", expand=True, pady=8)

        acao = ttk.Frame(f)
        acao.pack(fill="x")
        ttk.Label(acao, text="Novo status da internação selecionada:").pack(side="left")
        self.novo_status_int = tk.StringVar(value="Alta")
        ttk.Combobox(acao, textvariable=self.novo_status_int, state="readonly", width=10,
                     values=["Ativa", "Alta"]).pack(side="left", padx=6)
        ttk.Button(acao, text="Atualizar status", command=self.atualizar_internacao).pack(side="left")

        ttk.Label(f, text="Log de alterações (LOG_INTERNACAO — preenchido pelo gatilho):").pack(
            anchor="w", pady=(10, 2))
        self.tab_log = Tabela(f, altura=5)
        self.tab_log.pack(fill="both", expand=True)
        self.listar_internacoes()

    def listar_internacoes(self):
        sql = """SELECT i.ID_INTERNACAO, p.NOME_PESSOA AS PACIENTE, i.DATA_ENTRADA, i.DATA_ALTA,
                        i.STATUS, i.TIPO, i.ID_LEITO, cv.NOME_CONVENIO
                 FROM INTERNACAO i
                 JOIN PACIENTE p ON p.ID_PACIENTE = i.ID_PACIENTE
                 LEFT JOIN CONVENIO cv ON cv.ID_CONVENIO = i.ID_CONVENIO"""
        params = None
        if self.filtro_int.get() != "Todas":
            sql += " WHERE i.STATUS = %s"
            params = (self.filtro_int.get(),)
        sql += " ORDER BY i.ID_INTERNACAO"
        try:
            self.tab_int.carregar(*self.db.consultar(sql, params))
            try:
                self.tab_log.carregar(*self.db.consultar(
                    "SELECT ID_LOG, ID_INTERNACAO, DATA_MODIFICACAO, USUARIO, STATUS_ANTERIOR, "
                    "STATUS_NOVO FROM LOG_INTERNACAO ORDER BY ID_LOG DESC LIMIT 20"))
            except psycopg2.errors.UndefinedColumn:  # banco ainda sem a coluna ID_INTERNACAO
                self.tab_log.carregar(*self.db.consultar(
                    "SELECT ID_LOG, DATA_MODIFICACAO, USUARIO, STATUS_ANTERIOR, STATUS_NOVO "
                    "FROM LOG_INTERNACAO ORDER BY ID_LOG DESC LIMIT 20"))
        except Exception as e:
            self.erro(e)

    def atualizar_internacao(self):
        sel = self.tab_int.selecionado()
        if not sel:
            messagebox.showwarning("Atenção", "Selecione uma internação na tabela.")
            return
        try:
            self.db.executar([(
                "UPDATE INTERNACAO SET STATUS = %s, "
                "DATA_ALTA = CASE WHEN %s = 'Alta' THEN COALESCE(DATA_ALTA, CURRENT_DATE) "
                "ELSE NULL END WHERE ID_INTERNACAO = %s",
                (self.novo_status_int.get(), self.novo_status_int.get(), int(sel[0])))])
            self.aviso("Status atualizado. Veja o registro gerado no log.")
            self.listar_internacoes()
        except Exception as e:
            self.erro(e)

    # =====================================================================
    # ABA INÍCIO  (painel com totais)
    # =====================================================================
    def montar_inicio(self):
        f = self.aba_inicio
        ttk.Label(f, text="Painel do Hospital", style="Titulo.TLabel").pack(anchor="w")
        ttk.Label(f, text="Totais atuais do banco de dados.").pack(anchor="w", pady=(0, 10))
        grade = ttk.Frame(f)
        grade.pack(fill="x")
        self.cards = {}
        nomes = ["Pacientes", "Médicos", "Enfermeiros", "Consultas",
                 "Internações ativas", "Cirurgias", "Convênios", "Registros no log"]
        for i, nome in enumerate(nomes):
            card = ttk.Frame(grade, style="Card.TFrame", padding=14)
            card.grid(row=i // 4, column=i % 4, padx=8, pady=8, sticky="nsew")
            grade.columnconfigure(i % 4, weight=1)
            num = ttk.Label(card, text="-", style="Numero.TLabel")
            num.pack()
            ttk.Label(card, text=nome, style="CardTxt.TLabel").pack()
            self.cards[nome] = num
        ttk.Button(f, text="Atualizar painel", command=self.atualizar_inicio).pack(anchor="w", pady=10)
        self.atualizar_inicio()

    def atualizar_inicio(self):
        try:
            _, rows = self.db.consultar(
                "SELECT (SELECT COUNT(*) FROM PACIENTE), (SELECT COUNT(*) FROM MEDICO), "
                "(SELECT COUNT(*) FROM ENFERMEIRO), (SELECT COUNT(*) FROM CONSULTA), "
                "(SELECT COUNT(*) FROM INTERNACAO WHERE STATUS = 'Ativa'), "
                "(SELECT COUNT(*) FROM CIRURGIA), (SELECT COUNT(*) FROM CONVENIO), "
                "(SELECT COUNT(*) FROM LOG_INTERNACAO)")
            for lbl, valor in zip(self.cards.values(), rows[0]):
                lbl.config(text=str(valor))
        except Exception as e:
            self.erro(e)

    def ao_trocar_aba(self, _=None):
        if self.abas.index(self.abas.select()) == 0:
            self.atualizar_inicio()

    # =====================================================================
    # ABA FUNCIONÁRIOS  (CRUD com herança + atualizar salário)
    # =====================================================================
    def montar_funcionarios(self):
        f = self.aba_func
        topo = ttk.Frame(f)
        topo.pack(fill="x")
        ttk.Button(topo, text="Atualizar lista", command=self.listar_funcionarios).pack(side="left")
        ttk.Label(topo, text="   Novo salário:").pack(side="left")
        self.f_novo_sal = tk.StringVar()
        ttk.Entry(topo, textvariable=self.f_novo_sal, width=12).pack(side="left", padx=4)
        ttk.Button(topo, text="Atualizar salário do selecionado",
                   command=self.atualizar_salario).pack(side="left", padx=4)
        ttk.Button(topo, text="Excluir selecionado", command=self.excluir_funcionario).pack(
            side="left", padx=4)

        self.tab_func = Tabela(f, altura=9)
        self.tab_func.pack(fill="both", expand=True, pady=8)

        form = ttk.LabelFrame(f, text="Cadastrar novo funcionário", padding=8)
        form.pack(fill="x")
        self.fv = {k: tk.StringVar() for k in
                   ("cpf", "nome", "nasc", "tel", "rua", "cep", "registro", "salario", "adm")}
        self.fv["sexo"] = tk.StringVar(value="Feminino")
        self.fv["cargo"] = tk.StringVar(value="Médico")
        self.campo(form, "CPF (11 dígitos)", 0, 0, ttk.Entry(form, textvariable=self.fv["cpf"]))
        self.campo(form, "Nome", 0, 1, ttk.Entry(form, textvariable=self.fv["nome"]))
        self.campo(form, "Sexo", 1, 0, ttk.Combobox(form, textvariable=self.fv["sexo"], state="readonly",
                                                   values=["Feminino", "Masculino", "Outro"]))
        self.campo(form, "Nascimento", 1, 1, ttk.Entry(form, textvariable=self.fv["nasc"]))
        self.campo(form, "Telefones (vírgula)", 2, 0, ttk.Entry(form, textvariable=self.fv["tel"]))
        self.campo(form, "Rua", 2, 1, ttk.Entry(form, textvariable=self.fv["rua"]))
        self.campo(form, "CEP (8 dígitos)", 3, 0, ttk.Entry(form, textvariable=self.fv["cep"]))
        self.campo(form, "Cargo", 3, 1, ttk.Combobox(form, textvariable=self.fv["cargo"], state="readonly",
                                                    values=["Médico", "Enfermeiro"]))
        self.campo(form, "CRM / COREN", 4, 0, ttk.Entry(form, textvariable=self.fv["registro"]))
        self.campo(form, "Salário", 4, 1, ttk.Entry(form, textvariable=self.fv["salario"]))
        self.campo(form, "Admissão", 5, 0, ttk.Entry(form, textvariable=self.fv["adm"]))
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)
        ttk.Button(f, text="Cadastrar funcionário", command=self.cadastrar_funcionario).pack(
            anchor="w", pady=6)
        self.listar_funcionarios()

    def listar_funcionarios(self):
        try:
            self.tab_func.carregar(*self.db.consultar(
                "SELECT f.ID_FUNCIONARIO, f.NOME_PESSOA AS NOME, "
                "CASE WHEN m.CRM IS NOT NULL THEN 'Médico' WHEN e.COREN IS NOT NULL "
                "THEN 'Enfermeiro' ELSE 'Outro' END AS CARGO, COALESCE(m.CRM, e.COREN) AS REGISTRO, "
                "f.SALARIO, f.DATA_ADMISSAO "
                "FROM ONLY FUNCIONARIO f "
                "LEFT JOIN MEDICO m ON m.ID_FUNCIONARIO = f.ID_FUNCIONARIO "
                "LEFT JOIN ENFERMEIRO e ON e.ID_FUNCIONARIO = f.ID_FUNCIONARIO "
                "ORDER BY f.ID_FUNCIONARIO"))
        except Exception as e:
            self.erro(e)

    def atualizar_salario(self):
        sel = self.tab_func.selecionado()
        if not sel:
            messagebox.showwarning("Atenção", "Selecione um funcionário na tabela.")
            return
        try:
            novo = Decimal(self.f_novo_sal.get().strip().replace(",", "."))
            if novo <= 0:
                raise InvalidOperation
        except InvalidOperation:
            messagebox.showwarning("Dados inválidos", "Informe um salário válido (ex.: 5200.50).")
            return
        try:
            # sem ONLY: atualiza FUNCIONARIO e a tabela filha (MEDICO/ENFERMEIRO)
            self.db.executar([("UPDATE FUNCIONARIO SET SALARIO = %s WHERE ID_FUNCIONARIO = %s",
                               (novo, int(sel[0])))])
            self.aviso("Salário atualizado.")
            self.listar_funcionarios()
        except Exception as e:
            self.erro(e)

    def cadastrar_funcionario(self):
        v = self.fv
        try:
            cpf = "".join(c for c in v["cpf"].get() if c.isdigit())
            cep = "".join(c for c in v["cep"].get() if c.isdigit())
            nome, rua, reg = v["nome"].get().strip(), v["rua"].get().strip(), v["registro"].get().strip()
            if len(cpf) != 11:
                raise ValueError("O CPF deve ter 11 dígitos.")
            if len(cep) != 8:
                raise ValueError("O CEP deve ter 8 dígitos.")
            if not nome or not rua or not reg:
                raise ValueError("Nome, rua e CRM/COREN são obrigatórios.")
            try:
                salario = Decimal(v["salario"].get().strip().replace(",", "."))
                if salario <= 0:
                    raise InvalidOperation
            except InvalidOperation:
                raise ValueError("Informe um salário válido.")
            nasc, adm = parse_data(v["nasc"].get()), parse_data(v["adm"].get())
            tels = [t.strip() for t in v["tel"].get().split(",") if t.strip()]
        except ValueError as e:
            messagebox.showwarning("Dados inválidos", str(e))
            return
        tabela, coluna = (("MEDICO", "CRM") if v["cargo"].get() == "Médico"
                          else ("ENFERMEIRO", "COREN"))
        try:
            novo_id = self.db.consultar(
                "SELECT COALESCE(MAX(ID_FUNCIONARIO), 0) + 1 FROM FUNCIONARIO")[1][0][0]
            pessoa = (cpf, nome, v["sexo"].get(), nasc, tels, rua, cep)
            func = pessoa + (novo_id, salario, adm)
            cols = ("CPF, NOME_PESSOA, SEXO, DATA_NASCIMENTO, TELEFONE, RUA, CEP, "
                    "ID_FUNCIONARIO, SALARIO, DATA_ADMISSAO")
            self.db.executar([
                ("INSERT INTO PESSOA (CPF, NOME_PESSOA, SEXO, DATA_NASCIMENTO, TELEFONE, RUA, CEP) "
                 "VALUES (%s, %s, %s, %s, %s, %s, %s)", pessoa),
                (f"INSERT INTO FUNCIONARIO ({cols}) VALUES ({', '.join(['%s'] * 10)})", func),
                (f"INSERT INTO {tabela} ({cols}, {coluna}) VALUES ({', '.join(['%s'] * 11)})",
                 func + (reg,)),
            ])
            self.aviso(f"Funcionário cadastrado com ID {novo_id}.")
            for k in ("cpf", "nome", "nasc", "tel", "rua", "cep", "registro", "salario", "adm"):
                v[k].set("")
            self.listar_funcionarios()
            self.carregar_combos()
        except Exception as e:
            self.erro(e)

    def excluir_funcionario(self):
        sel = self.tab_func.selecionado()
        if not sel:
            messagebox.showwarning("Atenção", "Selecione um funcionário na tabela.")
            return
        id_f, nome = int(sel[0]), sel[1]
        if not messagebox.askyesno("Confirmar", f"Excluir o funcionário {id_f} - {nome}?"):
            return
        try:
            cpf = self.db.consultar("SELECT CPF FROM ONLY FUNCIONARIO WHERE ID_FUNCIONARIO = %s",
                                    (id_f,))[1][0][0]
            self.db.executar([
                ("DELETE FROM MEDICO WHERE ID_FUNCIONARIO = %s", (id_f,)),
                ("DELETE FROM ENFERMEIRO WHERE ID_FUNCIONARIO = %s", (id_f,)),
                ("DELETE FROM ONLY FUNCIONARIO WHERE ID_FUNCIONARIO = %s", (id_f,)),
                ("DELETE FROM ONLY PESSOA WHERE CPF = %s", (cpf,)),
            ])
            self.aviso("Funcionário excluído.")
            self.listar_funcionarios()
            self.carregar_combos()
        except Exception as e:
            self.erro(e)

    # =====================================================================
    # ABA RELATÓRIOS  (consultas/visões das questões 5 e 6)
    # =====================================================================
    def montar_relatorios(self):
        f = self.aba_relatorios
        topo = ttk.Frame(f)
        topo.pack(fill="x")
        ttk.Label(topo, text="Consulta:").pack(side="left")
        self.rel_sel = tk.StringVar(value=list(RELATORIOS)[0])
        ttk.Combobox(topo, textvariable=self.rel_sel, state="readonly", width=60,
                     values=list(RELATORIOS)).pack(side="left", padx=6)
        ttk.Button(topo, text="Executar", command=self.executar_relatorio).pack(side="left")
        self.tab_rel = Tabela(f, altura=15)
        self.tab_rel.pack(fill="both", expand=True, pady=8)
        self.lbl_rel = ttk.Label(f, text="")
        self.lbl_rel.pack(anchor="w")
        self.executar_relatorio()

    def executar_relatorio(self):
        try:
            cols, rows = self.db.consultar(RELATORIOS[self.rel_sel.get()])
            self.tab_rel.carregar(cols, rows)
            self.lbl_rel.config(text=f"{len(rows)} linha(s)")
        except Exception as e:
            self.erro(e)

    # =====================================================================
    # ABA QUERY TOOL  (SQL livre: SELECT, INSERT, UPDATE, DELETE, CALL...)
    # =====================================================================
    def montar_query(self):
        f = self.aba_query
        topo = ttk.Frame(f)
        topo.pack(fill="x")
        ttk.Button(topo, text="Executar (F5)", command=self.executar_query).pack(side="left")
        ttk.Button(topo, text="Limpar editor", command=lambda: self.txt_sql.delete("1.0", "end")).pack(
            side="left", padx=6)
        ttk.Label(topo, text="Tabela:").pack(side="left", padx=(14, 2))
        self.q_tabela = tk.StringVar()
        self.combo_tabelas = ttk.Combobox(topo, textvariable=self.q_tabela, state="readonly", width=26)
        self.combo_tabelas.pack(side="left")
        self.combo_tabelas.bind("<<ComboboxSelected>>", self.preencher_select)
        linha2 = ttk.Frame(f)
        linha2.pack(fill="x", pady=(8, 0))
        ttk.Label(linha2, text="Exemplos para testar:").pack(side="left")
        self.q_exemplo = tk.StringVar()
        cbx = ttk.Combobox(linha2, textvariable=self.q_exemplo, state="readonly", width=52,
                           values=list(EXEMPLOS_SQL))
        cbx.pack(side="left", padx=6)
        cbx.bind("<<ComboboxSelected>>", self.preencher_exemplo)
        ttk.Label(linha2, text="(com texto selecionado, executa só a seleção)",
                  foreground="gray").pack(side="left", padx=10)

        self.txt_sql = tk.Text(f, height=9, font=("Courier", 11), undo=True, wrap="none",
                               bg="white", selectbackground=LARANJA, selectforeground="white",
                               insertbackground=LARANJA_ESC)
        self.txt_sql.pack(fill="x", pady=8)
        self.txt_sql.insert("1.0", "SELECT * FROM PACIENTE;")
        self.txt_sql.bind("<F5>", lambda _: self.executar_query() or "break")
        self.txt_sql.bind("<Control-Return>", lambda _: self.executar_query() or "break")

        self.tab_query = Tabela(f, altura=12)
        self.tab_query.pack(fill="both", expand=True)
        self.lbl_query = ttk.Label(f, text="", wraplength=950, justify="left")
        self.lbl_query.pack(anchor="w", pady=(6, 0))

        try:
            _, rows = self.db.consultar(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public' ORDER BY table_name")
            self.combo_tabelas["values"] = [r[0] for r in rows]
        except Exception as e:
            self.erro(e)

    def preencher_exemplo(self, _=None):
        self.txt_sql.delete("1.0", "end")
        self.txt_sql.insert("1.0", EXEMPLOS_SQL[self.q_exemplo.get()])

    def preencher_select(self, _=None):
        self.txt_sql.delete("1.0", "end")
        self.txt_sql.insert("1.0", f"SELECT * FROM {self.q_tabela.get()};")

    def executar_query(self):
        try:
            sql = self.txt_sql.get("sel.first", "sel.last")
        except tk.TclError:  # nada selecionado
            sql = self.txt_sql.get("1.0", "end")
        sql = sql.strip()
        if not sql:
            return
        try:
            cols, rows, msg = self.db.executar_livre(sql)
        except Exception as e:
            self.tab_query.carregar([], [])
            self.lbl_query.config(text="ERRO: " + mensagem_erro(e), foreground="red")
            return
        self.tab_query.carregar(cols, rows)
        self.lbl_query.config(text=msg, foreground="dark green")
        if not cols:  # comando de escrita: atualiza as outras abas
            self.listar_pacientes()
            self.carregar_combos()
            self.listar_consultas()
            self.listar_internacoes()
            self.listar_funcionarios()
            self.atualizar_inicio()
            self.executar_relatorio()


# ----------------------------------------------------------------------------
def main():
    root = tk.Tk()
    root.title("Sistema Hospitalar")
    root.geometry("1050x700")
    aplicar_tema(root)
    atual = {}

    def entrar(banco, usuario):
        atual["db"] = banco
        login.destroy()
        App(root, banco, usuario)

    login = Login(root, entrar)
    login.pack(expand=True)

    def ao_fechar():
        if "db" in atual:
            atual["db"].fechar()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", ao_fechar)
    root.mainloop()


if __name__ == "__main__":
    main()