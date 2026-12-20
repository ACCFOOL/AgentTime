"""Task-local TCP loopback -> the one host model-only Unix socket."""

import socket
import socketserver
import threading


class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as upstream:
            upstream.connect("/logs/agent/model-channel.sock")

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
            thread.join(timeout=1)


class Server(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == "__main__":
    with Server(("127.0.0.1", 18765), Handler) as server:
        server.serve_forever()
