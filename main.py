import argparse
import re
import sys

from requests import Session
from requests.adapters import HTTPAdapter
from requests.exceptions import RequestException, SSLError
from urllib3.util.retry import Retry
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.proxies import GenericProxyConfig


DEFAULT_PROXY_SCHEME = "http"
DEFAULT_PROXY_HOST = "127.0.0.1"
DEFAULT_PROXY_PORT = 7897


class TimeoutSession(Session):
    def __init__(self, timeout: int):
        super().__init__()
        self.timeout = timeout

    def request(self, method, url, **kwargs):
        kwargs.setdefault("timeout", self.timeout)
        return super().request(method, url, **kwargs)


def extract_video_id(value: str) -> str:
    value = value.strip()
    patterns = [
        r"(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/shorts/)([A-Za-z0-9_-]{11})",
        r"^([A-Za-z0-9_-]{11})$",
    ]

    for pattern in patterns:
        match = re.search(pattern, value)
        if match:
            return match.group(1)

    raise ValueError("请传入 11 位 YouTube video ID，或包含 video ID 的 YouTube URL。")


def make_http_client(timeout: int) -> TimeoutSession:
    session = TimeoutSession(timeout=timeout)
    retries = Retry(
        total=3,
        connect=3,
        read=3,
        backoff_factor=0.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
    )
    adapter = HTTPAdapter(max_retries=retries)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


def build_proxy_url(
    proxy: str | None,
    proxy_scheme: str,
    proxy_host: str,
    proxy_port: int,
    no_proxy: bool,
) -> str | None:
    if no_proxy:
        return None

    if proxy:
        return proxy

    return f"{proxy_scheme}://{proxy_host}:{proxy_port}"


def get_transcript(video_id_or_url: str, language: str = "en", proxy: str | None = None, timeout: int = 20):
    video_id = extract_video_id(video_id_or_url)
    proxy_config = GenericProxyConfig(http_url=proxy, https_url=proxy) if proxy else None
    api = YouTubeTranscriptApi(proxy_config=proxy_config, http_client=make_http_client(timeout))
    transcript = api.fetch(video_id, languages=(language,))
    return transcript.to_raw_data()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="打印 YouTube 视频的全部字幕。")
    parser.add_argument(
        "video",
        nargs="?",
        default="dQw4w9WgXcQ",
        help="YouTube video ID 或完整 URL，默认：dQw4w9WgXcQ",
    )
    parser.add_argument("-l", "--language", default="en", help="字幕语言代码，默认：en")
    parser.add_argument(
        "--proxy",
        default=None,
        help="完整代理地址；如果提供，会覆盖 --proxy-host/--proxy-port，例如：http://127.0.0.1:7897。",
    )
    parser.add_argument(
        "--proxy-scheme",
        default=DEFAULT_PROXY_SCHEME,
        help=f"代理协议，默认：{DEFAULT_PROXY_SCHEME}",
    )
    parser.add_argument(
        "--proxy-host",
        default=DEFAULT_PROXY_HOST,
        help=f"代理主机，默认：{DEFAULT_PROXY_HOST}",
    )
    parser.add_argument(
        "--proxy-port",
        type=int,
        default=DEFAULT_PROXY_PORT,
        help=f"代理端口，默认：{DEFAULT_PROXY_PORT}",
    )
    parser.add_argument("--no-proxy", action="store_true", help="不使用代理，直接连接 YouTube。")
    parser.add_argument("--timeout", type=int, default=20, help="请求超时时间（秒），默认：20")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    proxy_url = build_proxy_url(
        args.proxy,
        proxy_scheme=args.proxy_scheme,
        proxy_host=args.proxy_host,
        proxy_port=args.proxy_port,
        no_proxy=args.no_proxy,
    )
    try:
        data = get_transcript(args.video, language=args.language, proxy=proxy_url, timeout=args.timeout)
    except ValueError as error:
        print(f"参数错误：{error}", file=sys.stderr)
        sys.exit(2)
    except SSLError as error:
        print("连接 YouTube 时 SSL 握手失败。", file=sys.stderr)
        print("这通常是网络、代理、VPN、公司/校园网证书拦截，或本地代理未配置导致的。", file=sys.stderr)
        print("如果你在 Windows 上使用本地代理，可以这样运行：", file=sys.stderr)
        print(f"python main.py dQw4w9WgXcQ --proxy-port {DEFAULT_PROXY_PORT}", file=sys.stderr)
        print(f"原始错误：{error}", file=sys.stderr)
        sys.exit(1)
    except RequestException as error:
        print("连接 YouTube 失败，请检查网络、代理或 VPN 设置。", file=sys.stderr)
        print(f"原始错误：{error}", file=sys.stderr)
        sys.exit(1)

    for item in data:
        print(item)