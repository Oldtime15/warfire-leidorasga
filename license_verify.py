#!/usr/bin/env python3
"""Validador de licenças geradas por license_gen.py.

Uso:
    python3 license_verify.py --file output.license --secret minha_chave_secreta
"""
import argparse
import base64
import hashlib
import hmac
import json
import time

from hwid import get_hwid


def sign(payload: bytes, secret: str) -> str:
    digest = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")


def validar(caminho: str, secret: str) -> dict:
    with open(caminho, "r", encoding="utf-8") as f:
        licenca = json.load(f)

    payload = base64.urlsafe_b64decode(licenca["dados"] + "==")
    assinatura_esperada = sign(payload, secret)

    if not hmac.compare_digest(assinatura_esperada, licenca["assinatura"]):
        raise ValueError("Assinatura inválida — arquivo adulterado ou chave errada.")

    dados = json.loads(payload)

    if dados["expira_em"] is not None and time.time() > dados["expira_em"]:
        raise ValueError(f"Licença expirada em {time.ctime(dados['expira_em'])}.")

    hwid_licenca = dados.get("hwid")
    if hwid_licenca:
        hwid_atual = get_hwid()
        if hwid_atual != hwid_licenca:
            raise ValueError(
                f"Licença amarrada a outro hardware (esperado {hwid_licenca}, esta máquina é {hwid_atual})."
            )

    return dados


def main():
    parser = argparse.ArgumentParser(description="Valida um arquivo de licença.")
    parser.add_argument("--file", required=True, help="Caminho do arquivo .license")
    parser.add_argument("--secret", required=True, help="Chave secreta usada na geração")
    args = parser.parse_args()

    try:
        dados = validar(args.file, args.secret)
    except (ValueError, KeyError, json.JSONDecodeError) as e:
        print(f"❌ Licença inválida: {e}")
        raise SystemExit(1)

    print("✅ Licença válida!")
    print(json.dumps(dados, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
