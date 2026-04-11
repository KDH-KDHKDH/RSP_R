from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET

import yaml


SPREADSHEET_NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
TNTP_STD_SCALE = 0.1
TNTP_TRAVERSAL_PROBABILITY = 1.0


@dataclass
class RawNetworkRow:
    start_node: int
    end_node: int
    edge_length: float
    mean_cost: float
    std_cost: float
    traversal_probability: float


@dataclass
class RawNetworkTable:
    rows: list[RawNetworkRow]
    source_path: Path


@dataclass
class OdPair:
    origin_node: int
    destination_node: int


@dataclass
class RawOdTable:
    pairs: list[OdPair]
    source_path: Path


def load_network_table(path: str | Path) -> RawNetworkTable:
    source_path = Path(path).resolve()
    if source_path.suffix.lower() == ".tntp":
        return _load_tntp_network_table(source_path)
    if source_path.suffix.lower() == ".csv":
        return _load_csv_network_table(source_path)
    rows = _read_xlsx_rows(source_path)
    parsed_rows: list[RawNetworkRow] = []
    for row_index, row in enumerate(rows, start=1):
        if len(row) < 6:
            continue
        try:
            parsed_rows.append(
                RawNetworkRow(
                    start_node=_as_int(row[0]),
                    end_node=_as_int(row[1]),
                    edge_length=_as_float(row[2]),
                    mean_cost=_as_float(row[3]),
                    std_cost=_as_float(row[4]),
                    traversal_probability=_as_float(row[5]),
                )
            )
        except ValueError:
            if row_index == 1:
                continue
            raise ValueError(f"invalid network row at line {row_index} in {source_path}: {row}") from None

    if not parsed_rows:
        raise ValueError(f"network file contains no usable edge rows: {source_path}")
    return RawNetworkTable(rows=parsed_rows, source_path=source_path)


def load_od_table(path: str | Path) -> RawOdTable:
    source_path = Path(path).resolve()
    if source_path.suffix.lower() in {".yaml", ".yml"}:
        return _load_yaml_od_table(source_path)
    rows = _read_xlsx_rows(source_path)
    parsed_pairs: list[OdPair] = []
    for row_index, row in enumerate(rows, start=1):
        if len(row) < 2:
            continue
        try:
            parsed_pairs.append(OdPair(origin_node=_as_int(row[0]), destination_node=_as_int(row[1])))
        except ValueError as exc:
            raise ValueError(f"invalid OD row at line {row_index} in {source_path}: {row}") from exc

    if not parsed_pairs:
        raise ValueError(f"OD file contains no usable rows: {source_path}")
    return RawOdTable(pairs=parsed_pairs, source_path=source_path)


