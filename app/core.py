from __future__ import annotations
import subprocess
import threading
import time
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
from app.models import CommandModel, ResultModel, ResultStatus


ALL_APPS = [
    "파워포인트",
    "엑셀",
    "워드",
    "아웃룩",
    "원드라이브",
    "액세스",
    "링크",
    "퍼블리셔",
]

APP_ID_MAP: dict[str, str] = {
    "파워포인트": "PowerPoint",
    "엑셀":       "Excel",
    "워드":       "Word",
    "아웃룩":     "OutLook",
    "원드라이브": "OneDrive",
    "액세스":     "Access",
    "링크":       "Lync",
    "퍼블리셔":   "Publisher",
}

_ALWAYS_EXCLUDE = ["OneNote"]


def run_command(
    model: CommandModel,
    stop_event: threading.Event,
    on_stdout: callable,
    on_stderr: callable,
) -> ResultModel:
    started_at = __import__("datetime").datetime.now()
    start_time = time.monotonic()

    result = ResultModel(
        command=model.command,
        started_at=started_at,
    )

    try:
        proc = subprocess.Popen(
            model.command,
            cwd=model.working_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=True,
            encoding="cp949",
            errors="replace",
        )

        def _read_stream(stream, callback):
            for line in iter(stream.readline, ""):
                if stop_event.is_set():
                    break
                if line:
                    callback(line.rstrip("\n"))
            stream.close()

        t_out = threading.Thread(target=_read_stream, args=(proc.stdout, on_stdout), daemon=True)
        t_err = threading.Thread(target=_read_stream, args=(proc.stderr, on_stderr), daemon=True)
        t_out.start()
        t_err.start()

        deadline = start_time + model.timeout
        while proc.poll() is None:
            if stop_event.is_set():
                proc.kill()
                result.status = ResultStatus.ABORTED
                break
            if time.monotonic() > deadline:
                proc.kill()
                result.status = ResultStatus.TIMEOUT
                break
            time.sleep(0.05)

        t_out.join(timeout=2)
        t_err.join(timeout=2)

        if result.status not in (ResultStatus.ABORTED, ResultStatus.TIMEOUT):
            result.exit_code = proc.returncode
            result.status = ResultStatus.SUCCESS if proc.returncode == 0 else ResultStatus.FAILED

    except Exception as exc:
        result.stderr = str(exc)
        result.status = ResultStatus.FAILED

    result.finished_at = __import__("datetime").datetime.now()
    result.execution_ms = (time.monotonic() - start_time) * 1000
    return result


def build_office_xml(selected_apps: list[str]) -> str:
    excluded_ids = [
        APP_ID_MAP[name]
        for name in ALL_APPS
        if name not in selected_apps and name in APP_ID_MAP
    ] + _ALWAYS_EXCLUDE

    config = ET.Element("Configuration", ID=str(uuid.uuid4()))

    ET.SubElement(config, "Info", Description="예금보험공사")

    add = ET.SubElement(config, "Add", OfficeClientEdition="64", Channel="PerpetualVL2021")

    product = ET.SubElement(add, "Product", ID="ProPlus2021Volume", PIDKEY="")
    ET.SubElement(product, "Language", ID="ko-kr")
    for app_id in excluded_ids:
        ET.SubElement(product, "ExcludeApp", ID=app_id)

    lang_pack = ET.SubElement(add, "Product", ID="LanguagePack")
    ET.SubElement(lang_pack, "Language", ID="ko-kr")

    for name, value in [
        ("SharedComputerLicensing", "0"),
        ("FORCEAPPSHUTDOWN",        "FALSE"),
        ("DeviceBasedLicensing",    "0"),
        ("SCLCacheOverride",        "0"),
        ("AUTOACTIVATE",            "1"),
    ]:
        ET.SubElement(config, "Property", Name=name, Value=value)

    ET.SubElement(config, "Updates", Enabled="FALSE")
    ET.SubElement(config, "RemoveMSI")

    app_settings = ET.SubElement(config, "AppSettings")
    ET.SubElement(app_settings, "Setup", Name="Company", Value="KDIC")

    ET.indent(config, space="  ")
    return ET.tostring(config, encoding="unicode", xml_declaration=False)


def save_office_xml(selected_apps: list[str], output_dir: str = "office") -> Path:
    xml_str = build_office_xml(selected_apps)
    out_path = Path(output_dir) / "option.xml"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(xml_str, encoding="utf-8")
    return out_path