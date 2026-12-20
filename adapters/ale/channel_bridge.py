"""Fixed-destination stream bridge. No credentials, routing API, or subprocesses."""

import argparse
import socket
import socketserver
import threading


def bridge_server(address, *, unix_path=None, tcp_target=None):
    if (unix_path is None) == (tcp_target is None):
        raise ValueError("one fixed upstream required")

    class Handler(socketserver.BaseRequestHandler):
        def handle(self):
            upstream = socket.socket(
                socket.AF_UNIX if unix_path else socket.AF_INET, socket.SOCK_STREAM
            )
            try:
                upstream.settimeout(180)
                self.request.settimeout(180)
                upstream.connect(unix_path if unix_path else tcp_target)

                def pump(source, target):
                    try:
                        while data := source.recv(65536):
                            target.sendall(data)
                    except OSError:
                        pass
                    finally:
                        try:
                            target.shutdown(socket.SHUT_WR)
                        except OSError:
                            pass

                thread = threading.Thread(
                    target=pump, args=(self.request, upstream), daemon=True
                )
                thread.start()
                pump(upstream, self.request)
                thread.join(timeout=2)
            finally:
                upstream.close()

    class Server(socketserver.ThreadingMixIn, socketserver.TCPServer):
        daemon_threads = True
        allow_reuse_address = True
        slots = threading.BoundedSemaphore(32)

        def process_request(self, request, client_address):
            if not self.slots.acquire(blocking=False):
                self.shutdown_request(request)
                return
            super().process_request(request, client_address)

        def process_request_thread(self, request, client_address):
            try:
                super().process_request_thread(request, client_address)
            finally:
                self.slots.release()

        def handle_error(self, request, client_address):
            pass

    return Server(address, Handler)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--unix", required=True)
    args = parser.parse_args()
    with bridge_server(("0.0.0.0", 3128), unix_path=args.unix) as server:
        server.serve_forever()
