CREATE TABLE CONVENIO (
ID_CONVENIO INTEGER PRIMARY KEY,
NOME_CONVENIO VARCHAR(100) NOT NULL,
CNPJ CHAR(14) NOT NULL UNIQUE
);

CREATE TABLE SETOR (
ID_SETOR INTEGER PRIMARY KEY,
NOME_SETOR VARCHAR(30) NOT NULL,
TIPO_SETOR VARCHAR(30) NOT NULL
);

CREATE TABLE MEDICAMENTO (
ID_MEDICAMENTO INTEGER PRIMARY KEY,
NOME_MEDICAMENTO VARCHAR(30) NOT NULL,
TIPO_MEDICAMENTO VARCHAR(30) NOT NULL
);

CREATE TABLE TIPO_EXAME (
ID_TIPOEXAME INTEGER PRIMARY KEY,
NOME_EXAME VARCHAR(30) NOT NULL
);

CREATE TABLE EQUIPE_MEDICA (
ID_EQUIPE INTEGER PRIMARY KEY,
NOME_EQUIPE VARCHAR(30) NOT NULL
);

CREATE TABLE QUARTO (
NUMERO_QUARTO INTEGER PRIMARY KEY,
CAPACIDADE INTEGER NOT NULL,
TIPO_QUARTO VARCHAR(30) NOT NULL,
STATUS VARCHAR(30) NOT NULL,
ID_SETOR INTEGER NOT NULL,
FOREIGN KEY (ID_SETOR) REFERENCES SETOR(ID_SETOR)
);

CREATE TABLE LEITO (
NUMERO_LEITO INTEGER PRIMARY KEY,
TIPO_LEITO VARCHAR(30) NOT NULL,
STATUS VARCHAR(30) NOT NULL,
NUMERO_QUARTO INTEGER NOT NULL,
FOREIGN KEY (NUMERO_QUARTO) REFERENCES QUARTO(NUMERO_QUARTO)
);

CREATE TABLE SALA_CIRURGICA (
ID_SALACIRURGICA INTEGER PRIMARY KEY,
NUMERO_SALA INTEGER NOT NULL,
ID_SETOR INTEGER NOT NULL,
FOREIGN KEY (ID_SETOR) REFERENCES SETOR(ID_SETOR)
);

CREATE TABLE PESSOA (
CPF CHAR(11) PRIMARY KEY,
NOME_PESSOA VARCHAR(80) NOT NULL,
SEXO VARCHAR(20) NOT NULL,
DATA_NASCIMENTO DATE NOT NULL,
TELEFONE VARCHAR(20)[],
RUA VARCHAR(100) NOT NULL,
CEP CHAR(8) NOT NULL
);

CREATE TABLE PACIENTE (
ID_PACIENTE INTEGER NOT NULL UNIQUE,
ID_CONSULTA INTEGER,
ID_INTERNACAO INTEGER,
PRIMARY KEY (CPF),
FOREIGN KEY (CPF) REFERENCES PESSOA(CPF)
) INHERITS (PESSOA);

CREATE TABLE ACOMPANHANTE (
ID_ACOMPANHANTE INTEGER NOT NULL UNIQUE,
ID_PACIENTE INTEGER NOT NULL,
PRIMARY KEY (CPF),
FOREIGN KEY (CPF) REFERENCES PESSOA(CPF),
FOREIGN KEY (ID_PACIENTE) REFERENCES PACIENTE(ID_PACIENTE)
) INHERITS (PESSOA);

CREATE TABLE FUNCIONARIO (
ID_FUNCIONARIO INTEGER NOT NULL UNIQUE,
SALARIO NUMERIC(10,2) NOT NULL,
DATA_ADMISSAO DATE NOT NULL,
PRIMARY KEY (CPF),
FOREIGN KEY (CPF) REFERENCES PESSOA(CPF)
) INHERITS (PESSOA);

CREATE TABLE MEDICO (
CRM VARCHAR(20) NOT NULL UNIQUE,
PRIMARY KEY (CPF),
UNIQUE (ID_FUNCIONARIO),
FOREIGN KEY (CPF) REFERENCES FUNCIONARIO(CPF)
) INHERITS (FUNCIONARIO);

CREATE TABLE ENFERMEIRO (
COREN VARCHAR(20) NOT NULL UNIQUE,
PRIMARY KEY (CPF),
FOREIGN KEY (CPF) REFERENCES FUNCIONARIO(CPF)
) INHERITS (FUNCIONARIO);

CREATE TABLE PRONTUARIO (
ID_PRONTUARIO INTEGER PRIMARY KEY,
DATA_CRIACAO DATE NOT NULL,
HISTORICO_CLINICO TEXT,
OBSERVACOES TEXT,
ID_PACIENTE INTEGER NOT NULL,
FOREIGN KEY (ID_PACIENTE) REFERENCES PACIENTE(ID_PACIENTE)
);

CREATE TABLE INTERNACAO (
ID_INTERNACAO INTEGER PRIMARY KEY,
DATA_ENTRADA DATE NOT NULL,
DATA_ALTA DATE,
RESUMO_ALTA TEXT,
STATUS VARCHAR(30) NOT NULL,
TIPO VARCHAR(50),
ID_PACIENTE INTEGER NOT NULL,
ID_LEITO INTEGER NOT NULL,
ID_CONVENIO INTEGER,
FOREIGN KEY (ID_PACIENTE) REFERENCES PACIENTE(ID_PACIENTE),
FOREIGN KEY (ID_LEITO) REFERENCES LEITO(NUMERO_LEITO),
FOREIGN KEY (ID_CONVENIO) REFERENCES CONVENIO(ID_CONVENIO)
);

CREATE TABLE CONSULTA (
ID_CONSULTA INTEGER PRIMARY KEY,
MODALIDADE VARCHAR(30) NOT NULL,
STATUS VARCHAR(30) NOT NULL,
DATA_CONSULTA DATE NOT NULL,
HORA_CONSULTA TIME NOT NULL,
ID_PACIENTE INTEGER NOT NULL,
ID_MEDICO INTEGER NOT NULL,
FOREIGN KEY (ID_PACIENTE) REFERENCES PACIENTE(ID_PACIENTE),
FOREIGN KEY (ID_MEDICO) REFERENCES MEDICO(ID_FUNCIONARIO)
);

CREATE TABLE CIRURGIA (
ID_CIRURGIA INTEGER PRIMARY KEY,
TIPO_CIRURGIA VARCHAR(100) NOT NULL,
DATA_CIRURGIA DATE NOT NULL,
HORA_INICIO TIME NOT NULL,
HORA_TERMINO TIME,
CLASSIFICACAO VARCHAR(50),
ID_EQUIPE INTEGER NOT NULL,
ID_SALACIRURGICA INTEGER NOT NULL,
FOREIGN KEY (ID_EQUIPE) REFERENCES EQUIPE_MEDICA(ID_EQUIPE),
FOREIGN KEY (ID_SALACIRURGICA) REFERENCES SALA_CIRURGICA(ID_SALACIRURGICA)
);

