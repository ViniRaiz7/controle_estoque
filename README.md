# Estoque Fácil — Sistema de Controle de Estoque

Aplicação web acadêmica para cadastro de produtos e controle básico de entradas e saídas de estoque. O sistema utiliza **FastAPI**, **SQLite**, HTML, CSS responsivo e **pytest** para automação dos testes.

> **Atenção sobre a avaliação:** este sistema foi criado agora como uma proposta de projeto. O enunciado da 2ª Avaliação exige que o trabalho corresponda ao projeto desenvolvido em Tópicos Integradores e que o sistema esteja funcional. Como este projeto não foi desenvolvido anteriormente nessa disciplina, confirme com o professor Rodrigo Medeiros se ele autoriza seu uso nesta atividade antes de entregar.

## Funcionalidades

- Login e logout de usuário.
- Cadastro, consulta, pesquisa, edição e exclusão de produtos.
- Validação de SKU único, preço, quantidade e estoque mínimo.
- Registro de entradas e saídas, sem permitir saída maior que o saldo.
- Histórico de movimentações por produto.
- Indicadores de quantidade de produtos, unidades em estoque e produtos no limite ou abaixo do estoque mínimo.
- Interface responsiva para telas menores.
- Persistência de dados em banco SQLite.

## Requisitos

- Python 3.10 ou superior.
- Conexão com a internet na primeira instalação para baixar as dependências.

## Instalação no Windows

Abra o PowerShell dentro da pasta `controle_estoque` e execute:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

Caso o PowerShell bloqueie a ativação do ambiente virtual, use o Prompt de Comando:

```bat
py -m venv .venv
.venv\Scripts\activate.bat
py -m pip install -r requirements.txt
```

## Executar o sistema

Com o ambiente virtual ativado:

```powershell
py run.py
```

Abra no navegador: <http://127.0.0.1:8000>

### Acesso inicial de demonstração

- Usuário: `admin`
- Senha: `Admin@123`

A conta é criada automaticamente quando o banco é inicializado. O projeto é uma demonstração acadêmica: não utilize a senha padrão nem a chave secreta padrão em um ambiente público.

## Executar os testes automatizados

Com as dependências instaladas, execute na pasta do projeto:

```powershell
py -m pytest -v
```

Os testes usam um banco temporário separado. Portanto, não apagam nem alteram o banco de dados normal usado pelo sistema.

## Estrutura de pastas

```text
controle_estoque/
├── app/
│   ├── __init__.py          # rotas, regras de negócio e banco de dados
│   ├── templates/           # páginas HTML
│   └── static/style.css     # estilos e responsividade
├── docs/
│   ├── requirements.md      # requisitos, regras e critérios de aceite
│   ├── test-cases.md        # casos de teste manuais propostos
│   ├── automation-results.md
│   ├── ai-declaration.md
│   ├── report-outline.md
│   └── evidence_*.txt       # saídas reais do pytest
├── tests/
│   ├── conftest.py
│   └── test_app.py
├── requirements.txt
├── pytest.ini
└── run.py
```

## Banco de dados

Na primeira execução, o banco `instance/estoque.sqlite3` é criado automaticamente. Ele contém as tabelas `users`, `products` e `stock_movements`.

## Observações técnicas e limitações

- O login usa senha armazenada como hash PBKDF2-HMAC-SHA256 e sessão assinada.
- A chave secreta padrão serve apenas para desenvolvimento local. Defina uma variável de ambiente `SECRET_KEY` diferente antes de qualquer implantação.
- O sistema não implementa cadastro de usuários, recuperação de senha, permissões por perfil nem proteção CSRF; essas funções estão fora do escopo atual e devem ser consideradas limitações.
- A confirmação visual de responsividade deve ser feita também no navegador, em larguras de desktop e celular, e registrada com capturas de tela reais.
- Os testes automatizados validam as rotas e regras cobertas pelos testes. Eles não substituem a execução manual exploratória da interface.
