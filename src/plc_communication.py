from snap7.logo import Logo
from threading import Lock

class PLCController:
    def __init__(self, ip_address, tsap_snap7=0x1000, tsap_logo=0x2000):
        self.ip_address = ip_address
        self.tsap_snap7 = tsap_snap7
        self.tsap_logo = tsap_logo
        self.client = None
        self.io_lock = Lock()
        self.is_connected = False

    def connect(self):
        try:
            self.client = Logo()
            self.client.connect(self.ip_address, self.tsap_snap7, self.tsap_logo)
            self.is_connected = True
            print("Successfully connected to PLC")
            return True
        except Exception as e:
            print(f"Connection error: {e}")
            self.is_connected = False
            return False

    def read_bit(self, vm_address: str) -> int:
        if not self.client or not self.is_connected:
            raise ConnectionError("Not connected to PLC")
        try:
            with self.io_lock:
                return self.client.read(vm_address)
        except Exception as e:
            print(f"Read error at {vm_address}: {e}")
            return -1

    def write_bit(self, vm_address: str, value: int):
        if not self.client or not self.is_connected:
            raise ConnectionError("Not connected to PLC")
        try:
            with self.io_lock:
                self.client.write(vm_address, value)
        except Exception as e:
            print(f"Write error at {vm_address}: {e}")

    def disconnect(self):
        if self.client:
            self.client.disconnect()
            self.is_connected = False
            print("Disconnected from PLC")