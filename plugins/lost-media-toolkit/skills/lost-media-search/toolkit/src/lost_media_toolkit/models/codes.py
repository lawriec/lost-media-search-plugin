"""The code of each error, by its exit code.

A code has one meaning and one exit code in all commands.
"""

from typing import Literal

type DefectCode = Literal["defect"]

type InputCode = Literal[
    "bad_query",
    "bad_range",
    "captions_not_read",
    "folder_exists",
    "invalid_index",
    "invalid_input",
    "invalid_name",
    "invalid_source",
    "no_comments_interface",
    "no_file",
    "no_investigation",
    "no_length",
    "no_query",
    "no_sound",
    "no_video",
    "no_wiki_api",
    "not_a_page",
    "not_for_this_site",
    "not_found",
    "not_media",
    "not_writable",
    "not_youtube",
    "resume_not_found",
    "title_search_off",
    "too_large",
    "too_many_sources",
    "torrent_busy",
    "two_date_filters",
    "two_site_filters",
    "two_type_filters",
    "unknown_check",
    "unknown_index",
    "unknown_model",
    "unknown_site",
    "unsupported_format",
    "usage",
    "use_http",
]

type SetupCode = Literal[
    "bad_certificate_file",
    "bad_key",
    "bad_ledger",
    "bad_proxy",
    "browser_not_installed",
    "browser_not_started",
    "checks_failed",
    "extra_missing",
    "libtorrent_not_loaded",
    "no_display",
    "no_ffmpeg",
    "no_free_port",
    "no_key",
    "program_missing",
    "program_not_started",
    "proxy_not_supported",
    "state_locked",
]

type ServiceCode = Literal[
    "address_refused",
    "bad_answer",
    "crawl_file_missing",
    "each_archive_failed",
    "each_crawl_failed",
    "file_not_ready",
    "form_changed",
    "http_status",
    "indexes_failed",
    "no_answer",
    "no_answer_text",
    "no_capture",
    "no_metadata",
    "no_peers",
    "no_range",
    "not_json",
    "page_failed",
    "page_refused",
    "part_not_complete",
    "program_failed",
    "program_timeout",
    "recitation",
    "request_refused",
    "session_stuck",
    "site_excluded",
    "video_not_read",
    "wiki_error",
]

type NetworkCode = Literal["certificate_not_trusted", "dead_proxy", "proxy_password"]

type LimitCode = Literal["cost_limit", "daily_limit", "kagi_limit", "rate_limited"]
