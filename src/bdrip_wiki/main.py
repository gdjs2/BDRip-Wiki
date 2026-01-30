import logging

from ffmpeg_utils import two_pass_encoding
from utils import check_encoders_config, check_ffmpeg_capture_options, check_ffmpeg_path, check_output_fmt, check_pass_log_dir, load_config, config_logger, display_config, check_bd_wiki_config, check_input_file, check_output_dir

logger = logging.getLogger(__name__)

def main():
    # Load configurations
    config = load_config()

    tool_config = config.get("tool", {})
    # Set up logger
    config_logger(tool_config.get("logging", {}))

    ffmpeg_path = check_ffmpeg_path(tool_config.get("ffmpeg"))

    # Display loaded configuration
    display_config(config)

    bd_wiki_config = check_bd_wiki_config(tool_config.get("bdrip-wiki"))
    if bd_wiki_config is None:
        exit(-1)

    input_file = check_input_file(bd_wiki_config.get("input_file"))
    if input_file is None:
        exit(-1)
    
    output_dir = check_output_dir(bd_wiki_config.get("output_dir"))
    output_fmt = check_output_fmt(bd_wiki_config.get("output_format"))

    pass_log_dir = check_pass_log_dir(bd_wiki_config.get("pass_log_dir"))

    capture_stderr, capture_stdout, capture_dir = check_ffmpeg_capture_options(bd_wiki_config)
    
    encoders = check_encoders_config(bd_wiki_config.get("encoders"), input_file)
    if encoders is None:
        logger.error("No valid encoders found in configuration, exiting.")
        exit(-1)
    
    for encoder in encoders:
        output_file = output_dir / f"{input_file.stem}.{encoder['codec']}.{output_fmt}"
        codec = encoder["codec"]
        bitrate = encoder["bitrate"]
        preset = encoder["preset"]
        pass_log = pass_log_dir / f"ffmpeg2pass.{input_file.stem}.{codec}.log"

        two_pass_encoding(
            ffmpeg_path = ffmpeg_path,
            input_file = str(input_file),
            output_file = str(output_file),
            codec = codec,
            bitrate = bitrate,
            preset = preset,
            pass_log = str(pass_log),
            capture_stderr = capture_stderr,
            capture_stdout = capture_stdout,
            capture_dir = capture_dir
        )

if __name__ == "__main__":
    main()