CREATE TABLE PRESCRICAO (
ID_PRESCRICAO INTEGER PRIMARY KEY,
DATA_EMISSAO DATE NOT NULL,
DATA_VALIDADE DATE NOT NULL,
OBSERVACOES TEXT,
ID_CONSULTA INTEGER NOT NULL,
FOREIGN KEY (ID_CONSULTA) REFERENCES CONSULTA(ID_CONSULTA)
);

CREATE TABLE EXAME (
ID_EXAME INTEGER PRIMARY KEY,
DATA_SOLICITACAO DATE NOT NULL,
DATA_REALIZACAO DATE,
RESULTADO TEXT,
SITUACAO VARCHAR(30) NOT NULL,
ID_CONSULTA INTEGER NOT NULL,
ID_TIPOEXAME INTEGER NOT NULL,
FOREIGN KEY (ID_CONSULTA) REFERENCES CONSULTA(ID_CONSULTA),
FOREIGN KEY (ID_TIPOEXAME) REFERENCES TIPO_EXAME(ID_TIPOEXAME)
);

CREATE TABLE PACIENTE_CONVENIO (
ID_PACIENTE INTEGER NOT NULL,
ID_CONVENIO INTEGER NOT NULL,
NUM_CARTEIRA VARCHAR(30) NOT NULL,
VALIDADE DATE NOT NULL,
PRIMARY KEY (ID_PACIENTE, ID_CONVENIO),
FOREIGN KEY (ID_PACIENTE) REFERENCES PACIENTE(ID_PACIENTE),
FOREIGN KEY (ID_CONVENIO) REFERENCES CONVENIO(ID_CONVENIO)
);

CREATE TABLE COMPOSICAO (
ID_FUNCIONARIO INTEGER NOT NULL,
ID_EQUIPE INTEGER NOT NULL,
FUNCAO VARCHAR(50) NOT NULL,
PRIMARY KEY (ID_FUNCIONARIO, ID_EQUIPE),
FOREIGN KEY (ID_FUNCIONARIO) REFERENCES FUNCIONARIO(ID_FUNCIONARIO),
FOREIGN KEY (ID_EQUIPE) REFERENCES EQUIPE_MEDICA(ID_EQUIPE)
);

CREATE TABLE SUBMETE_SE (
ID_PACIENTE INTEGER NOT NULL,
ID_CIRURGIA INTEGER NOT NULL,
PRIMARY KEY (ID_PACIENTE, ID_CIRURGIA),
FOREIGN KEY (ID_PACIENTE) REFERENCES PACIENTE(ID_PACIENTE),
FOREIGN KEY (ID_CIRURGIA) REFERENCES CIRURGIA(ID_CIRURGIA)
);

CREATE TABLE PRESCRICAO_MEDICAMENTO (
ID_PRESCRICAO INTEGER NOT NULL,
ID_MEDICAMENTO INTEGER NOT NULL,
PRIMARY KEY (ID_PRESCRICAO, ID_MEDICAMENTO),
FOREIGN KEY (ID_PRESCRICAO) REFERENCES PRESCRICAO(ID_PRESCRICAO),
FOREIGN KEY (ID_MEDICAMENTO) REFERENCES MEDICAMENTO(ID_MEDICAMENTO)
);

CREATE TABLE LOG_INTERNACAO (
ID_LOG SERIAL PRIMARY KEY,
ID_INTERNACAO INTEGER,
DATA_MODIFICACAO TIMESTAMP,
USUARIO VARCHAR(50),
STATUS_ANTERIOR VARCHAR(30),
STATUS_NOVO VARCHAR(30)
);

