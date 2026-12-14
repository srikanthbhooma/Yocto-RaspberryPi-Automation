from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import hashlib
import hmac
import os
import re
import tempfile
import sys


PORT = 8765
CHUNK_SIZE = 65536
MAX_SIZE = 512 * 1024 * 1024

BASE_DIR = Path("/mnt/d/Yocto_Automation/firmware")

TOKEN_FILE = Path.home() / ".config/yocto-transfer/token"


class FirmwareReceiver(BaseHTTPRequestHandler):

    def setup(self):

        super().setup()

        self.connection.settimeout(60)

    def authenticate(self):

        expected = f"Bearer {self.server.transfer_token}"

        received = self.headers.get("Authorization", "")

        return hmac.compare_digest(
            received.encode(),
            expected.encode()
        )

    def validate_filename(self, filename):

        if self.server.mode == "test":

            return filename in (
                "test-transfer.txt",
                "test-large.bin"
            )

        if filename == "SHA256SUMS.txt":
            return True

        return re.fullmatch(
            r"core-image-base-[A-Za-z0-9._+-]+"
            r"\.wic\.(bz2|bmap)",
            filename
        ) is not None

    def receive_file(self, filename, length, expected_hash):

        temporary_path = None

        destination = self.server.save_dir / filename

        sha256 = hashlib.sha256()

        remaining = length

        try:

            with tempfile.NamedTemporaryFile(
                dir=self.server.save_dir,
                delete=False
            ) as temporary:

                temporary_path = Path(temporary.name)

                while remaining > 0:

                    chunk = self.rfile.read(
                        min(CHUNK_SIZE, remaining)
                    )

                    if not chunk:

                        self.send_error(
                            400, "Incomplete file"
                        )

                        return

                    temporary.write(chunk)

                    sha256.update(chunk)

                    remaining -= len(chunk)

                temporary.flush()

                os.fsync(temporary.fileno())

            actual_hash = sha256.hexdigest()

            if not hmac.compare_digest(
                actual_hash, expected_hash
            ):

                print("ERROR: Checksum mismatch")

                self.send_error(
                    422, "Checksum mismatch"
                )

                return

            os.replace(temporary_path, destination)

            print()
            print(f"File received: {destination}")
            print(f"Received bytes: {length}")
            print(f"SHA256: {actual_hash}")
            print("Checksum verification: PASS")

            self.send_response(200)

            self.end_headers()

            self.wfile.write(
                b"File received and verified successfully\n"
            )

        except OSError as error:

            print(f"ERROR: {error}")

            self.send_error(500, "File transfer failed")

        finally:

            if temporary_path is not None:

                temporary_path.unlink(missing_ok=True)

    def do_POST(self):

        if not self.authenticate():

            self.send_error(401, "Unauthorized")

            return

        if not self.path.startswith("/upload/"):

            self.send_error(404, "Invalid upload path")

            return

        filename = self.path[len("/upload/"):]

        if not self.validate_filename(filename):

            self.send_error(400, "Invalid filename")

            return

        if self.headers.get("Transfer-Encoding"):

            self.send_error(400, "Unsupported encoding")

            return

        try:

            lengths = self.headers.get_all(
                "Content-Length", []
            )

            if len(lengths) != 1:
                raise ValueError

            length = int(lengths[0])

        except ValueError:

            self.send_error(400, "Invalid file size")

            return

        limit = MAX_SIZE

        if filename == "SHA256SUMS.txt":
            limit = 65536

        elif filename.endswith(".bmap"):
            limit = 4 * 1024 * 1024

        if length <= 0 or length > limit:

            self.send_error(413, "Invalid file size")

            return

        expected_hash = self.headers.get(
            "X-SHA256", ""
        ).lower()

        if not re.fullmatch(
            r"[0-9a-f]{64}", expected_hash
        ):

            self.send_error(400, "Invalid SHA256 header")

            return

        # Allow at most three files in a firmware session.
        destination = self.server.save_dir / filename

        if self.server.mode == "firmware":

            existing = list(self.server.save_dir.iterdir())

            if not destination.exists() and len(existing) >= 3:

                self.send_error(409, "Session file limit reached")

                return

        self.receive_file(
            filename,
            length,
            expected_hash
        )


def main():

    if len(sys.argv) != 3 or sys.argv[2] not in (
        "test", "firmware"
    ):

        print(
            "Usage: python3 firmware_receiver.py "
            "<tailscale_ip> <test|firmware>"
        )

        return 1

    bind_ip = sys.argv[1]

    mode = sys.argv[2]

    token = TOKEN_FILE.read_text().strip()

    if not token:

        print("ERROR: Authentication token is empty")

        return 1

    BASE_DIR.mkdir(parents=True, exist_ok=True)

    if mode == "test":

        save_dir = BASE_DIR / "large-transfer-test"

        save_dir.mkdir(exist_ok=True)

    else:

        save_dir = Path(
            tempfile.mkdtemp(
                prefix="build-",
                dir=BASE_DIR
            )
        )

    server = HTTPServer(
        (bind_ip, PORT),
        FirmwareReceiver
    )

    server.transfer_token = token
    server.save_dir = save_dir
    server.mode = mode

    print("===== PRIVATE FIRMWARE RECEIVER V2 =====")

    print(f"Mode: {mode}")
    print(f"Listening on: {bind_ip}:{PORT}")
    print(f"Storage directory: {save_dir}")
    print("Maximum image size: 512 MiB")
    print("Chunk size: 64 KiB")
    print("SHA256 verification: Enabled")
    print("Waiting for file transfer...")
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
