#!/usr/bin/env python3
"""Gerador de licenças assinadas com HMAC-SHA256.

Uso:
    python3 license_gen.py --cliente "Fulano" --dias 365 --features "pro,export" --secret minha_chave_secreta

Gera um arquivo .license contendo os dados em Base64 + assinatura HMAC,
validável com license_verify.py usando a mesma chave secreta.
"""
import argparse
import base64
import hashlib
import hmac
import json
import secrets
import time


def sign(payload: bytes, secret: str) -> str:
    digest = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")


def gerar_licenca(cliente: str, dias: int, features: list[str], secret: str, hwid: str | None = None) -> dict:
    agora = int(time.time())
    dados = {
        "cliente": cliente,
        "licenca_id": secrets.token_hex(8),
        "emitida_em": agora,
        "expira_em": agora + dias * 86400 if dias > 0 else None,
        "features": features,
        "hwid": hwid,
    }
    payload = json.dumps(dados, sort_keys=True, separators=(",", ":")).encode("utf-8")
    assinatura = sign(payload, secret)
    return {
        "dados": base64.urlsafe_b64encode(payload).decode("ascii"),
        "assinatura": assinatura,
    }


def main():
    parser = argparse.ArgumentParser(description="Gera um arquivo de licença assinado.")
    parser.add_argument("--cliente", required=True, help="Nome do cliente/titular da licença")
    parser.add_argument("--dias", type=int, default=365, help="Validade em dias (0 = sem expiração)")
    parser.add_argument("--features", default="", help="Features habilitadas, separadas por vírgula")
    parser.add_argument("--secret", required=True, help="Chave secreta usada para assinar (guarde em segredo)")
    parser.add_argument("--hwid", default=None, help="Hardware ID da máquina do cliente (amarra a licença a ela)")
    parser.add_argument("--out", default="output.license", help="Arquivo de saída")
    args = parser.parse_args()

    features = [f.strip() for f in args.features.split(",") if f.strip()]
    licenca = gerar_licenca(args.cliente, args.dias, features, args.secret, args.hwid)

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(licenca, f, indent=2)

    print(f"Licença gerada em: {args.out}")


if __name__ == "__main__":
    main()