INSERT INTO PESSOA (CPF, NOME_PESSOA, SEXO, DATA_NASCIMENTO, TELEFONE, RUA, CEP) VALUES
('10000000001', 'Ana Silva', 'Feminino', '1971-02-02', '{85980000001,8532000001}', 'Rua Exemplo, 10', '60000001'),
('10000000002', 'Bruno Oliveira', 'Masculino', '1972-03-03', '{85980000002,8532000002}', 'Rua Exemplo, 20', '60000002'),
('10000000003', 'Carla Silva', 'Feminino', '1973-04-04', '{85980000003,8532000003}', 'Rua Exemplo, 30', '60000003'),
('10000000004', 'Daniel Oliveira', 'Masculino', '1974-05-05', '{85980000004,8532000004}', 'Rua Exemplo, 40', '60000004'),
('10000000005', 'Elisa Silva', 'Feminino', '1975-06-06', '{85980000005,8532000005}', 'Rua Exemplo, 50', '60000005'),
('10000000006', 'Felipe Oliveira', 'Masculino', '1976-07-07', '{85980000006,8532000006}', 'Rua Exemplo, 60', '60000006'),
('10000000007', 'Gabriela Silva', 'Feminino', '1977-08-08', '{85980000007,8532000007}', 'Rua Exemplo, 70', '60000007'),
('10000000008', 'Henrique Oliveira', 'Masculino', '1978-09-09', '{85980000008,8532000008}', 'Rua Exemplo, 80', '60000008'),
('10000000009', 'Isabela Silva', 'Feminino', '1979-10-10', '{85980000009,8532000009}', 'Rua Exemplo, 90', '60000009'),
('10000000010', 'Joao Oliveira', 'Masculino', '1980-11-11', '{85980000010,8532000010}', 'Rua Exemplo, 100', '60000010'),
('10000000011', 'Laura Silva', 'Feminino', '1981-12-12', '{85980000011,8532000011}', 'Rua Exemplo, 110', '60000011'),
('10000000012', 'Marcos Oliveira', 'Masculino', '1982-01-13', '{85980000012,8532000012}', 'Rua Exemplo, 120', '60000012'),
('10000000013', 'Natalia Silva', 'Feminino', '1983-02-14', '{85980000013,8532000013}', 'Rua Exemplo, 130', '60000013'),
('10000000014', 'Otavio Oliveira', 'Masculino', '1984-03-15', '{85980000014,8532000014}', 'Rua Exemplo, 140', '60000014'),
('10000000015', 'Patricia Silva', 'Feminino', '1985-04-16', '{85980000015,8532000015}', 'Rua Exemplo, 150', '60000015'),
('10000000016', 'Rafael Oliveira', 'Masculino', '1986-05-17', '{85980000016,8532000016}', 'Rua Exemplo, 160', '60000016'),
('10000000017', 'Sofia Silva', 'Feminino', '1987-06-18', '{85980000017,8532000017}', 'Rua Exemplo, 170', '60000017'),
('10000000018', 'Tiago Oliveira', 'Masculino', '1988-07-19', '{85980000018,8532000018}', 'Rua Exemplo, 180', '60000018'),
('10000000019', 'Vanessa Silva', 'Feminino', '1989-08-20', '{85980000019,8532000019}', 'Rua Exemplo, 190', '60000019'),
('10000000020', 'William Oliveira', 'Masculino', '1990-09-21', '{85980000020,8532000020}', 'Rua Exemplo, 200', '60000020'),
('10000000021', 'Alice Silva', 'Feminino', '1991-10-22', '{85980000021,8532000021}', 'Rua Exemplo, 210', '60000021'),
('10000000022', 'Bernardo Oliveira', 'Masculino', '1992-11-23', '{85980000022,8532000022}', 'Rua Exemplo, 220', '60000022'),
('10000000023', 'Camila Silva', 'Feminino', '1993-12-24', '{85980000023,8532000023}', 'Rua Exemplo, 230', '60000023'),
('10000000024', 'Diego Oliveira', 'Masculino', '1994-01-25', '{85980000024,8532000024}', 'Rua Exemplo, 240', '60000024'),
('10000000025', 'Eduarda Silva', 'Feminino', '1995-02-26', '{85980000025,8532000025}', 'Rua Exemplo, 250', '60000025'),
('10000000026', 'Fernando Oliveira', 'Masculino', '1996-03-27', '{85980000026,8532000026}', 'Rua Exemplo, 260', '60000026'),
('10000000027', 'Giovana Silva', 'Feminino', '1997-04-01', '{85980000027,8532000027}', 'Rua Exemplo, 270', '60000027'),
('10000000028', 'Hugo Oliveira', 'Masculino', '1998-05-02', '{85980000028,8532000028}', 'Rua Exemplo, 280', '60000028'),
('10000000029', 'Iris Silva', 'Feminino', '1999-06-03', '{85980000029,8532000029}', 'Rua Exemplo, 290', '60000029'),
('10000000030', 'Julio Oliveira', 'Masculino', '1970-07-04', '{85980000030,8532000030}', 'Rua Exemplo, 300', '60000030'),
('10000000031', 'Livia Silva', 'Feminino', '1971-08-05', '{85980000031,8532000031}', 'Rua Exemplo, 310', '60000031'),
('10000000032', 'Mateus Oliveira', 'Masculino', '1972-09-06', '{85980000032,8532000032}', 'Rua Exemplo, 320', '60000032'),
('10000000033', 'Nina Silva', 'Feminino', '1973-10-07', '{85980000033,8532000033}', 'Rua Exemplo, 330', '60000033'),
('10000000034', 'Pedro Oliveira', 'Masculino', '1974-11-08', '{85980000034,8532000034}', 'Rua Exemplo, 340', '60000034'),
('10000000035', 'Renata Silva', 'Feminino', '1975-12-09', '{85980000035,8532000035}', 'Rua Exemplo, 350', '60000035'),
('10000000036', 'Samuel Oliveira', 'Masculino', '1976-01-10', '{85980000036,8532000036}', 'Rua Exemplo, 360', '60000036'),
('10000000037', 'Talita Silva', 'Feminino', '1977-02-11', '{85980000037,8532000037}', 'Rua Exemplo, 370', '60000037'),
('10000000038', 'Victor Oliveira', 'Masculino', '1978-03-12', '{85980000038,8532000038}', 'Rua Exemplo, 380', '60000038'),
('10000000039', 'Yasmin Silva', 'Feminino', '1979-04-13', '{85980000039,8532000039}', 'Rua Exemplo, 390', '60000039'),
('10000000040', 'Zeca Oliveira', 'Masculino', '1980-05-14', '{85980000040,8532000040}', 'Rua Exemplo, 400', '60000040');

INSERT INTO CONVENIO (ID_CONVENIO, NOME_CONVENIO, CNPJ) VALUES
('1', 'Vida Plena', '11000000000001'),
('2', 'Saude Total', '11000000000002'),
('3', 'Bem Estar', '11000000000003'),
('4', 'Protecao Medica', '11000000000004'),
('5', 'Cuidar Mais', '11000000000005'),
('6', 'Assistencia Vida', '11000000000006'),
('7', 'Saude Prime', '11000000000007'),
('8', 'Rede Clinica', '11000000000008'),
('9', 'Familia Segura', '11000000000009'),
('10', 'Plano Vital', '11000000000010');

INSERT INTO SETOR (ID_SETOR, NOME_SETOR, TIPO_SETOR) VALUES
('1', 'Clinica Medica', 'Internacao'),
('2', 'Pediatria', 'Internacao'),
('3', 'Cardiologia', 'Especializado'),
('4', 'Ortopedia', 'Especializado'),
('5', 'Neurologia', 'Especializado'),
('6', 'UTI Adulto', 'Intensivo'),
('7', 'UTI Pediatrica', 'Intensivo'),
('8', 'Cirurgia Geral', 'Cirurgico'),
('9', 'Maternidade', 'Internacao'),
('10', 'Emergencia', 'Urgencia');

INSERT INTO MEDICAMENTO (ID_MEDICAMENTO, NOME_MEDICAMENTO, TIPO_MEDICAMENTO) VALUES
('1', 'Paracetamol', 'Analgesico'),
('2', 'Dipirona', 'Analgesico'),
('3', 'Amoxicilina', 'Antibiotico'),
('4', 'Ibuprofeno', 'Anti-inflamatorio'),
('5', 'Omeprazol', 'Protetor gastrico'),
('6', 'Losartana', 'Anti-hipertensivo'),
('7', 'Metformina', 'Antidiabetico'),
('8', 'Loratadina', 'Antialergico'),
('9', 'Azitromicina', 'Antibiotico'),
('10', 'Ondansetrona', 'Antiemetico');

INSERT INTO TIPO_EXAME (ID_TIPOEXAME, NOME_EXAME) VALUES
('1', 'Hemograma'),
('2', 'Glicemia'),
('3', 'Radiografia'),
('4', 'Ultrassonografia'),
('5', 'Tomografia'),
('6', 'Ressonancia'),
('7', 'Eletrocardiograma'),
('8', 'Urocultura'),
('9', 'Creatinina'),
('10', 'Colesterol');

