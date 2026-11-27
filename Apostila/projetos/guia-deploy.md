Uma aplicação que só roda no computador de alguém da equipe não pode ser usada pela instituição. O **PythonAnywhere** hospeda aplicações Flask de graça, num endereço como `seuusuario.pythonanywhere.com`, e é o destino recomendado para os três projetos.

O site é todo em inglês e boa parte do trabalho acontece num **terminal Linux**. Este guia explica cada tela, cada botão e cada comando, e mostra um deploy completo de um projeto Flask típico, do zero até o endereço no ar.

<!-- VIDEO-DEPLOY: o vídeo do passo a passo entra aqui -->

> **Dica**
> Publiquem **cedo**, com uma única página "Olá" assim que o projeto existir. Descobrir um problema de deploy na véspera da apresentação é muito pior que descobri-lo na primeira semana.

## O projeto de exemplo

Todo o guia usa o **Mural de recados**, um projeto pequeno com a mesma estrutura recomendada no guia "Stack recomendada": rotas Flask, templates, CSS e banco SQLite.

[Baixar o projeto de exemplo (mural-flask-exemplo.zip)](/downloads/mural-flask-exemplo.zip)

```text
mural/
├── app.py              ← cria o Flask e define as rotas
├── db.py               ← funções que conversam com o SQLite
├── schema.sql          ← CREATE TABLE das tabelas
├── requirements.txt    ← lista de pacotes que o servidor precisa instalar
├── .env.exemplo        ← modelo do arquivo de segredos (sem o segredo real)
├── .gitignore          ← o que NUNCA sobe para o GitHub nem para o servidor
├── README.md
├── templates/
│   ├── base.html
│   ├── lista.html
│   └── formulario.html
└── static/
    └── style.css
```

Se o projeto de vocês tem essa cara, todos os passos abaixo funcionam trocando apenas os nomes.

## Parte 1: preparar a pasta no seu computador

O servidor do PythonAnywhere é **outro computador**, com outro sistema (Linux), outras pastas e outro Python. O que funciona "na minha máquina" só funciona lá se o projeto não depender de nada que exista apenas na sua máquina.

### O que vai e o que fica de fora

| Item | Vai para o servidor? | Por quê |
| --- | --- | --- |
| `app.py`, `db.py`, outros `.py` | ✅ Sim | É o código da aplicação |
| `templates/` e `static/` | ✅ Sim | Telas, CSS, imagens e JavaScript |
| `schema.sql` | ✅ Sim | Permite criar o banco do zero no servidor |
| `requirements.txt` | ✅ Sim | Diz ao servidor quais pacotes instalar |
| `.env.exemplo` | ✅ Sim | Mostra quais segredos existem, sem os valores |
| `.venv/` (ou `venv/`) | ❌ **Não** | É feita para Windows e pesa dezenas de MB; no servidor criamos outra |
| `.env` | ❌ **Não** | Tem a `SECRET_KEY` e chaves de API; quem publica segredos no GitHub perde o controle deles |
| `dados.db` (ou outro `.db`) | ❌ **Não** | O banco do servidor terá os dados reais; o seu tem dados de teste |
| `__pycache__/`, `*.pyc` | ❌ Não | Lixo gerado automaticamente pelo Python |
| `.vscode/`, `.idea/` | ❌ Não | Configurações do seu editor |

O arquivo `.gitignore` do exemplo já faz essa separação. Copiem-no para o projeto de vocês:

```text
.venv/
venv/
.env
*.db
__pycache__/
*.pyc
.vscode/
.idea/
```

> **Erro comum**
> Colocar o `.env` no `.gitignore` **depois** de já ter feito um commit com ele. O Git continua guardando o arquivo no histórico. Se isso aconteceu, troquem a `SECRET_KEY` e as chaves de API, e removam o arquivo do Git com `git rm --cached .env`.

### Checklist antes de publicar

Confiram no projeto local:

- [ ] O código está num repositório no **GitHub** e o último commit foi enviado (`git push`).
- [ ] `requirements.txt` existe e lista os pacotes com versão. Gerem com a `.venv` ativa: `pip freeze > requirements.txt`.
- [ ] `.gitignore` inclui `.env`, `.venv/` e `*.db`.
- [ ] Segredos são lidos do `.env` com `os.environ.get(...)`, nunca escritos direto no código.
- [ ] Existe um `schema.sql` (ou `CREATE TABLE IF NOT EXISTS` no código) para criar as tabelas do zero.
- [ ] Caminhos de arquivo são montados a partir da pasta do projeto, não da "pasta atual" (veja abaixo).
- [ ] O `app.run(debug=True)` está **dentro** do `if __name__ == "__main__":`.

