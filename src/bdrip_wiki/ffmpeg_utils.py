import ffmpeg
import logging

from pathlib import Path
from utils import write2file
from constants import PASS_OPT

logger = logging.getLogger(__name__)

def _first_pass_encoding(
        ffmpeg_path: str,
        input_file: str,
        codec: str,
        bitrate: int,
        preset: str,
        pass_log_file: str,
        capture_stderr: bool,
        capture_stdout: bool,
):
    import os

    output_args = {
        "vcodec": codec,
        "video_bitrate": bitrate,
        "an": None,
        "f": "null",
        "y": None,
        "preset": preset
    }

    if codec not in PASS_OPT:
        raise ValueError(f"Unsupported codec for two-pass encoding: {codec}")
    output_args.update(PASS_OPT.get(codec, lambda p: {"pass": p})(1, pass_log_file))

    stream = (
        ffmpeg
        .input(input_file)
        .output(
            os.devnull,
            **output_args
        )
    )

    try:
        out, err = stream.run(overwrite_output=True, cmd=ffmpeg_path, capture_stdout=capture_stdout, capture_stderr=capture_stderr)
    except ffmpeg.Error as e:
        logger.error("Error during first pass encoding: %s", e)
    
    return out, err

def _second_pass_encoding(
        ffmpeg_path: str,
        input_file: str,
        output_file: str,
        codec: str,
        bitrate: int,
        preset: str,
        pass_log_file: str,
        capture_stderr: bool,
        capture_stdout: bool
):  
    output_args = {
        "vcodec": codec,
        "video_bitrate": bitrate,
        "c:a": "copy",
        "preset": preset,
        "y": None
    }

    if codec not in PASS_OPT:
        raise ValueError(f"Unsupported codec for two-pass encoding: {codec}")
    output_args.update(PASS_OPT.get(codec, lambda p: {"pass": p})(2, pass_log_file))

    stream = (
        ffmpeg
        .input(input_file)
        .output(
            output_file,
            **output_args
        )
    )

    try:
        out, err = stream.run(overwrite_output=True, cmd=ffmpeg_path, capture_stdout=capture_stdout, capture_stderr=capture_stderr)
    except ffmpeg.Error as e:
        logger.error("Error during second pass encoding: %s", e)
    
    return out, err

def two_pass_encoding(
        ffmpeg_path: str,
        input_file: str,
        output_file: str,
        codec: str,
        bitrate: int,
        preset: str,
        pass_log: str,
        capture_stderr: bool,
        capture_stdout: bool,
        capture_dir: Path
):
    logger.info("Starting two-pass encoding with input: %s, output: %s, codec: %s, bitrate: %d, preset: %s, pass_log: %s, capture_stderr: %s, capture_stdout: %s, capture_dir: %s",
                input_file, output_file, codec, bitrate, preset, pass_log, capture_stderr, capture_stdout, capture_dir)

    if not Path(input_file).exists():
        logger.error("Input file does not exist: %s", input_file)
        return 

    logger.info("Starting first pass encoding for input: %s", input_file)
    out, err = _first_pass_encoding(ffmpeg_path, input_file, codec, bitrate, preset, pass_log, capture_stderr, capture_stdout)
    if out: 
        dst_file = capture_dir / f"{Path(input_file).stem}.{codec}.ffmpeg_stdout.1pass.log"
        write2file(dst_file, out.decode())
        logger.info("Write first pass stdout log to %s", dst_file)
    if err: 
        dst_file = capture_dir / f"{Path(input_file).stem}.{codec}.ffmpeg_stderr.1pass.log"
        write2file(dst_file, err.decode())
        logger.info("Write first pass stderr log to %s", dst_file)

    logger.info("Starting second pass encoding for input: %s, output: %s", input_file, output_file)
    out, err = _second_pass_encoding(ffmpeg_path, input_file, output_file, codec, bitrate, preset, pass_log, capture_stderr, capture_stdout)
    if out: 
        dst_file = capture_dir / f"{Path(input_file).stem}.{codec}.ffmpeg_stdout.2pass.log"
        write2file(dst_file, out.decode())
        logger.info("Write second pass stdout log to %s", dst_file)
    if err:
        dst_file = capture_dir / f"{Path(input_file).stem}.{codec}.ffmpeg_stderr.2pass.log"
        write2file(dst_file, err.decode())
        logger.info("Write second pass stderr log to %s", dst_file)

    logger.info("Two-pass encoding completed for input: %s, output: %s", input_file, output_file)