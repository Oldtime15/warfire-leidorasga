"""Executor principal com verificação de licença amarrada ao Hardware ID.

Ao rodar, procura um arquivo `license.lic` na mesma pasta do executável.
- Se não existir ou for inválida: mostra o HWID desta máquina para o
  cliente te enviar, e você gera a licença correspondente com license_gen.py.
- Se for válida (assinatura ok, não expirada, HWID bate): libera o acesso.

IMPORTANTE: troque LICENSE_SECRET pelo mesmo --secret usado no license_gen.py
antes de compilar o executável. Nunca distribua esse valor separadamente.
"""
import os
import sys

from hwid import get_hwid
from license_verify import validar

LICENSE_SECRET = "TROQUE_ESTA_CHAVE_ANTES_DE_COMPILAR"
LICENSE_FILENAME = "license.lic"


def caminho_licenca() -> str:
    base = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
    return os.path.join(base, LICENSE_FILENAME)


def liberar_acesso(dados_licenca: dict) -> None:
    """Ponto de entrada do programa real, chamado só após licença válida."""
    print(f"✅ Acesso liberado para: {dados_licenca['cliente']}")
    print(f"   Features: {', '.join(dados_licenca['features']) or 'nenhuma'}")
    if dados_licenca["expira_em"]:
        import time
        print(f"   Válida até: {time.ctime(dados_licenca['expira_em'])}")
    print()
    print("=== Programa iniciado normalmente ===")
    # TODO: chamar aqui a lógica real do seu programa.


def main() -> None:
    caminho = caminho_licenca()

    if not os.path.isfile(caminho):
        print("❌ Nenhuma licença encontrada.")
        print()
        print("Seu Hardware ID é:")
        print(f"   {get_hwid()}")
        print()
        print("Envie esse código para liberar o acesso e coloque o arquivo")
        print(f"'{LICENSE_FILENAME}' recebido na mesma pasta deste programa.")
        input("\nPressione Enter para sair...")
        sys.exit(1)

    try:
        dados = validar(caminho, LICENSE_SECRET)
    except Exception as e:
        print(f"❌ Licença inválida: {e}")
        print()
        print("Seu Hardware ID é:")
        print(f"   {get_hwid()}")
        input("\nPressione Enter para sair...")
        sys.exit(1)

    liberar_acesso(dados)
    input("\nPressione Enter para sair...")


if __name__ == "__main__":
    main()