INSERT INTO EQUIPE_MEDICA (ID_EQUIPE, NOME_EQUIPE) VALUES
('1', 'Equipe 01'),
('2', 'Equipe 02'),
('3', 'Equipe 03'),
('4', 'Equipe 04'),
('5', 'Equipe 05'),
('6', 'Equipe 06'),
('7', 'Equipe 07'),
('8', 'Equipe 08'),
('9', 'Equipe 09'),
('10', 'Equipe 10');

INSERT INTO QUARTO (NUMERO_QUARTO, CAPACIDADE, TIPO_QUARTO, STATUS, ID_SETOR) VALUES
('101', '2', 'Enfermaria', 'Disponivel', '1'),
('102', '2', 'Enfermaria', 'Ocupado', '2'),
('103', '1', 'Individual', 'Disponivel', '3'),
('104', '2', 'Enfermaria', 'Ocupado', '4'),
('105', '2', 'Enfermaria', 'Disponivel', '5'),
('106', '1', 'Individual', 'Ocupado', '6'),
('107', '2', 'Enfermaria', 'Disponivel', '7'),
('108', '2', 'Enfermaria', 'Ocupado', '8'),
('109', '1', 'Individual', 'Disponivel', '9'),
('110', '2', 'Enfermaria', 'Ocupado', '10');

INSERT INTO LEITO (NUMERO_LEITO, TIPO_LEITO, STATUS, NUMERO_QUARTO) VALUES
('201', 'Hospitalar', 'Disponivel', '101'),
('202', 'Hospitalar', 'Ocupado', '102'),
('203', 'Hospitalar', 'Disponivel', '103'),
('204', 'Hospitalar', 'Ocupado', '104'),
('205', 'Hospitalar', 'Disponivel', '105'),
('206', 'UTI', 'Ocupado', '106'),
('207', 'UTI', 'Disponivel', '107'),
('208', 'Hospitalar', 'Ocupado', '108'),
('209', 'Hospitalar', 'Disponivel', '109'),
('210', 'Hospitalar', 'Ocupado', '110');

INSERT INTO SALA_CIRURGICA (ID_SALACIRURGICA, NUMERO_SALA, ID_SETOR) VALUES
('1', '301', '8'),
('2', '302', '8'),
('3', '303', '8'),
('4', '304', '8'),
('5', '305', '8'),
('6', '306', '4'),
('7', '307', '4'),
('8', '308', '4'),
('9', '309', '4'),
('10', '310', '4');

INSERT INTO PACIENTE (CPF, NOME_PESSOA, SEXO, DATA_NASCIMENTO, TELEFONE, RUA, CEP, ID_PACIENTE, ID_CONSULTA, ID_INTERNACAO) VALUES
('10000000001', 'Ana Silva', 'Feminino', '1971-02-02', '{85980000001,8532000001}', 'Rua Exemplo, 10', '60000001', '1', '1', '1'),
('10000000002', 'Bruno Oliveira', 'Masculino', '1972-03-03', '{85980000002,8532000002}', 'Rua Exemplo, 20', '60000002', '2', '2', '2'),
('10000000003', 'Carla Silva', 'Feminino', '1973-04-04', '{85980000003,8532000003}', 'Rua Exemplo, 30', '60000003', '3', '3', '3'),
('10000000004', 'Daniel Oliveira', 'Masculino', '1974-05-05', '{85980000004,8532000004}', 'Rua Exemplo, 40', '60000004', '4', '4', '4'),
('10000000005', 'Elisa Silva', 'Feminino', '1975-06-06', '{85980000005,8532000005}', 'Rua Exemplo, 50', '60000005', '5', '5', '5'),
('10000000006', 'Felipe Oliveira', 'Masculino', '1976-07-07', '{85980000006,8532000006}', 'Rua Exemplo, 60', '60000006', '6', '6', '6'),
('10000000007', 'Gabriela Silva', 'Feminino', '1977-08-08', '{85980000007,8532000007}', 'Rua Exemplo, 70', '60000007', '7', '7', '7'),
('10000000008', 'Henrique Oliveira', 'Masculino', '1978-09-09', '{85980000008,8532000008}', 'Rua Exemplo, 80', '60000008', '8', '8', '8'),
('10000000009', 'Isabela Silva', 'Feminino', '1979-10-10', '{85980000009,8532000009}', 'Rua Exemplo, 90', '60000009', '9', '9', '9'),
('10000000010', 'Joao Oliveira', 'Masculino', '1980-11-11', '{85980000010,8532000010}', 'Rua Exemplo, 100', '60000010', '10', '10', '10');

INSERT INTO FUNCIONARIO (CPF, NOME_PESSOA, SEXO, DATA_NASCIMENTO, TELEFONE, RUA, CEP, ID_FUNCIONARIO, SALARIO, DATA_ADMISSAO) VALUES
('10000000021', 'Alice Silva', 'Feminino', '1991-10-22', '{85980000021,8532000021}', 'Rua Exemplo, 210', '60000021', '1', '9500.00', '2020-02-10'),
('10000000022', 'Bernardo Oliveira', 'Masculino', '1992-11-23', '{85980000022,8532000022}', 'Rua Exemplo, 220', '60000022', '2', '9500.00', '2020-03-10'),
('10000000023', 'Camila Silva', 'Feminino', '1993-12-24', '{85980000023,8532000023}', 'Rua Exemplo, 230', '60000023', '3', '9500.00', '2020-04-10'),
('10000000024', 'Diego Oliveira', 'Masculino', '1994-01-25', '{85980000024,8532000024}', 'Rua Exemplo, 240', '60000024', '4', '9500.00', '2020-05-10'),
('10000000025', 'Eduarda Silva', 'Feminino', '1995-02-26', '{85980000025,8532000025}', 'Rua Exemplo, 250', '60000025', '5', '9500.00', '2020-06-10'),
('10000000026', 'Fernando Oliveira', 'Masculino', '1996-03-27', '{85980000026,8532000026}', 'Rua Exemplo, 260', '60000026', '6', '9500.00', '2020-07-10'),
('10000000027', 'Giovana Silva', 'Feminino', '1997-04-01', '{85980000027,8532000027}', 'Rua Exemplo, 270', '60000027', '7', '9500.00', '2020-08-10'),
('10000000028', 'Hugo Oliveira', 'Masculino', '1998-05-02', '{85980000028,8532000028}', 'Rua Exemplo, 280', '60000028', '8', '9500.00', '2020-09-10'),
('10000000029', 'Iris Silva', 'Feminino', '1999-06-03', '{85980000029,8532000029}', 'Rua Exemplo, 290', '60000029', '9', '9500.00', '2020-10-10'),
('10000000030', 'Julio Oliveira', 'Masculino', '1970-07-04', '{85980000030,8532000030}', 'Rua Exemplo, 300', '60000030', '10', '9500.00', '2020-11-10'),
('10000000031', 'Livia Silva', 'Feminino', '1971-08-05', '{85980000031,8532000031}', 'Rua Exemplo, 310', '60000031', '11', '4900.00', '2020-12-10'),
('10000000032', 'Mateus Oliveira', 'Masculino', '1972-09-06', '{85980000032,8532000032}', 'Rua Exemplo, 320', '60000032', '12', '4900.00', '2020-01-10'),
('10000000033', 'Nina Silva', 'Feminino', '1973-10-07', '{85980000033,8532000033}', 'Rua Exemplo, 330', '60000033', '13', '4900.00', '2020-02-10'),
('10000000034', 'Pedro Oliveira', 'Masculino', '1974-11-08', '{85980000034,8532000034}', 'Rua Exemplo, 340', '60000034', '14', '4900.00', '2020-03-10'),
('10000000035', 'Renata Silva', 'Feminino', '1975-12-09', '{85980000035,8532000035}', 'Rua Exemplo, 350', '60000035', '15', '4900.00', '2020-04-10'),
('10000000036', 'Samuel Oliveira', 'Masculino', '1976-01-10', '{85980000036,8532000036}', 'Rua Exemplo, 360', '60000036', '16', '4900.00', '2020-05-10'),
('10000000037', 'Talita Silva', 'Feminino', '1977-02-11', '{85980000037,8532000037}', 'Rua Exemplo, 370', '60000037', '17', '4900.00', '2020-06-10'),
('10000000038', 'Victor Oliveira', 'Masculino', '1978-03-12', '{85980000038,8532000038}', 'Rua Exemplo, 380', '60000038', '18', '4900.00', '2020-07-10'),
('10000000039', 'Yasmin Silva', 'Feminino', '1979-04-13', '{85980000039,8532000039}', 'Rua Exemplo, 390', '60000039', '19', '4900.00', '2020-08-10'),
('10000000040', 'Zeca Oliveira', 'Masculino', '1980-05-14', '{85980000040,8532000040}', 'Rua Exemplo, 400', '60000040', '20', '4900.00', '2020-09-10');

