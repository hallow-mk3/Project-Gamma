"""
PORTAL-01
Module 5: Instrumentation & DAQ - Hardware Device Registry

Central manager registering physical device drivers, emulator instances,
and managing multi-channel device topologies.
"""

from typing import Dict, List, Optional
from instrumentation.base import BaseSensorDevice, HardwareDeviceInfo


class HardwareRegistry:
    """
    Registry for discovered and configured hardware instruments.
    """

    def __init__(self):
        self._devices: Dict[str, BaseSensorDevice] = {}

    def register_device(self, device: BaseSensorDevice) -> None:
        info = device.get_device_info()
        self._devices[info.device_id] = device

    def get_device(self, device_id: str) -> Optional[BaseSensorDevice]:
        return self._devices.get(device_id)

    def list_devices(self) -> List[HardwareDeviceInfo]:
        return [dev.get_device_info() for dev in self._devices.values()]

    def connect_all(self) -> Dict[str, bool]:
        status = {}
        for dev_id, dev in self._devices.items():
            status[dev_id] = dev.connect()
        return status

    def disconnect_all(self) -> None:
        for dev in self._devices.values():
            if dev.is_connected():
                dev.disconnect()