def _load_tntp_network_table(source_path: Path) -> RawNetworkTable:
    if not source_path.is_file():
        raise FileNotFoundError(f"tntp file does not exist: {source_path}")
    parsed_rows: list[RawNetworkRow] = []
    metadata_done = False
    for line_number, raw_line in enumerate(source_path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped:
            continue
        if stripped.startswith("<END OF METADATA>"):
            metadata_done = True
            continue
        if not metadata_done or stripped.startswith("<") or stripped.startswith("~"):
            continue
        if stripped.endswith(";"):
            stripped = stripped[:-1].strip()
        columns = [token for token in stripped.split() if token]
        if len(columns) < 6:
            continue
        try:
            start_node = int(columns[0])
            end_node = int(columns[1])
            edge_length = float(columns[3])
            mean_cost = float(columns[4])
        except ValueError as exc:
            raise ValueError(f"invalid TNTP edge row at line {line_number} in {source_path}: {raw_line}") from exc
        parsed_rows.append(
            RawNetworkRow(
                start_node=start_node,
                end_node=end_node,
                edge_length=edge_length,
                mean_cost=mean_cost,
                std_cost=max(mean_cost * TNTP_STD_SCALE, 0.1),
                traversal_probability=TNTP_TRAVERSAL_PROBABILITY,
            )
        )
    if not parsed_rows:
        raise ValueError(f"tntp file contains no usable edge rows: {source_path}")
    return RawNetworkTable(rows=parsed_rows, source_path=source_path)


def _load_yaml_od_table(source_path: Path) -> RawOdTable:
    if not source_path.is_file():
        raise FileNotFoundError(f"yaml OD file does not exist: {source_path}")
    payload = yaml.safe_load(source_path.read_text(encoding="utf-8")) or {}
    if not isinstance(payload, dict):
        raise TypeError(f"yaml OD file must be a mapping: {source_path}")
    raw_pairs = payload.get("pairs")
    if not isinstance(raw_pairs, list) or not raw_pairs:
        raise ValueError(f"yaml OD file must provide a non-empty pairs list: {source_path}")
    parsed_pairs: list[OdPair] = []
    for pair_index, raw_pair in enumerate(raw_pairs):
        if not isinstance(raw_pair, list) or len(raw_pair) != 2:
            raise ValueError(f"yaml OD pair must contain exactly two integers at index {pair_index}: {source_path}")
        parsed_pairs.append(OdPair(origin_node=int(raw_pair[0]), destination_node=int(raw_pair[1])))
    return RawOdTable(pairs=parsed_pairs, source_path=source_path)


def _load_csv_network_table(source_path: Path) -> RawNetworkTable:
    if not source_path.is_file():
        raise FileNotFoundError(f"csv network file does not exist: {source_path}")
    parsed_rows: list[RawNetworkRow] = []
    with source_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        required_columns = {"from", "to", "length", "cost_mean"}
        if not reader.fieldnames or not required_columns.issubset(set(reader.fieldnames)):
            raise ValueError(
                f"csv network file must provide columns {sorted(required_columns)}: {source_path}"
            )
        for row_index, row in enumerate(reader, start=2):
            try:
                parsed_rows.append(
                    RawNetworkRow(
                        start_node=int(str(row["from"]).strip()),
                        end_node=int(str(row["to"]).strip()),
                        edge_length=float(str(row["length"]).strip()),
                        mean_cost=float(str(row["cost_mean"]).strip()),
                        std_cost=float(str((row.get("cost_std") or row.get("cost_var") or 0.0)).strip()),
                        traversal_probability=float(str((row.get("traversal_probability") or 1.0)).strip()),
                    )
                )
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid csv network row at line {row_index} in {source_path}: {row}") from exc
    if not parsed_rows:
        raise ValueError(f"csv network file contains no usable edge rows: {source_path}")
    return RawNetworkTable(rows=parsed_rows, source_path=source_path)


def _read_xlsx_rows(path: Path) -> list[list[object | None]]:
    if not path.is_file():
        raise FileNotFoundError(f"xlsx file does not exist: {path}")

    with ZipFile(path) as workbook:
        shared_strings = _load_shared_strings(workbook)
        sheet_name = _resolve_first_sheet_name(workbook)
        root = ET.fromstring(workbook.read(sheet_name))

    sheet_data = root.find("s:sheetData", SPREADSHEET_NS)
    if sheet_data is None:
        raise ValueError(f"xlsx sheet has no sheetData: {path}")

    rows: list[list[object | None]] = []
    for row_element in sheet_data.findall("s:row", SPREADSHEET_NS):
        parsed_row: dict[int, object | None] = {}
        max_column_index = -1
        for cell_element in row_element.findall("s:c", SPREADSHEET_NS):
            cell_ref = cell_element.attrib.get("r", "")
            column_index = _column_index_from_ref(cell_ref)
            parsed_row[column_index] = _parse_cell_value(cell_element, shared_strings)
            max_column_index = max(max_column_index, column_index)
        if max_column_index < 0:
            continue
        row_values: list[object | None] = [None] * (max_column_index + 1)
        for column_index, value in parsed_row.items():
            row_values[column_index] = value
        rows.append(row_values)
    return rows


def _resolve_first_sheet_name(workbook: ZipFile) -> str:
    worksheet_names = sorted(name for name in workbook.namelist() if name.startswith("xl/worksheets/sheet"))
    if not worksheet_names:
        raise ValueError("xlsx workbook does not contain worksheet files")
    return worksheet_names[0]


def _load_shared_strings(workbook: ZipFile) -> list[str]:
    shared_strings_path = "xl/sharedStrings.xml"
    if shared_strings_path not in workbook.namelist():
        return []

    root = ET.fromstring(workbook.read(shared_strings_path))
    strings: list[str] = []
    for item in root.findall("s:si", SPREADSHEET_NS):
        fragments = [node.text or "" for node in item.findall(".//s:t", SPREADSHEET_NS)]
        strings.append("".join(fragments))
    return strings


def _column_index_from_ref(cell_ref: str) -> int:
    letters = "".join(character for character in cell_ref if character.isalpha())
    if not letters:
        raise ValueError(f"invalid cell reference: {cell_ref}")

    column_index = 0
    for character in letters:
        column_index = column_index * 26 + (ord(character.upper()) - ord("A") + 1)
    return column_index - 1


def _parse_cell_value(cell_element: ET.Element, shared_strings: list[str]) -> object | None:
    cell_type = cell_element.attrib.get("t")
    value_node = cell_element.find("s:v", SPREADSHEET_NS)

    if cell_type == "inlineStr":
        text_node = cell_element.find(".//s:t", SPREADSHEET_NS)
        return text_node.text if text_node is not None else ""
    if value_node is None or value_node.text is None:
        return None

    raw_value = value_node.text
    if cell_type == "s":
        return shared_strings[int(raw_value)]
    if cell_type == "b":
        return raw_value == "1"

    try:
        numeric_value = float(raw_value)
    except ValueError:
        return raw_value

    if numeric_value.is_integer():
        return int(numeric_value)
    return numeric_value


def _as_int(value: object | None) -> int:
    if value is None:
        raise ValueError("missing integer cell")
    if isinstance(value, bool):
        raise ValueError("boolean cell cannot be parsed as int")
    if isinstance(value, (int, float)):
        return int(value)
    return int(str(value).strip())


def _as_float(value: object | None) -> float:
    if value is None:
        raise ValueError("missing float cell")
    if isinstance(value, bool):
        raise ValueError("boolean cell cannot be parsed as float")
    if isinstance(value, (int, float)):
        return float(value)
    return float(str(value).strip())