INSERT INTO MEDICO (CPF, NOME_PESSOA, SEXO, DATA_NASCIMENTO, TELEFONE, RUA, CEP, ID_FUNCIONARIO, SALARIO, DATA_ADMISSAO, CRM) VALUES
('10000000021', 'Alice Silva', 'Feminino', '1991-10-22', '{85980000021,8532000021}', 'Rua Exemplo, 210', '60000021', '1', '9500.00', '2020-02-10', 'CRM-CE-10001'),
('10000000022', 'Bernardo Oliveira', 'Masculino', '1992-11-23', '{85980000022,8532000022}', 'Rua Exemplo, 220', '60000022', '2', '9500.00', '2020-03-10', 'CRM-CE-10002'),
('10000000023', 'Camila Silva', 'Feminino', '1993-12-24', '{85980000023,8532000023}', 'Rua Exemplo, 230', '60000023', '3', '9500.00', '2020-04-10', 'CRM-CE-10003'),
('10000000024', 'Diego Oliveira', 'Masculino', '1994-01-25', '{85980000024,8532000024}', 'Rua Exemplo, 240', '60000024', '4', '9500.00', '2020-05-10', 'CRM-CE-10004'),
('10000000025', 'Eduarda Silva', 'Feminino', '1995-02-26', '{85980000025,8532000025}', 'Rua Exemplo, 250', '60000025', '5', '9500.00', '2020-06-10', 'CRM-CE-10005'),
('10000000026', 'Fernando Oliveira', 'Masculino', '1996-03-27', '{85980000026,8532000026}', 'Rua Exemplo, 260', '60000026', '6', '9500.00', '2020-07-10', 'CRM-CE-10006'),
('10000000027', 'Giovana Silva', 'Feminino', '1997-04-01', '{85980000027,8532000027}', 'Rua Exemplo, 270', '60000027', '7', '9500.00', '2020-08-10', 'CRM-CE-10007'),
('10000000028', 'Hugo Oliveira', 'Masculino', '1998-05-02', '{85980000028,8532000028}', 'Rua Exemplo, 280', '60000028', '8', '9500.00', '2020-09-10', 'CRM-CE-10008'),
('10000000029', 'Iris Silva', 'Feminino', '1999-06-03', '{85980000029,8532000029}', 'Rua Exemplo, 290', '60000029', '9', '9500.00', '2020-10-10', 'CRM-CE-10009'),
('10000000030', 'Julio Oliveira', 'Masculino', '1970-07-04', '{85980000030,8532000030}', 'Rua Exemplo, 300', '60000030', '10', '9500.00', '2020-11-10', 'CRM-CE-10010');

INSERT INTO ENFERMEIRO (CPF, NOME_PESSOA, SEXO, DATA_NASCIMENTO, TELEFONE, RUA, CEP, ID_FUNCIONARIO, SALARIO, DATA_ADMISSAO, COREN) VALUES
('10000000031', 'Livia Silva', 'Feminino', '1971-08-05', '{85980000031,8532000031}', 'Rua Exemplo, 310', '60000031', '11', '4900.00', '2020-12-10', 'COREN-CE-20011'),
('10000000032', 'Mateus Oliveira', 'Masculino', '1972-09-06', '{85980000032,8532000032}', 'Rua Exemplo, 320', '60000032', '12', '4900.00', '2020-01-10', 'COREN-CE-20012'),
('10000000033', 'Nina Silva', 'Feminino', '1973-10-07', '{85980000033,8532000033}', 'Rua Exemplo, 330', '60000033', '13', '4900.00', '2020-02-10', 'COREN-CE-20013'),
('10000000034', 'Pedro Oliveira', 'Masculino', '1974-11-08', '{85980000034,8532000034}', 'Rua Exemplo, 340', '60000034', '14', '4900.00', '2020-03-10', 'COREN-CE-20014'),
('10000000035', 'Renata Silva', 'Feminino', '1975-12-09', '{85980000035,8532000035}', 'Rua Exemplo, 350', '60000035', '15', '4900.00', '2020-04-10', 'COREN-CE-20015'),
('10000000036', 'Samuel Oliveira', 'Masculino', '1976-01-10', '{85980000036,8532000036}', 'Rua Exemplo, 360', '60000036', '16', '4900.00', '2020-05-10', 'COREN-CE-20016'),
('10000000037', 'Talita Silva', 'Feminino', '1977-02-11', '{85980000037,8532000037}', 'Rua Exemplo, 370', '60000037', '17', '4900.00', '2020-06-10', 'COREN-CE-20017'),
('10000000038', 'Victor Oliveira', 'Masculino', '1978-03-12', '{85980000038,8532000038}', 'Rua Exemplo, 380', '60000038', '18', '4900.00', '2020-07-10', 'COREN-CE-20018'),
('10000000039', 'Yasmin Silva', 'Feminino', '1979-04-13', '{85980000039,8532000039}', 'Rua Exemplo, 390', '60000039', '19', '4900.00', '2020-08-10', 'COREN-CE-20019'),
('10000000040', 'Zeca Oliveira', 'Masculino', '1980-05-14', '{85980000040,8532000040}', 'Rua Exemplo, 400', '60000040', '20', '4900.00', '2020-09-10', 'COREN-CE-20020');