### Caminhos de arquivo: o erro número 1

No seu computador você roda `python app.py` de dentro da pasta do projeto, então `"dados.db"` encontra o arquivo. No servidor, a aplicação é iniciada de **outra pasta**, e o mesmo `"dados.db"` cria um banco vazio em outro lugar. O sintoma é `no such table`.

```python
# ❌ Depende da pasta atual
conexao = sqlite3.connect("dados.db")

# ✅ Sempre relativo à pasta onde está este arquivo .py
from pathlib import Path
PASTA = Path(__file__).resolve().parent
conexao = sqlite3.connect(PASTA / "dados.db")
```

Vale o mesmo para abrir JSON, CSV, `schema.sql` e o `.env`.

### Por que o `requirements.txt` importa

O servidor não sabe o que vocês instalaram. Ele instala **exatamente** o que estiver no `requirements.txt`. Se faltar um pacote, a aplicação quebra com `ModuleNotFoundError`. Sempre que instalarem algo novo com `pip install`, rodem de novo:

```powershell
pip freeze > requirements.txt
```

> **Atenção**
> Se o `pip freeze` listar pacotes estranhos ao projeto (dezenas de linhas), é sinal de que a `.venv` não estava ativa e vocês copiaram os pacotes do Python do computador inteiro. Ativem a `.venv` (`.venv\Scripts\Activate.ps1`) e rodem de novo.

## Parte 2: entendendo o PythonAnywhere

### Os menus em português

Depois de entrar na conta, o topo da página tem estas abas:

| Aba (em inglês) | O que é | Para que usamos |
| --- | --- | --- |
| **Dashboard** | Página inicial | Ver uso de CPU e atalhos |
| **Consoles** | Terminais abertos no servidor | Rodar `git`, `pip`, `sqlite3` |
| **Files** | Gerenciador de arquivos | Ver, editar, enviar e baixar arquivos |
| **Web** | Configuração do site | Criar a aplicação, ligar o WSGI, recarregar, ver erros |
| **Tasks** | Tarefas agendadas | Não usamos no projeto |
| **Databases** | MySQL/Postgres | Não usamos: o SQLite é um arquivo e não precisa disto |

### Palavras que vão aparecer

