import datetime
import os
import threading
import time

from pymavlink import mavutil
from pymavlink.dialects.v20 import development as mavlink


class ParachuteMavlinkUDPConnection:
    """Class to handle parachute's MAVLink v2 UDP connections"""

    def __init__(self, udpin_conn: str, udpout_conn: str, dialect: str) -> None:
        """Initialize UDP connections"""
        # Setting MAVLink version and dialect
        os.environ["MAVLINK20"] = "1"
        os.environ["MAVLINK_DIALECT"] = dialect
        # Setting up UDP connections
        self.udpin = mavutil.mavlink_connection(udpin_conn, dialect=dialect)
        self.udpout = mavutil.mavlink_connection(
            udpout_conn,
            dialect=dialect,
            source_system=Parachute.SYSTEM_ID,
            source_component=mavlink.MAV_COMP_ID_PARACHUTE,
        )

    def close(self):
        """Close UDP connections"""
        self.udpin.close()
        self.udpout.close()


class Parachute:
    """Parachute class that uses MAVLink v2 UDP to broadcast heartbeat/status and handle commands"""

    SYSTEM_ID = 1

    def __init__(
        self,
        dialect: str,
        time_manufacture_s: int,
        vendor_name: bytes,
        model_name: bytes,
        software_version: bytes,
        hardware_version: bytes,
        serial_number: bytes,
        parachute_packed_date: bytes,
    ) -> None:
        # Initialize parachute info and status
        self.info = mavlink.MAVLink_component_information_basic_message(
            time_boot_ms=0,
            capabilities=0,
            time_manufacture_s=time_manufacture_s,
            vendor_name=vendor_name,
            model_name=model_name,
            software_version=software_version,
            hardware_version=hardware_version,
            serial_number=serial_number,
        )
        self.parachute_packed_date = parachute_packed_date
        self.reset()
        # Start parachute MAVLink UDP connections
        self.mavlink_udp_connection = ParachuteMavlinkUDPConnection(
            udpin_conn="udpin:localhost:14540",
            udpout_conn="udpout:localhost:14541",
            dialect=dialect,
        )
        # Start publishing heartbeat at 1Hz
        self.heartbeat_thread_event = threading.Event()
        heartbeat_thread = threading.Thread(
            target=self.stream_heartbeat,
            daemon=True,
        )
        heartbeat_thread.start()
        self.heartbeat_thread_event.set()
        # Start publish parachute status at 1Hz
        self.parachute_status_thread_event = threading.Event()
        parachute_status_thread = threading.Thread(
            target=self.stream_parachute_status,
            daemon=True,
        )
        parachute_status_thread.start()
        self.parachute_status_thread_event.set()

    def reset(self) -> None:
        """Set the status that the parachute has after a (re)boot"""
        self.status = mavlink.MAVLink_parachute_status_message(
            time_boot_ms=0,
            error_status=0,
            # Sources that can be commanded are armed. Automatic release (ATS) is disabled.
            arm_status=mavlink.PARACHUTE_TRIGGER_FLAGS_FC | mavlink.PARACHUTE_TRIGGER_FLAGS_OFFBOARD,
            deployment_status=mavlink.PARACHUTE_DEPLOY_REASON_NONE,
            safety_status=mavlink.PARACHUTE_SAFETY_FLAGS_GROUND_CLEARED,
            ats_arm_altitude=50,
            parachute_packed_date=self.parachute_packed_date,
        )

    def stream_heartbeat(self) -> None:
        """Stream parachute heartbeat at 1Hz"""
        while True:
            self.heartbeat_thread_event.wait()
            self.mavlink_udp_connection.udpout.mav.heartbeat_send(
                mavlink.MAV_TYPE_PARACHUTE,
                mavlink.MAV_AUTOPILOT_INVALID,
                0,
                0,
                mavlink.MAV_STATE_ACTIVE,
            )
            time.sleep(1)

    def stream_parachute_status(self) -> None:
        """Stream parachute status at 1Hz"""
        while True:
            self.parachute_status_thread_event.wait()
            self.mavlink_udp_connection.udpout.mav.send(self.status)
            time.sleep(1)

    def listen_for_commands(self) -> None:
        """Listen for MAVLink commands"""
        while True:
            msg = self.mavlink_udp_connection.udpin.recv_match(type="COMMAND_LONG", blocking=True)
            if msg:
                self.handle_command_long(msg)

    def handle_command_long(self, msg: mavlink.MAVLink_command_long_message) -> None:
        """Handle MAVLink command long messages"""
        if msg.command == mavlink.MAV_CMD_REQUEST_MESSAGE:
            self.handle_command_request_message(msg)
        elif msg.command == mavlink.MAV_CMD_DO_PARACHUTE:
            self.handle_command_do_parachute(msg)
        elif msg.command == mavlink.MAV_CMD_PREFLIGHT_REBOOT_SHUTDOWN:
            self.handle_command_reboot(msg)
        else:
            self.mavlink_udp_connection.udpout.mav.command_ack_send(
                msg.command, result=mavlink.MAV_RESULT_UNSUPPORTED
            )

    def handle_command_request_message(self, msg: mavlink.MAVLink_command_long_message) -> None:
        """Handle MAVLink request message command"""
        if msg.param1 == mavlink.MAVLINK_MSG_ID_PARACHUTE_STATUS:
            self.mavlink_udp_connection.udpout.mav.command_ack_send(
                msg.command, result=mavlink.MAV_RESULT_ACCEPTED
            )
            self.mavlink_udp_connection.udpout.mav.send(self.status)
        elif msg.param1 == mavlink.MAVLINK_MSG_ID_COMPONENT_INFORMATION_BASIC:
            self.mavlink_udp_connection.udpout.mav.command_ack_send(
                msg.command, result=mavlink.MAV_RESULT_ACCEPTED
            )
            self.mavlink_udp_connection.udpout.mav.send(self.info)
        else:
            self.mavlink_udp_connection.udpout.mav.command_ack_send(
                msg.command, result=mavlink.MAV_RESULT_DENIED
            )

    def handle_command_do_parachute(self, msg: mavlink.MAVLink_command_long_message) -> None:
        """Handle MAVLink do parachute command"""
        result = mavlink.MAV_RESULT_DENIED
        if msg.param1 == mavlink.PARACHUTE_ENABLE:
            # Enable automatic release. The emulator has no geofence, so only the ATS is armed.
            self.status.arm_status |= mavlink.PARACHUTE_TRIGGER_FLAGS_ATS
            result = mavlink.MAV_RESULT_ACCEPTED
        elif msg.param1 == mavlink.PARACHUTE_DISABLE:
            # Disable automatic release. Commanded and manual release are not affected.
            self.status.arm_status &= ~(
                mavlink.PARACHUTE_TRIGGER_FLAGS_ATS | mavlink.PARACHUTE_TRIGGER_FLAGS_GEOFENCE
            )
            result = mavlink.MAV_RESULT_ACCEPTED
        elif msg.param1 == mavlink.PARACHUTE_RELEASE:
            # A command from the autopilot component of the own system is attributed to the flight
            # controller, a command from any other sender to the offboard source.
            if (
                msg.get_srcSystem() == self.SYSTEM_ID
                and msg.get_srcComponent() == mavlink.MAV_COMP_ID_AUTOPILOT1
            ):
                source = mavlink.PARACHUTE_TRIGGER_FLAGS_FC
                reason = mavlink.PARACHUTE_DEPLOY_REASON_FC
            else:
                source = mavlink.PARACHUTE_TRIGGER_FLAGS_OFFBOARD
                reason = mavlink.PARACHUTE_DEPLOY_REASON_OFFBOARD
            if self.status.deployment_status != mavlink.PARACHUTE_DEPLOY_REASON_NONE:
                # Already triggered: the reason is latched and is not overwritten
                result = mavlink.MAV_RESULT_ACCEPTED
            elif not self.status.arm_status & source:
                result = mavlink.MAV_RESULT_FAILED
            elif not self.status.safety_status & mavlink.PARACHUTE_SAFETY_FLAGS_GROUND_CLEARED:
                result = mavlink.MAV_RESULT_TEMPORARILY_REJECTED
            else:
                result = mavlink.MAV_RESULT_ACCEPTED
                self.status.deployment_status = reason
        self.mavlink_udp_connection.udpout.mav.command_ack_send(msg.command, result=result)

    def handle_command_reboot(self, msg: mavlink.MAVLink_command_long_message) -> None:
        """Handle MAVLink reboot command for this component. Resets the latched status."""
        if msg.param3 == mavlink.REBOOT_SHUTDOWN_ACTION_REBOOT and msg.param4 in (
            0,
            mavlink.MAV_COMP_ID_PARACHUTE,
        ):
            self.reset()
            result = mavlink.MAV_RESULT_ACCEPTED
        else:
            result = mavlink.MAV_RESULT_DENIED
        self.mavlink_udp_connection.udpout.mav.command_ack_send(msg.command, result=result)


if __name__ == "__main__":
    # Create parachute object and start listening for commands
    parachute = Parachute(
        dialect="development",
        time_manufacture_s=int(time.time()),
        vendor_name=b"Vendor",
        model_name=b"Model",
        software_version=b"1.2.3",
        hardware_version=b"4.5.6",
        serial_number=b"123456",
        parachute_packed_date=datetime.date.today().strftime("%Y-%m-%d").encode(),
    )
    parachute.listen_for_commands()