INSERT INTO ACOMPANHANTE (CPF, NOME_PESSOA, SEXO, DATA_NASCIMENTO, TELEFONE, RUA, CEP, ID_ACOMPANHANTE, ID_PACIENTE) VALUES
('10000000011', 'Laura Silva', 'Feminino', '1981-12-12', '{85980000011,8532000011}', 'Rua Exemplo, 110', '60000011', '1', '1'),
('10000000012', 'Marcos Oliveira', 'Masculino', '1982-01-13', '{85980000012,8532000012}', 'Rua Exemplo, 120', '60000012', '2', '2'),
('10000000013', 'Natalia Silva', 'Feminino', '1983-02-14', '{85980000013,8532000013}', 'Rua Exemplo, 130', '60000013', '3', '3'),
('10000000014', 'Otavio Oliveira', 'Masculino', '1984-03-15', '{85980000014,8532000014}', 'Rua Exemplo, 140', '60000014', '4', '4'),
('10000000015', 'Patricia Silva', 'Feminino', '1985-04-16', '{85980000015,8532000015}', 'Rua Exemplo, 150', '60000015', '5', '5'),
('10000000016', 'Rafael Oliveira', 'Masculino', '1986-05-17', '{85980000016,8532000016}', 'Rua Exemplo, 160', '60000016', '6', '6'),
('10000000017', 'Sofia Silva', 'Feminino', '1987-06-18', '{85980000017,8532000017}', 'Rua Exemplo, 170', '60000017', '7', '7'),
('10000000018', 'Tiago Oliveira', 'Masculino', '1988-07-19', '{85980000018,8532000018}', 'Rua Exemplo, 180', '60000018', '8', '8'),
('10000000019', 'Vanessa Silva', 'Feminino', '1989-08-20', '{85980000019,8532000019}', 'Rua Exemplo, 190', '60000019', '9', '9'),
('10000000020', 'William Oliveira', 'Masculino', '1990-09-21', '{85980000020,8532000020}', 'Rua Exemplo, 200', '60000020', '10', '10');

INSERT INTO PRONTUARIO (ID_PRONTUARIO, DATA_CRIACAO, HISTORICO_CLINICO, OBSERVACOES, ID_PACIENTE) VALUES
('1', '2026-01-02', 'Historico clinico ficticio do paciente 1', 'Sem alergias relatadas', '1'),
('2', '2026-01-03', 'Historico clinico ficticio do paciente 2', 'Acompanhar evolucao', '2'),
('3', '2026-01-04', 'Historico clinico ficticio do paciente 3', 'Sem alergias relatadas', '3'),
('4', '2026-01-05', 'Historico clinico ficticio do paciente 4', 'Acompanhar evolucao', '4'),
('5', '2026-01-06', 'Historico clinico ficticio do paciente 5', 'Sem alergias relatadas', '5'),
('6', '2026-01-07', 'Historico clinico ficticio do paciente 6', 'Acompanhar evolucao', '6'),
('7', '2026-01-08', 'Historico clinico ficticio do paciente 7', 'Sem alergias relatadas', '7'),
('8', '2026-01-09', 'Historico clinico ficticio do paciente 8', 'Acompanhar evolucao', '8'),
('9', '2026-01-10', 'Historico clinico ficticio do paciente 9', 'Sem alergias relatadas', '9'),
('10', '2026-01-11', 'Historico clinico ficticio do paciente 10', 'Acompanhar evolucao', '10');

INSERT INTO INTERNACAO (ID_INTERNACAO, DATA_ENTRADA, DATA_ALTA, RESUMO_ALTA, STATUS, TIPO, ID_PACIENTE, ID_LEITO, ID_CONVENIO) VALUES
('1', '2026-09-01', '2026-09-03', 'Alta clinica sem intercorrencias', 'Alta', 'Clinica', '1', '201', '1'),
('3', '2026-09-03', '2026-09-05', 'Alta clinica sem intercorrencias', 'Alta', 'Clinica', '3', '203', '3'),
('4', '2026-09-04', NULL, NULL, 'Ativa', 'Clinica', '4', '204', '4'),
('5', '2026-09-05', '2026-09-07', 'Alta clinica sem intercorrencias', 'Alta', 'Clinica', '5', '205', '5'),
('6', '2026-09-06', NULL, NULL, 'Ativa', 'Clinica', '6', '206', '6'),
('7', '2026-09-07', '2026-09-09', 'Alta clinica sem intercorrencias', 'Alta', 'Clinica', '7', '207', '7'),
('8', '2026-09-08', NULL, NULL, 'Ativa', 'Clinica', '8', '208', '8'),
('9', '2026-09-09', '2026-09-11', 'Alta clinica sem intercorrencias', 'Alta', 'Clinica', '9', '209', '9'),
('10', '2026-09-10', NULL, NULL, 'Ativa', 'Clinica', '10', '210', '10'),
('2', '2026-09-02', NULL, NULL, 'Alta', 'Clinica', '2', '202', '2');

INSERT INTO CONSULTA (ID_CONSULTA, MODALIDADE, STATUS, DATA_CONSULTA, HORA_CONSULTA, ID_PACIENTE, ID_MEDICO) VALUES
('2', 'Teleconsulta', 'Realizada', '2026-08-03', '10:00:00', '2', '2'),
('3', 'Presencial', 'Realizada', '2026-08-04', '11:00:00', '3', '3'),
('4', 'Teleconsulta', 'Realizada', '2026-08-05', '12:00:00', '4', '4'),
('5', 'Presencial', 'Realizada', '2026-08-06', '13:00:00', '5', '5'),
('6', 'Teleconsulta', 'Realizada', '2026-08-07', '14:00:00', '6', '6'),
('7', 'Presencial', 'Realizada', '2026-08-08', '15:00:00', '7', '7'),
('8', 'Teleconsulta', 'Realizada', '2026-08-09', '16:00:00', '8', '8'),
('9', 'Presencial', 'Realizada', '2026-08-10', '17:00:00', '9', '9'),
('10', 'Teleconsulta', 'Realizada', '2026-08-11', '18:00:00', '10', '10'),
('1', 'Presencial', 'Cancelada', '2026-08-02', '09:00:00', '1', '1');

