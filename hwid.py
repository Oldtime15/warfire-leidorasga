"""Geração de Hardware ID (HWID) estável, sem dependências externas.

Combina o endereço MAC da máquina com o nome do host e, quando disponível,
identificadores nativos do SO (MachineGuid no Windows, machine-id no Linux)
para reduzir colisões e falsificação simples.
"""
import hashlib
import platform
import subprocess
import uuid


def _windows_machine_guid() -> str:
    try:
        out = subprocess.check_output(
            ["reg", "query", r"HKLM\SOFTWARE\Microsoft\Cryptography", "/v", "MachineGuid"],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=5,
        )
        for linha in out.splitlines():
            if "MachineGuid" in linha:
                return linha.strip().split()[-1]
    except Exception:
        pass
    return ""


def _linux_machine_id() -> str:
    for caminho in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
        try:
            with open(caminho, "r", encoding="utf-8") as f:
                valor = f.read().strip()
                if valor:
                    return valor
        except OSError:
            continue
    return ""


def get_hwid() -> str:
    """Retorna um Hardware ID estável (16 hex chars) para esta máquina."""
    partes = [
        str(uuid.getnode()),  # endereço MAC
        platform.node(),  # hostname
        platform.system(),
    ]

    if platform.system() == "Windows":
        partes.append(_windows_machine_guid())
    else:
        partes.append(_linux_machine_id())

    bruto = "|".join(p for p in partes if p)
    return hashlib.sha256(bruto.encode("utf-8")).hexdigest()[:16].upper()


if __name__ == "__main__":
    print(get_hwid())
