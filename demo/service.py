"""Run Python's existing static HTTP service on a loopback port."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class QuietHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/health.txt":
            self.send_error(404)
            return
        super().do_GET()

    def do_HEAD(self):
        if self.path != "/health.txt":
            self.send_error(404)
            return
        super().do_HEAD()

    def log_message(self, *args):
        pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", required=True)
    parser.add_argument("--port", type=int, default=0)
    args = parser.parse_args()
    factory = partial(QuietHandler, directory=args.directory)
    with ThreadingHTTPServer(("127.0.0.1", args.port), factory) as server:
        print(f"READY {server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