INSERT INTO CIRURGIA (ID_CIRURGIA, TIPO_CIRURGIA, DATA_CIRURGIA, HORA_INICIO, HORA_TERMINO, CLASSIFICACAO, ID_EQUIPE, ID_SALACIRURGICA) VALUES
('1', 'Apendicectomia', '2026-09-02', '08:00:00', '09:30:00', 'Eletiva', '1', '1'),
('2', 'Hernioplastia', '2026-09-03', '08:00:00', '09:30:00', 'Eletiva', '2', '2'),
('3', 'Colecistectomia', '2026-09-04', '08:00:00', '09:30:00', 'Eletiva', '3', '3'),
('4', 'Artroscopia', '2026-09-05', '08:00:00', '09:30:00', 'Eletiva', '4', '4'),
('5', 'Biopsia', '2026-09-06', '08:00:00', '09:30:00', 'Eletiva', '5', '5'),
('6', 'Amigdalectomia', '2026-09-07', '08:00:00', '09:30:00', 'Eletiva', '6', '6'),
('7', 'Catarata', '2026-09-08', '08:00:00', '09:30:00', 'Eletiva', '7', '7'),
('8', 'Histeroscopia', '2026-09-09', '08:00:00', '09:30:00', 'Eletiva', '8', '8'),
('9', 'Septoplastia', '2026-09-10', '08:00:00', '09:30:00', 'Eletiva', '9', '9'),
('10', 'Excisao de cisto', '2026-09-11', '08:00:00', '09:30:00', 'Eletiva', '10', '10');

INSERT INTO PRESCRICAO (ID_PRESCRICAO, DATA_EMISSAO, DATA_VALIDADE, OBSERVACOES, ID_CONSULTA) VALUES
('1', '2026-08-02', '2026-09-02', 'Seguir orientacao medica', '1'),
('2', '2026-08-03', '2026-09-03', 'Seguir orientacao medica', '2'),
('3', '2026-08-04', '2026-09-04', 'Seguir orientacao medica', '3'),
('4', '2026-08-05', '2026-09-05', 'Seguir orientacao medica', '4'),
('5', '2026-08-06', '2026-09-06', 'Seguir orientacao medica', '5'),
('6', '2026-08-07', '2026-09-07', 'Seguir orientacao medica', '6'),
('7', '2026-08-08', '2026-09-08', 'Seguir orientacao medica', '7'),
('8', '2026-08-09', '2026-09-09', 'Seguir orientacao medica', '8'),
('9', '2026-08-10', '2026-09-10', 'Seguir orientacao medica', '9'),
('10', '2026-08-11', '2026-09-11', 'Seguir orientacao medica', '10');

INSERT INTO EXAME (ID_EXAME, DATA_SOLICITACAO, DATA_REALIZACAO, RESULTADO, SITUACAO, ID_CONSULTA, ID_TIPOEXAME) VALUES
('1', '2026-08-02', '2026-08-04', 'Resultado ficticio para fins academicos', 'Concluido', '1', '1'),
('2', '2026-08-03', '2026-08-05', 'Resultado ficticio para fins academicos', 'Concluido', '2', '2'),
('3', '2026-08-04', '2026-08-06', 'Resultado ficticio para fins academicos', 'Concluido', '3', '3'),
('4', '2026-08-05', '2026-08-07', 'Resultado ficticio para fins academicos', 'Concluido', '4', '4'),
('5', '2026-08-06', '2026-08-08', 'Resultado ficticio para fins academicos', 'Concluido', '5', '5'),
('6', '2026-08-07', '2026-08-09', 'Resultado ficticio para fins academicos', 'Concluido', '6', '6'),
('7', '2026-08-08', '2026-08-10', 'Resultado ficticio para fins academicos', 'Concluido', '7', '7'),
('8', '2026-08-09', '2026-08-11', 'Resultado ficticio para fins academicos', 'Concluido', '8', '8'),
('9', '2026-08-10', '2026-08-12', 'Resultado ficticio para fins academicos', 'Concluido', '9', '9'),
('10', '2026-08-11', '2026-08-13', 'Resultado ficticio para fins academicos', 'Concluido', '10', '10');

INSERT INTO PACIENTE_CONVENIO (ID_PACIENTE, ID_CONVENIO, NUM_CARTEIRA, VALIDADE) VALUES
('1', '1', 'CARTEIRA-00001', '2027-12-31'),
('2', '2', 'CARTEIRA-00002', '2027-12-31'),
('3', '3', 'CARTEIRA-00003', '2027-12-31'),
('4', '4', 'CARTEIRA-00004', '2027-12-31'),
('5', '5', 'CARTEIRA-00005', '2027-12-31'),
('6', '6', 'CARTEIRA-00006', '2027-12-31'),
('7', '7', 'CARTEIRA-00007', '2027-12-31'),
('8', '8', 'CARTEIRA-00008', '2027-12-31'),
('9', '9', 'CARTEIRA-00009', '2027-12-31'),
('10', '10', 'CARTEIRA-00010', '2027-12-31');

INSERT INTO COMPOSICAO (ID_FUNCIONARIO, ID_EQUIPE, FUNCAO) VALUES
('1', '1', 'Medico responsavel'),
('2', '2', 'Medico responsavel'),
('3', '3', 'Medico responsavel'),
('4', '4', 'Medico responsavel'),
('5', '5', 'Medico responsavel'),
('6', '6', 'Medico responsavel'),
('7', '7', 'Medico responsavel'),
('8', '8', 'Medico responsavel'),
('9', '9', 'Medico responsavel'),
('10', '10', 'Medico responsavel'),
('11', '1', 'Enfermeiro assistencial'),
('12', '2', 'Enfermeiro assistencial'),
('13', '3', 'Enfermeiro assistencial'),
('14', '4', 'Enfermeiro assistencial'),
('15', '5', 'Enfermeiro assistencial'),
('16', '6', 'Enfermeiro assistencial'),
('17', '7', 'Enfermeiro assistencial'),
('18', '8', 'Enfermeiro assistencial'),
('19', '9', 'Enfermeiro assistencial'),
('20', '10', 'Enfermeiro assistencial');

INSERT INTO SUBMETE_SE (ID_PACIENTE, ID_CIRURGIA) VALUES
('1', '1'),
('2', '2'),
('3', '3'),
('4', '4'),
('5', '5'),
('6', '6'),
('7', '7'),
('8', '8'),
('9', '9'),
('10', '10');

INSERT INTO PRESCRICAO_MEDICAMENTO (ID_PRESCRICAO, ID_MEDICAMENTO) VALUES
('1', '1'),
('2', '2'),
('3', '3'),
('4', '4'),
('5', '5'),
('6', '6'),
('7', '7'),
('8', '8'),
('9', '9'),
('10', '10');

