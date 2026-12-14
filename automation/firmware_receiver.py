from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import hmac
import os
import tempfile
import sys


PORT = 8765
MAX_SIZE = 4096

SAVE_DIR = Path(
    "/mnt/d/Yocto_Automation/firmware/transfer-test"
)

TOKEN_FILE = Path.home() / ".config/yocto-transfer/token"


class FirmwareReceiver(BaseHTTPRequestHandler):

    def setup(self):
        super().setup()
        self.connection.settimeout(15)

    def do_POST(self):

        if self.path != "/upload/test-transfer.txt":
            self.send_error(404, "Invalid upload path")
            return

        expected = f"Bearer {self.server.transfer_token}"
        received = self.headers.get("Authorization", "")

        if not hmac.compare_digest(
            received.encode(), expected.encode()
        ):
            self.send_error(401, "Unauthorized")
            return

        if self.headers.get("Transfer-Encoding"):
            self.send_error(400, "Unsupported encoding")
            return

        try:
            lengths = self.headers.get_all("Content-Length", [])

            if len(lengths) != 1:
                raise ValueError

            length = int(lengths[0])

        except ValueError:
            self.send_error(400, "Invalid file size")
            return

        if length <= 0 or length > MAX_SIZE:
            self.send_error(413, "Invalid file size")
            return

        temporary_path = None

        try:
            data = self.rfile.read(length)

            if len(data) != length:
                self.send_error(400, "Incomplete file")
                return

            SAVE_DIR.mkdir(parents=True, exist_ok=True)

            destination = SAVE_DIR / "test-transfer.txt"

            with tempfile.NamedTemporaryFile(
                dir=SAVE_DIR, delete=False
            ) as temporary:

                temporary_path = Path(temporary.name)
                temporary.write(data)

            os.replace(temporary_path, destination)

        except OSError:
            self.send_error(500, "File transfer failed")
            return

        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

        print(f"File received: {destination}")
        print(f"Received bytes: {len(data)}")

        self.send_response(200)
        self.end_headers()

        self.wfile.write(b"File received successfully\n")


def main():

    if len(sys.argv) != 2:
        print("Usage: python3 firmware_receiver.py <tailscale_ip>")
        return 1

    bind_ip = sys.argv[1]

    token = TOKEN_FILE.read_text().strip()

    if not token:
        print("ERROR: Authentication token is empty")
        return 1

    server = HTTPServer(
        (bind_ip, PORT),
        FirmwareReceiver
    )

    server.transfer_token = token

    print("===== PRIVATE FIRMWARE RECEIVER =====")
    print(f"Listening on: {bind_ip}:{PORT}")
    print(f"Storage directory: {SAVE_DIR}")
    print("Waiting for test file...")
    print("Press Ctrl+C to stop the receiver.")

    try:
        server.serve_forever()

    except KeyboardInterrupt:
        print("\nReceiver stopped")

    finally:
        server.server_close()

    return 0


if __name__ == "__main__":
    sys.exit(main())
