VALID_ENCODERS = ["libx264", "libx265"]

VALID_PRESETS = {
    "libx264": ["ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow", "slower", "veryslow"],
    "libx265": ["ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow", "slower", "veryslow"],
}

VALID_FORMATS = ["mkv", "mp4", "mov"]

DEFAULT_OUTPUT_FORMAT = VALID_FORMATS[0]

PASS_OPT = {
    "libx264": lambda p, log_file: {"pass": p, "passlogfile": log_file},
    "libx265": lambda p, log_file: {"x265-params": f"pass={p}:stats={log_file}"},
}

DEFAULT_OUTPUT_DIR = "bdrip_wiki_output"
DEFAULT_PRESETS = {
    "libx264": "medium",
    "libx265": "medium",
}