INSERT INTO LOG_INTERNACAO (DATA_MODIFICACAO, USUARIO, STATUS_ANTERIOR, STATUS_NOVO) VALUES
('2026-12-01 08:48:42.816058', 'postgres', 'Ativa', 'Alta');

ALTER TABLE PACIENTE ADD FOREIGN KEY (ID_CONSULTA) REFERENCES CONSULTA(ID_CONSULTA);

ALTER TABLE PACIENTE ADD FOREIGN KEY (ID_INTERNACAO) REFERENCES INTERNACAO(ID_INTERNACAO);

-------------------------------------------------

CREATE OR REPLACE VIEW VW_RESUMO_PACIENTES AS
SELECT
    p.ID_PACIENTE,
    p.NOME_PESSOA AS PACIENTE,
    COALESCE(c.TOTAL_CONSULTAS, 0) AS TOTAL_CONSULTAS,
    c.ULTIMA_CONSULTA,
    COALESCE(ex.TOTAL_EXAMES, 0) AS TOTAL_EXAMES,
    COALESCE(i.INTERNACOES_ATIVAS, 0) AS INTERNACOES_ATIVAS,
    COALESCE(ci.TOTAL_CIRURGIAS, 0) AS TOTAL_CIRURGIAS
FROM PACIENTE AS p
LEFT OUTER JOIN (
    SELECT
        ID_PACIENTE,
        COUNT(*) AS TOTAL_CONSULTAS,
        MAX(DATA_CONSULTA) AS ULTIMA_CONSULTA
    FROM CONSULTA
    GROUP BY ID_PACIENTE
) AS c ON c.ID_PACIENTE = p.ID_PACIENTE
LEFT OUTER JOIN (
    SELECT
        c2.ID_PACIENTE,
        COUNT(ex2.ID_EXAME) AS TOTAL_EXAMES
    FROM CONSULTA AS c2
    INNER JOIN EXAME AS ex2 ON ex2.ID_CONSULTA = c2.ID_CONSULTA
    GROUP BY c2.ID_PACIENTE
) AS ex ON ex.ID_PACIENTE = p.ID_PACIENTE
LEFT OUTER JOIN (
    SELECT
        ID_PACIENTE,
        COUNT(*) AS INTERNACOES_ATIVAS
    FROM INTERNACAO
    WHERE STATUS = 'Ativa'
    GROUP BY ID_PACIENTE
) AS i ON i.ID_PACIENTE = p.ID_PACIENTE
LEFT OUTER JOIN (
    SELECT
        ID_PACIENTE,
        COUNT(DISTINCT ID_CIRURGIA) AS TOTAL_CIRURGIAS
    FROM SUBMETE_SE
    GROUP BY ID_PACIENTE
) AS ci ON ci.ID_PACIENTE = p.ID_PACIENTE;

-------------------------------------------------

CREATE PROCEDURE ATUALIZAR_STATUS_CONSULTA(p_id_consulta INTEGER, p_novo_status VARCHAR)
LANGUAGE plpgsql
AS $$
BEGIN

    UPDATE CONSULTA
    SET STATUS = p_novo_status
    WHERE ID_CONSULTA = p_id_consulta;

END;
$$;

-------------------------------------------------

CREATE FUNCTION FUNC_LOG_INTERNACAO() RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN

    INSERT INTO LOG_INTERNACAO
    (ID_INTERNACAO, DATA_MODIFICACAO, USUARIO, STATUS_ANTERIOR, STATUS_NOVO)
    VALUES
    (OLD.ID_INTERNACAO, NOW(), USER, OLD.STATUS, NEW.STATUS);

    RETURN NEW;

END;
$$;

CREATE TRIGGER TG_LOG_INTERNACAO
AFTER UPDATE OF STATUS ON INTERNACAO
FOR EACH ROW
WHEN (OLD.STATUS IS DISTINCT FROM NEW.STATUS)
EXECUTE FUNCTION FUNC_LOG_INTERNACAO();

-------------------------------------------------

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'admin_hospital') THEN
        CREATE ROLE admin_hospital;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'leitura_hospital') THEN
        CREATE ROLE leitura_hospital;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'usuario_admin') THEN
        CREATE ROLE usuario_admin LOGIN PASSWORD '123' IN ROLE admin_hospital;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'usuario_leitura') THEN
        CREATE ROLE usuario_leitura LOGIN PASSWORD '321' IN ROLE leitura_hospital;
    END IF;
END
$$;

DO $$
BEGIN
    EXECUTE format('GRANT ALL ON DATABASE %I TO admin_hospital', current_database());
    EXECUTE format('GRANT CONNECT ON DATABASE %I TO leitura_hospital', current_database());
END
$$;

GRANT ALL ON SCHEMA public TO admin_hospital;

GRANT USAGE ON SCHEMA public TO leitura_hospital;

GRANT ALL ON CONVENIO, SETOR, MEDICAMENTO, QUARTO, LEITO, SALA_CIRURGICA, EQUIPE_MEDICA, TIPO_EXAME, PESSOA, PACIENTE, ACOMPANHANTE, FUNCIONARIO, MEDICO, ENFERMEIRO, PRONTUARIO, PACIENTE_CONVENIO, COMPOSICAO, INTERNACAO, CONSULTA, CIRURGIA, SUBMETE_SE, PRESCRICAO, PRESCRICAO_MEDICAMENTO, EXAME, LOG_INTERNACAO, VW_RESUMO_PACIENTES TO admin_hospital;

GRANT SELECT ON CONVENIO, SETOR, MEDICAMENTO, QUARTO, LEITO, SALA_CIRURGICA, EQUIPE_MEDICA, TIPO_EXAME, PESSOA, PACIENTE, ACOMPANHANTE, FUNCIONARIO, MEDICO, ENFERMEIRO, PRONTUARIO, PACIENTE_CONVENIO, COMPOSICAO, INTERNACAO, CONSULTA, CIRURGIA, SUBMETE_SE, PRESCRICAO, PRESCRICAO_MEDICAMENTO, EXAME, LOG_INTERNACAO, VW_RESUMO_PACIENTES TO leitura_hospital;

GRANT ALL ON SEQUENCE LOG_INTERNACAO_ID_LOG_SEQ TO admin_hospital;

REVOKE EXECUTE ON PROCEDURE ATUALIZAR_STATUS_CONSULTA(INTEGER, VARCHAR) FROM PUBLIC;

GRANT EXECUTE ON PROCEDURE ATUALIZAR_STATUS_CONSULTA(INTEGER, VARCHAR) TO admin_hospital;

