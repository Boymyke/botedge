import asyncio
import os
import sys
import logging
import shutil
from pathlib import Path

logger = logging.getLogger(__name__)

class WhatsAppManager:
    def __init__(self):
        self.process = None
        self.status = "disconnected"
        self.qr_code = None
        self.backend_dir = Path(__file__).resolve().parent.parent
        self.bridge_dir = self.backend_dir / "whatsapp-bridge"
        self.read_task = None

    async def start(self):
        if self.process:
            return

        binary_name = "whatsapp-bridge.exe" if sys.platform == "win32" else "whatsapp-bridge"
        binary_path = self.bridge_dir / binary_name

        if not binary_path.exists():
            self.status = "disconnected"
            return

        try:
            self.process = await asyncio.create_subprocess_exec(
                str(binary_path),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT,
                cwd=str(self.bridge_dir)
            )
            self.status = "disconnected"
            self.read_task = asyncio.create_task(self._read_output())
        except Exception as e:
            logger.error(f"Failed to start WhatsApp bridge process: {e}")
            self.status = "disconnected"

    async def _read_output(self):
        try:
            while self.process and self.process.stdout:
                line_bytes = await self.process.stdout.readline()
                if not line_bytes:
                    break
                line = line_bytes.decode("utf-8", errors="ignore").strip()
                if not line:
                    continue

                if line.startswith("WHATSAPP_STATUS:"):
                    new_status = line.split(":", 1)[1].strip().lower()
                    self.status = new_status
                    if new_status in ("connected", "sync_complete", "logged_out"):
                        self.qr_code = None
                elif line.startswith("QR_CODE_DATA:"):
                    self.qr_code = line.split(":", 1)[1].strip()
                    self.status = "pairing"

            exit_code = await self.process.wait()
            logger.info(f"WhatsApp bridge process exited with code {exit_code}")
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Error reading WhatsApp bridge output: {e}")
        finally:
            self.status = "disconnected"
            self.process = None
            self.qr_code = None

    async def stop(self):
        if self.read_task:
            self.read_task.cancel()
            self.read_task = None

        if self.process:
            try:
                self.process.terminate()
                await self.process.wait()
            except Exception:
                pass
            self.process = None

        self.status = "disconnected"
        self.qr_code = None

    async def logout(self):
        await self.stop()

        db_path = self.bridge_dir / "store" / "whatsapp.db"
        msg_db_path = self.bridge_dir / "store" / "messages.db"

        if db_path.exists():
            try:
                os.remove(db_path)
            except Exception:
                pass

        if msg_db_path.exists():
            try:
                os.remove(msg_db_path)
            except Exception:
                pass

        await self.start()

manager = WhatsAppManager()