| Em inglês | Em português | Onde aparece |
| --- | --- | --- |
| *Bash console* | Terminal Linux | Aba Consoles |
| *Add a new web app* | Criar uma nova aplicação web | Aba Web |
| *Manual configuration* | Configuração manual (a que usamos) | Assistente da aba Web |
| *Virtualenv* | Ambiente virtual (a `.venv` do servidor) | Aba Web, seção Virtualenv |
| *WSGI configuration file* | Arquivo que liga o servidor ao seu `app` | Aba Web, seção Code |
| *Static files* | Arquivos estáticos (CSS, imagens, JS) | Aba Web |
| *Reload* | Recarregar (reinicia a aplicação com o código novo) | Botão verde na aba Web |
| *Error log* | Registro de erros | Aba Web, seção Log files |
| *Server log* | Registro do servidor | Aba Web, seção Log files |
| *Upload a file* | Enviar um arquivo | Aba Files |
| *Run until 3 months from today* | Manter no ar por mais 3 meses | Aba Web |
| *Something went wrong :-(* | Deu erro no seu código | Página do site no ar |

### Sobrevivência no terminal Linux

O console Bash é um terminal como o PowerShell, mas com comandos diferentes. Estes são os únicos que vocês precisam:

| Comando | O que faz | Equivalente no Windows |
| --- | --- | --- |
| `pwd` | Mostra em que pasta você está | Ver a barra de endereço |
| `ls` | Lista os arquivos da pasta | `dir` |
| `ls -a` | Lista incluindo os ocultos (`.env`, `.gitignore`) | Mostrar itens ocultos |
| `cd mural` | Entra na pasta `mural` | `cd mural` |
| `cd ..` | Volta uma pasta | `cd ..` |
| `cd ~` | Volta para a sua pasta pessoal (`/home/seuusuario`) | — |
| `cat app.py` | Mostra o conteúdo de um arquivo | `type app.py` |
| `nano .env` | Abre um editor de texto simples no terminal | Bloco de Notas |
| `rm arquivo` | Apaga um arquivo **sem lixeira** | Excluir (sem volta) |
| `unzip projeto.zip` | Descompacta um `.zip` | Extrair tudo |

Dicas que economizam tempo:

- **Tab** completa nomes de pastas e arquivos: digite `cd mu` e aperte Tab.
- **Seta para cima** repete o último comando.
- **Ctrl+C** cancela o comando que está rodando.
- Para **colar** no console do navegador use **Ctrl+Shift+V** (ou botão direito → Colar). Ctrl+V às vezes não funciona.
- No Linux, **maiúsculas importam**: `Mural` e `mural` são pastas diferentes.
- O `$` no começo da linha não faz parte do comando; é o terminal dizendo "pode digitar".

No editor `nano`: digite normalmente, **Ctrl+O** e Enter salvam, **Ctrl+X** sai.

## Parte 3: o deploy, passo a passo

Nos comandos abaixo, troque:

- `SEUUSUARIO` pelo nome de usuário do PythonAnywhere (ex.: `eurofarmademo`);
- `mural` pelo nome da pasta do projeto de vocês;
- o endereço do GitHub pelo do repositório da equipe.

### Passo 1: criar a conta

1. Acesse [pythonanywhere.com](https://www.pythonanywhere.com/) e clique em **Pricing & signup**.
2. Escolha **Create a Beginner account** (a gratuita).
3. Preencha usuário, e-mail e senha. **O nome de usuário vira o endereço da aplicação**, então escolham algo que identifique o projeto (ex.: `achadoseurofarma`). Não dá para trocar depois.
4. Confirme o e-mail clicando no link que o PythonAnywhere enviar.

Uma conta por equipe basta. Combinem quem guarda a senha.

### Passo 2: abrir um console Bash

1. Clique na aba **Consoles**.
2. Em **Start a new console**, clique em **Bash**.
3. Abre uma tela preta com algo como `07:12 ~ $`. O `~` significa que você está na pasta pessoal, `/home/SEUUSUARIO`.

> **Dica**
> A conta gratuita permite poucos consoles abertos ao mesmo tempo. Se aparecer um aviso de limite, feche os antigos na aba **Consoles** (o **x** ao lado de cada um) em vez de abrir outro.

### Passo 3: trazer o código para o servidor

**Opção A: pelo GitHub (recomendada).** No console:

```bash
git clone https://github.com/sua-equipe/mural.git
cd mural
ls -a
```

O `ls -a` deve mostrar `app.py`, `templates`, `static`, `requirements.txt` e o `.gitignore`, mas **não** `.venv`, `.env` nem `dados.db`. Se eles aparecerem, voltem à Parte 1.

Se o repositório for **privado**, o Git vai pedir usuário e senha. A senha do GitHub não funciona aqui: é preciso um *Personal Access Token* (GitHub → Settings → Developer settings → Personal access tokens). Para o projeto, é mais simples deixar o repositório público, já que o `.env` não vai junto.

**Opção B: enviando um .zip (sem GitHub).**

1. No Windows, compacte a pasta do projeto **sem** `.venv`, `.env` e `.db`.
2. Na aba **Files**, clique em **Upload a file** e escolha o `.zip`.
3. Volte ao console e descompacte:

```bash
unzip mural.zip
cd mural
```

A opção B funciona, mas cada atualização exige outro upload. Com o GitHub basta um `git pull` (Passo 10).

### Passo 4: criar o ambiente virtual e instalar os pacotes

Primeiro descubra qual versão do Python vocês usam no computador: no PowerShell, `python --version`. Use a mesma versão (ou a mais próxima disponível) no servidor:

```bash
mkvirtualenv --python=/usr/bin/python3.12 mural-venv
```

O terminal passa a mostrar `(mural-venv)` no começo da linha: o ambiente está **ativo**. Agora instale o que o projeto precisa:

```bash
pip install -r requirements.txt
```

Esperem terminar (pode levar um minuto). A última linha deve começar com `Successfully installed`.

> **Atenção**
> Se fechar o console e abrir outro, o ambiente **não** fica ativo sozinho. Para ativar de novo: `workon mural-venv`.

### Passo 5: criar o arquivo de segredos `.env`

O `.env` não veio pelo Git (e é assim que deve ser). Crie um novo direto no servidor, com uma chave aleatória:

```bash
echo "SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')" > .env
cat .env
```

O `cat` deve mostrar `SECRET_KEY=` seguido de 64 letras e números. Se o projeto usa outras chaves (por exemplo, de uma API), adicione cada uma numa linha com `nano .env`.

### Passo 6: criar o banco de dados

```bash
sqlite3 dados.db < schema.sql
ls
```

Agora aparece um `dados.db` na pasta. (O exemplo também cria as tabelas sozinho ao abrir a página, mas é bom saber fazer isso manualmente.)

### Passo 7: criar a aplicação web

1. Clique no menu ☰ (canto superior direito) e vá à aba **Web**.
2. Clique em **Add a new web app**.
3. A primeira tela mostra o endereço `SEUUSUARIO.pythonanywhere.com`. Clique em **Next**.
4. Em *Select a Python Web framework*, escolha **Manual configuration**. **Não** escolha "Flask": essa opção cria um projeto vazio novo, e nós já temos o nosso.
5. Escolha **a mesma versão do Python** usada no Passo 4 (ex.: Python 3.12).
6. Clique em **Next** até terminar.

Você cai na página de configuração da aplicação. Ela é longa; as seções que importam são **Code**, **Virtualenv** e **Static files**.

### Passo 8: ligar o virtualenv e o arquivo WSGI

**Virtualenv.** Na seção **Virtualenv**, clique em *Enter path to a virtualenv, if desired*, digite apenas o nome `mural-venv` e confirme (✓). O PythonAnywhere completa o caminho sozinho (`/home/SEUUSUARIO/.virtualenvs/mural-venv`).

**Source code.** Na seção **Code**, em *Source code*, informe `/home/SEUUSUARIO/mural`.

**WSGI.** Ainda em **Code**, clique no link do *WSGI configuration file* (algo como `/var/www/seuusuario_pythonanywhere_com_wsgi.py`). Abre um editor com um arquivo comprido cheio de exemplos comentados. **Apague tudo** (Ctrl+A, Delete) e cole:

```python
import sys
from pathlib import Path

from dotenv import load_dotenv

projeto = Path("/home/SEUUSUARIO/mural")
sys.path.insert(0, str(projeto))
load_dotenv(projeto / ".env")

from app import app as application  # noqa: E402
```

Troque `SEUUSUARIO` e `mural`, clique em **Save** (canto superior direito) e volte para a aba Web.

O que este arquivo faz, linha a linha:

- `sys.path.insert(...)` diz ao Python onde estão os seus `.py`, para que `import app` funcione.
- `load_dotenv(...)` lê a `SECRET_KEY` do `.env`.
- `from app import app as application` pega a variável `app` do arquivo `app.py`. O servidor procura **exatamente** o nome `application`.

> **Atenção**
> Se o arquivo principal de vocês não se chama `app.py`, ou a variável do Flask não se chama `app`, ajuste a última linha. Exemplo: arquivo `main.py` com `servidor = Flask(__name__)` vira `from main import servidor as application`.

### Passo 9: arquivos estáticos e Reload

1. Na seção **Static files**, clique em *Enter URL* e digite `/static/`. Em *Enter path*, digite `/home/SEUUSUARIO/mural/static`.
2. Role até o topo e clique no botão verde **Reload SEUUSUARIO.pythonanywhere.com**.
3. Clique no endereço logo acima do botão. O Mural de recados deve abrir, com estilo, e aceitar um recado novo.

🎉 A aplicação está no ar. Qualquer pessoa com o link consegue acessar.

### Passo 10: atualizar depois de mudanças

Sempre que enviarem código novo ao GitHub:

```bash
cd ~/mural
git pull
workon mural-venv
pip install -r requirements.txt   # só se o requirements.txt mudou
```

Depois, **Reload** na aba Web. Sem o Reload o servidor continua rodando o código antigo.

> **Erro comum**
> Editar arquivos direto no servidor (pela aba Files) e depois dar `git pull`. O Git recusa porque os arquivos locais mudaram. A regra é: **edite no seu computador, envie para o GitHub, puxe no servidor.**

## Parte 4: quando dá erro

### Onde olhar

Na aba **Web**, seção **Log files**, há três links. O que importa é o **Error log**. Abra-o e **role até o final**: os erros mais recentes ficam embaixo. A última linha costuma dizer exatamente o problema, por exemplo:

```text
ModuleNotFoundError: No module named 'dotenv'
```

Traduzindo: o pacote `python-dotenv` não está instalado no virtualenv configurado na aba Web.

### Erros comuns

| Sintoma | Causa provável | Solução |
| --- | --- | --- |
| "Something went wrong :-(" | Erro no código ou no WSGI | Abra o **Error log** e leia a última linha |
| `ModuleNotFoundError` | Pacote faltando no `requirements.txt` ou virtualenv errado | Confira o nome do virtualenv na aba Web; rode `workon mural-venv` e `pip install -r requirements.txt` |
| `ImportError: cannot import name 'app'` | Nome do arquivo ou da variável diferente no WSGI | Ajuste a última linha do WSGI (Passo 8) |
| `no such table` | Banco criado em outra pasta, ou não criado | Use `Path(__file__).resolve().parent / "dados.db"` e rode o Passo 6 dentro da pasta do projeto |
| A página abre sem estilo | **Static files** não mapeado ou caminho errado | Confira o Passo 9; o caminho termina em `/static`, sem barra no final |
| "Hello from Flask!" em vez do projeto | Escolheram **Flask** em vez de **Manual configuration** no Passo 7 | Substitua o conteúdo do WSGI pelo do Passo 8 |
| Funciona local, falha ao chamar uma API externa | Conta gratuita só acessa sites de uma lista permitida | Veja "Limites da conta gratuita" |
| Mudança não aparece | Faltou o **Reload** (ou o `git pull`) | `git pull` no console e Reload na aba Web |
| `KeyError: 'SECRET_KEY'` | O `.env` não existe no servidor | Refaça o Passo 5 dentro da pasta do projeto |
| Aplicação saiu do ar sozinha | Expirou: a conta gratuita precisa ser renovada | Na aba Web, clique em **Run until 3 months from today** |

> **Erro comum**
> Usar `app.run()` no servidor. No PythonAnywhere quem inicia a aplicação é o arquivo WSGI; o `if __name__ == "__main__": app.run(debug=True)` serve só para rodar localmente e nunca deve ser executado em produção com `debug=True`.

## Limites da conta gratuita

A conta *Beginner* é suficiente para o projeto, mas tem regras que pegam muita gente de surpresa. Confiram os valores atuais na página **Account** da conta, porque o PythonAnywhere pode mudá-los.

| Limite | O que significa na prática |
| --- | --- |
| **Uma aplicação web** | Um endereço por conta: `SEUUSUARIO.pythonanywhere.com`. Para outro projeto, outra conta |
| **Sem domínio próprio** | Não dá para usar `meuprojeto.com.br` |
| **Expira em 3 meses** | A aplicação é desligada se ninguém clicar em **Run until 3 months from today** na aba Web. O PythonAnywhere avisa por e-mail antes |
| **Internet restrita** | O código no servidor só acessa sites de uma **lista permitida** (*allowlist*). APIs populares costumam estar lá; uma API desconhecida pode falhar com erro de conexão. Testem cedo |
| **Pouco espaço em disco** | Algumas centenas de MB. Não enviem a `.venv`, vídeos ou arquivos grandes |
| **CPU diária limitada** | Comandos pesados no console (como instalar muitos pacotes) consomem a cota. Se acabar, tudo fica mais lento até o dia seguinte. A aplicação web em si não gasta essa cota |
| **Poucos consoles abertos** | Fechem os consoles antigos na aba Consoles |
| **Sem tarefas sempre ligadas** | Bots e processos que rodam o tempo todo não funcionam no plano gratuito |
| **Apenas o seu Python e seus pacotes** | O servidor é Linux: código que depende de Windows (caminhos com `C:\`, `os.startfile`, `winsound`) quebra |

## Cuidados com os dados

- **Backup:** o banco é um único arquivo. Baixem uma cópia do `dados.db` regularmente (aba **Files** → pasta do projeto → ícone de download), principalmente antes de mudanças grandes.
- **Nunca** substituam o `dados.db` do servidor pelo do seu computador: os dados reais seriam perdidos.
- **Mudanças no esquema:** alterar uma tabela em produção pode apagar dados. Testem o `ALTER TABLE` numa cópia antes.
- **Dados reais** só depois de combinar com a instituição quem acessa e como os dados são protegidos.

## Para aprender mais

- [Ajuda oficial: publicar um projeto Flask existente](https://help.pythonanywhere.com/pages/Flask/)
- [Ajuda oficial: variáveis de ambiente e `.env`](https://help.pythonanywhere.com/pages/environment-variables-for-web-apps/)
- [Ajuda oficial: depurar erros de importação](https://help.pythonanywhere.com/pages/DebuggingImportError/)
- [Ajuda oficial: lista de sites liberados na conta gratuita](https://www.pythonanywhere.com/whitelist/)
