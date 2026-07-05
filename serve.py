from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import sys


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=".", **kwargs)


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    host = "127.0.0.1"

    try:
        with ThreadingHTTPServer((host, port), Handler) as httpd:
            print(f"Local webserver running at http://{host}:{port}/")
            print("Open http://127.0.0.1:8000/index.html in your browser")
            print("Press Ctrl+C to stop the server")
            httpd.serve_forever()
    except OSError as exc:
        if exc.errno == 10048:
            print(f"Port {port} is already in use. Trying {port + 1}...")
            with ThreadingHTTPServer((host, port + 1), Handler) as httpd:
                print(f"Local webserver running at http://{host}:{port + 1}/")
                print(f"Open http://127.0.0.1:{port + 1}/index.html in your browser")
                print("Press Ctrl+C to stop the server")
                httpd.serve_forever()
        else:
            raise


if __name__ == "__main__":
    main()
