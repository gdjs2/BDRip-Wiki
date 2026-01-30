import sys
import logging
import tomllib
import tempfile

from typing import Any
from pathlib import Path
from constants import DEFAULT_OUTPUT_DIR, DEFAULT_OUTPUT_FORMAT, DEFAULT_PRESETS, VALID_ENCODERS, VALID_FORMATS, VALID_PRESETS

logger = logging.getLogger(__name__)

def load_config(path: Path = Path("./pyproject.toml")) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")
    with open(path, "rb") as f:
        data = tomllib.load(f)
    return data

def check_ffmpeg_path(ffmpeg_config: dict | None) -> str:
    if ffmpeg_config is None or ffmpeg_config.get("path") is None:
        logger.info("FFmpeg path not specified in configuration, using default 'ffmpeg'. Please make sure it is in your system PATH.")
        return "ffmpeg"
    return ffmpeg_config["path"]

def config_logger(log_config: dict[str, Any]):
    logging_config_dict = {
        "level": log_config.get("level", logging.INFO),
        "format": log_config.get("format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s"),
    }
    if "dest" not in log_config:
        logging_config_dict["stream"] = sys.stderr
    elif log_config["dest"] == "stdout":
        logging_config_dict["stream"] = sys.stdout
    elif log_config["dest"] == "stderr":
        logging_config_dict["stream"] = sys.stderr
    else:
        logging_config_dict["filename"] = log_config["dest"]
    logging.basicConfig(**logging_config_dict)

def display_config(config: dict[str, Any]):
    logger.info(f"Using configuration: {config}")

def check_bd_wiki_config(c: dict | None) -> dict | None:
    if c is None: 
        logger.error("bdrip-wiki configuration is None, which is required.")
        return None
    return c

def check_input_file(input_file: str | None) -> Path | None:
    if input_file is None:
        logger.error("Input file not specified in configuration.")
        return None
    input_path = Path(input_file)
    if not input_path.exists():
        logger.error(f"Input file does not exist: {input_file}")
        return None
    return Path(input_file)

def check_output_dir(output_dir: str | None) -> Path:
    if output_dir is None:
        logger.info(f"Output directory not specified in configuration, using default: {DEFAULT_OUTPUT_DIR}")
        return Path(DEFAULT_OUTPUT_DIR)
    output_dir_p = Path(output_dir)
    if not output_dir_p.exists():
        logger.info(f"Output directory does not exist, creating: {output_dir}")
        output_dir_p.mkdir(parents=True, exist_ok=True)
    return output_dir_p

def check_output_fmt(output_fmt: str | None) -> str:
    if output_fmt is None or output_fmt not in VALID_FORMATS:
        logger.info(f"Output format not specified or invalid in configuration, using default: {DEFAULT_OUTPUT_FORMAT}")
        return DEFAULT_OUTPUT_FORMAT
    return output_fmt

def check_pass_log_dir(pass_log_dir: str | None) -> Path:
    if pass_log_dir is None:
        tempdir = tempfile.mkdtemp(prefix="bdrip_wiki_pass_logs_")
        logger.info(f"2-pass encoding log directory not specified, using temporary directory: {tempdir}")
        return Path(tempdir)
    pass_log_dir_p = Path(pass_log_dir)
    if not pass_log_dir_p.exists():
        logger.info(f"2-pass encoding log directory does not exist, creating: {pass_log_dir}")
        pass_log_dir_p.mkdir(parents=True, exist_ok=True)
    return pass_log_dir_p
    
def check_ffmpeg_capture_options(bd_wiki_config: dict) -> tuple[bool, bool, Path]:
    capture_stderr = bd_wiki_config.get("capture_stderr", True)
    capture_stdout = bd_wiki_config.get("capture_stdout", True)
    if bd_wiki_config.get("capture_dir") is None:
        logger.info("FFmpeg capture directory not specified, using default './ffmpeg_logs'.")
    capture_dir = Path(bd_wiki_config.get("capture_dir", "./ffmpeg_logs"))
    return capture_stderr, capture_stdout, capture_dir

def check_encoders_config(c: dict | None, input_file: Path) -> list[dict]:
    ret_c = []
    if c is None:
        logger.warning("Encoders configuration is None, using empty configuration.")
        return ret_c

    for enc_c in c:
        # Check codec
        if "codec" not in enc_c:
            logger.error(f"Encoder configuration missing 'codec': {enc_c}, skipping this encoder.")
            continue
        codec = enc_c["codec"]
        if codec not in VALID_ENCODERS:
            logger.error(f"Unsupported codec specified: {codec}, supported codecs are: {VALID_ENCODERS}. Skipping this encoder.")
            continue
        # Check bitrate
        if enc_c.get("bitrate") is None:
            logger.error(f"Encoder configuration missing 'bitrate': {enc_c}, skipping this encoder.")
            continue
        bitrate = enc_c["bitrate"]
        # Check preset
        preset = None
        if enc_c.get("preset") is None or enc_c["preset"] not in VALID_PRESETS[codec]:
            logger.error(f"Encoder configuration missing or invalid 'preset': {enc_c}, using default preset: {DEFAULT_PRESETS[codec]}.")
            preset = DEFAULT_PRESETS[codec]
        else:
            preset = enc_c["preset"]
        # Check pass log
        # pass_log = enc_c.get("pass_log")
        # if pass_log is None:
        #     pass_log = f"ffmpeg2pass.{input_file.stem}.{codec}.log"
        #     logger.info(f"Pass log not specified for encoder {codec}, using default naming {pass_log}.")
        ret_c.append({
            "codec": codec,
            "bitrate": bitrate,
            "preset": preset,
            # "pass_log": pass_log
        })
    return ret_c

def write2file(dst_file: Path, content: str):
    dst_file.parent.mkdir(parents=True, exist_ok=True)
    with open(dst_file, "w") as f:
        f.write(content)