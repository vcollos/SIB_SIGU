#!/usr/bin/env python3
"""Gerador de XML SIB (ANS) para cancelamento em lote."""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
from datetime import datetime
from pathlib import Path
import xml.etree.ElementTree as ET


def parse_args() -> argparse.Namespace:
    now = datetime.now()

    parser = argparse.ArgumentParser(description="Gera XML SIB de cancelamento a partir de CSV")
    parser.add_argument("--input", required=True, help="Caminho do CSV de entrada")
    parser.add_argument("--output", required=True, help="Caminho do XML de saida")
    parser.add_argument("--sequencial", required=True, help="Sequencial da transacao")

    parser.add_argument(
        "--data-hora-registro",
        default=now.strftime("%Y-%m-%dT%H:%M:%S"),
        help="Data/hora da transacao (YYYY-MM-DDTHH:MM:SS)",
    )
    parser.add_argument(
        "--data-cancelamento",
        default=now.strftime("%Y-%m-%d"),
        help="Data de cancelamento para todos os beneficiarios (YYYY-MM-DD)",
    )
    parser.add_argument("--motivo", default="41", help="Motivo do cancelamento")

    parser.add_argument("--registro-ans", default="340120")
    parser.add_argument("--cnpj", default="03589068000146")
    parser.add_argument("--versao-padrao", default="1.1")

    parser.add_argument("--nome-aplicativo", default="Odontosfera")
    parser.add_argument("--versao-aplicativo", default="2011")
    parser.add_argument("--fabricante-aplicativo", default="NST e-Business")

    return parser.parse_args()


def validate_date(date_str: str, pattern: str, label: str) -> None:
    if not re.fullmatch(pattern, date_str):
        raise ValueError(f"{label} invalido: {date_str}")


def load_ccos(csv_path: Path) -> list[str]:
    with csv_path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or "cco" not in reader.fieldnames:
            raise ValueError("CSV deve conter a coluna 'cco'")

        ccos: list[str] = []
        for row in reader:
            raw_cco = (row.get("cco") or "").strip()
            if not raw_cco:
                continue

            # CCO no layout final deve ficar com 12 digitos.
            ccos.append(raw_cco.zfill(12))

    if not ccos:
        raise ValueError("Nenhum CCO valido encontrado no CSV")

    # Remove duplicados preservando ordem.
    seen: set[str] = set()
    unique_ccos: list[str] = []
    for cco in ccos:
        if cco in seen:
            continue
        seen.add(cco)
        unique_ccos.append(cco)

    return unique_ccos


def concat_nonempty_text(elem: ET.Element) -> str:
    parts: list[str] = []
    for node in elem.iter():
        if node.text is None:
            continue
        text = node.text.strip()
        if text:
            parts.append(text)
    return "".join(parts)


def build_xml(args: argparse.Namespace, ccos: list[str]) -> ET.Element:
    root = ET.Element("mensagemSIB")

    cab = ET.SubElement(root, "cabecalho")
    identificacao = ET.SubElement(cab, "identificacaoTransacao")
    ET.SubElement(identificacao, "tipoTransacao").text = "SIB"
    ET.SubElement(identificacao, "sequencialTransacao").text = str(args.sequencial)
    ET.SubElement(identificacao, "dataHoraRegistroTransacao").text = args.data_hora_registro

    origem = ET.SubElement(cab, "origem")
    ET.SubElement(origem, "registroANS").text = args.registro_ans

    destino = ET.SubElement(cab, "destino")
    ET.SubElement(destino, "cnpj").text = args.cnpj

    ET.SubElement(cab, "versaoPadrao").text = args.versao_padrao

    software = ET.SubElement(cab, "identificacaoSoftwareGerador")
    ET.SubElement(software, "nomeAplicativo").text = args.nome_aplicativo
    ET.SubElement(software, "versaoAplicativo").text = args.versao_aplicativo
    ET.SubElement(software, "fabricanteAplicativo").text = args.fabricante_aplicativo

    mensagem = ET.SubElement(root, "mensagem")
    operadora = ET.SubElement(mensagem, "operadoraParaANS")
    beneficiarios = ET.SubElement(operadora, "beneficiarios")

    for cco in ccos:
        cancelamento = ET.SubElement(beneficiarios, "cancelamento")
        ET.SubElement(cancelamento, "cco").text = cco
        ET.SubElement(cancelamento, "dataCancelamento").text = args.data_cancelamento
        ET.SubElement(cancelamento, "motivoCancelamento").text = str(args.motivo)

    epilogo = ET.SubElement(root, "epilogo")
    hash_input = concat_nonempty_text(cab) + concat_nonempty_text(mensagem)
    hash_value = hashlib.md5(hash_input.encode("iso-8859-1")).hexdigest()
    ET.SubElement(epilogo, "hash").text = hash_value

    return root


def main() -> None:
    args = parse_args()

    validate_date(args.data_hora_registro, r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", "data-hora-registro")
    validate_date(args.data_cancelamento, r"\d{4}-\d{2}-\d{2}", "data-cancelamento")

    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.exists():
        raise FileNotFoundError(f"CSV nao encontrado: {input_path}")

    ccos = load_ccos(input_path)
    root = build_xml(args, ccos)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    xml_bytes = ET.tostring(root, encoding="iso-8859-1", xml_declaration=True, method="xml")
    output_path.write_bytes(xml_bytes)

    print(f"Arquivo gerado: {output_path}")
    print(f"Beneficiarios: {len(ccos)}")


if __name__ == "__main__":
    main()
