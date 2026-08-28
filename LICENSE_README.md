# Sistema de licença amarrada a Hardware ID

Arquivos:
- `hwid.py` — calcula um Hardware ID estável da máquina (MAC + hostname + MachineGuid/machine-id).
- `license_gen.py` — gera um arquivo `.license`/`.lic` assinado (HMAC-SHA256), opcionalmente amarrado a um HWID.
- `license_verify.py` — valida assinatura, expiração e HWID.
- `main.py` — executável de exemplo: ao abrir, se não achar `license.lic` válida na mesma pasta, mostra o HWID da máquina; se achar e for válida, libera o acesso.

## 1. Antes de compilar

Abra `main.py` e troque:

```python
LICENSE_SECRET = "TROQUE_ESTA_CHAVE_ANTES_DE_COMPILAR"
```

por uma chave secreta forte e única sua. **Essa mesma chave** deve ser usada depois com `--secret` no `license_gen.py`. Nunca publique essa chave — quem a tiver pode forjar licenças.

## 2. Gerar o `.exe` (precisa rodar em Windows)

PyInstaller não faz cross-compile: para gerar um `.exe` de Windows, rode isto numa máquina/VM Windows com Python instalado:

```bat
pip install pyinstaller
pyinstaller --onefile --name programa --console main.py
```

O executável final fica em `dist\programa.exe`. Distribua esse arquivo para o cliente (o `hwid.py` e `license_verify.py` já vão embutidos dentro dele).

## 3. Fluxo de liberação

1. O cliente roda `programa.exe`.
2. Como não existe `license.lic` na pasta, o programa mostra o **Hardware ID** dele na tela.
3. Ele te envia esse código (print, print da tela, WhatsApp, etc).
4. Você gera a licença amarrada a esse HWID:

```bash
python3 license_gen.py --cliente "Nome do Cliente" --dias 365 --features "full" \
  --secret "SUA_CHAVE_SECRETA" --hwid "HWID_QUE_ELE_MANDOU" --out license.lic
```

5. Envie o `license.lic` gerado para o cliente.
6. Ele coloca o arquivo na mesma pasta do `programa.exe` (renomeado exatamente para `license.lic`) e roda de novo — acesso liberado.

Se ele tentar usar essa licença em outra máquina, o HWID não vai bater e o acesso é negado automaticamente.

## Testar sem compilar (direto em Python)

```bash
python3 main.py                  # mostra o HWID desta máquina
python3 hwid.py                  # só imprime o HWID
python3 license_gen.py --cliente "Teste" --dias 30 --features "full" \
  --secret "TROQUE_ESTA_CHAVE_ANTES_DE_COMPILAR" --hwid "<HWID_ACIMA>" --out license.lic
python3 main.py                  # agora libera o acesso
```
