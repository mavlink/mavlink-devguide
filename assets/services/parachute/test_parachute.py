import os
import unittest

# Importing mavutil sets MAVLINK_DIALECT if it is not set, so the default must be set before the import
os.environ.setdefault("MAVLINK_DIALECT", "development")

from pymavlink import mavutil  # noqa: E402
from pymavlink.dialects.v20 import development as mavlink  # noqa: E402


class UnittestMavlinkUDPConnection:
    """Class to handle MAVLink UDP connections"""

    def __init__(self, source_component: int = mavlink.MAV_COMP_ID_ONBOARD_COMPUTER):
        """Initialize UDP connections for unittests based on environment variables"""
        dialect = os.environ["MAVLINK_DIALECT"]
        udpin = os.getenv("MAVLINK_UDPIN", "udpin:localhost:14541")
        udpout = os.getenv("MAVLINK_UDPOUT", "udpout:localhost:14540")
        self.udpin = mavutil.mavlink_connection(udpin, dialect=dialect)
        self.udpout = mavutil.mavlink_connection(
            udpout, dialect=dialect, source_system=1, source_component=source_component
        )

    def close(self):
        """Close UDP connections"""
        self.udpin.close()
        self.udpout.close()


class ParachuteMavlinkTestCaseBase(unittest.TestCase):
    """Base class for parachute MAVLink test cases"""

    MSG_TIMEOUT = 3
    # Component that the test sends its commands as
    SOURCE_COMPONENT = mavlink.MAV_COMP_ID_ONBOARD_COMPUTER

    @classmethod
    def setUpClass(cls):
        cls.parachute_connection = UnittestMavlinkUDPConnection(cls.SOURCE_COMPONENT)

    @classmethod
    def tearDownClass(cls):
        cls.parachute_connection.close()

    def encode_and_send_mavlink_command_long(
        self,
        command: int,
        param1: float,
        param2: float = 0,
        param3: float = 0,
        param4: float = 0,
    ) -> None:
        """Encode and send a MAVLink COMMAND_LONG message"""
        msg = self.parachute_connection.udpout.mav.command_long_encode(
            self.parachute_connection.udpout.target_system,  # Target System
            self.parachute_connection.udpout.target_component,  # Target Component
            command,  # Command
            0,  # Confirmation
            param1,  # param1
            param2,  # param2
            param3,  # param3
            param4,  # param4
            0,  # param5 (unused)
            0,  # param6 (unused)
            0,  # param7: Response Target - flight-stack default
        )
        self.parachute_connection.udpout.mav.send(msg)

    def assert_mavlink_command_ack(self, command: int, result: int):
        """Assert that a COMMAND_ACK message is recieved"""
        ack = self.parachute_connection.udpin.recv_match(
            type="COMMAND_ACK", blocking=True, timeout=self.MSG_TIMEOUT
        )
        self.assertIsNotNone(ack, "Did not recieve a COMMAND_ACK message")
        self.assertEqual(
            ack.command, command, f"Did not recieve a COMMAND_ACK message for {command}"
        )
        self.assertEqual(ack.result, result, f"Did not recieve a {result} COMMAND_ACK message")

    def receive_parachute_status_with_assert(self) -> mavlink.MAVLink_parachute_status_message:
        """Assert that a PARACHUTE_STATUS message is recieved"""
        msg = self.parachute_connection.udpin.recv_match(
            type="PARACHUTE_STATUS", blocking=True, timeout=self.MSG_TIMEOUT
        )
        self.assertIsNotNone(msg, "Did not recieve a PARACHUTE_STATUS message")
        return msg

    def request_parachute_status(self) -> mavlink.MAVLink_parachute_status_message:
        """Request a PARACHUTE_STATUS message and return it"""
        self.encode_and_send_mavlink_command_long(
            mavlink.MAV_CMD_REQUEST_MESSAGE,
            mavlink.MAVLINK_MSG_ID_PARACHUTE_STATUS,
        )
        self.assert_mavlink_command_ack(
            mavlink.MAV_CMD_REQUEST_MESSAGE, mavlink.MAV_RESULT_ACCEPTED
        )
        return self.receive_parachute_status_with_assert()

    def do_parachute(self, action: int, result: int = mavlink.MAV_RESULT_ACCEPTED) -> None:
        """Send MAV_CMD_DO_PARACHUTE and assert the result"""
        self.encode_and_send_mavlink_command_long(mavlink.MAV_CMD_DO_PARACHUTE, action)
        self.assert_mavlink_command_ack(mavlink.MAV_CMD_DO_PARACHUTE, result)

    def reboot_parachute(self) -> None:
        """Reboot the parachute, which resets a latched deployment"""
        self.encode_and_send_mavlink_command_long(
            mavlink.MAV_CMD_PREFLIGHT_REBOOT_SHUTDOWN,
            mavlink.REBOOT_SHUTDOWN_ACTION_NONE,  # Autopilot
            mavlink.REBOOT_SHUTDOWN_ACTION_NONE,  # Companion
            mavlink.REBOOT_SHUTDOWN_ACTION_REBOOT,  # Component action
            mavlink.MAV_COMP_ID_PARACHUTE,  # Component ID
        )
        self.assert_mavlink_command_ack(
            mavlink.MAV_CMD_PREFLIGHT_REBOOT_SHUTDOWN, mavlink.MAV_RESULT_ACCEPTED
        )


class ParachuteBasicMavlinkMessagesTestCase(ParachuteMavlinkTestCaseBase):
    """Test cases for recieving basic MAVLink messages"""

    def test_heartbeat(self):
        """Test recieving a MAVLink heartbeat message from parachute"""
        msg = self.parachute_connection.udpin.recv_match(
            type="HEARTBEAT", blocking=True, timeout=self.MSG_TIMEOUT
        )
        self.assertIsNotNone(msg, "Did not recieve a HEARTBEAT message")
        self.assertEqual(
            msg.type, mavlink.MAV_TYPE_PARACHUTE, "HEARTBEAT message type is not parachute"
        )

    def test_component_information_basic_request(self):
        """Test requesting and receiving a parachute information basic message"""
        # Request component information basic message
        self.encode_and_send_mavlink_command_long(
            mavlink.MAV_CMD_REQUEST_MESSAGE,
            mavlink.MAVLINK_MSG_ID_COMPONENT_INFORMATION_BASIC,
        )
        self.assert_mavlink_command_ack(
            mavlink.MAV_CMD_REQUEST_MESSAGE, mavlink.MAV_RESULT_ACCEPTED
        )
        msg = self.parachute_connection.udpin.recv_match(
            type="COMPONENT_INFORMATION_BASIC", blocking=True, timeout=self.MSG_TIMEOUT
        )
        self.assertIsNotNone(msg, "Did not recieve a COMPONENT_INFORMATION_BASIC message")

    def test_parachute_status(self):
        """Test recieving a parachute status message"""
        self.receive_parachute_status_with_assert()


class MavlinkEnableDisableParachuteTestCase(ParachuteMavlinkTestCaseBase):
    """Test cases for enabling and disabling automatic release with MAV_CMD_DO_PARACHUTE"""

    def setUp(self):
        self.reboot_parachute()

    def test_enable(self):
        """Test PARACHUTE_ENABLE arms the ATS source"""
        self.do_parachute(mavlink.PARACHUTE_ENABLE)
        msg = self.request_parachute_status()
        self.assertTrue(msg.arm_status & mavlink.PARACHUTE_TRIGGER_FLAGS_ATS)

    def test_disable(self):
        """Test PARACHUTE_DISABLE disarms the automatic sources and no other source"""
        self.do_parachute(mavlink.PARACHUTE_ENABLE)
        armed = self.request_parachute_status().arm_status
        self.do_parachute(mavlink.PARACHUTE_DISABLE)
        msg = self.request_parachute_status()
        automatic = mavlink.PARACHUTE_TRIGGER_FLAGS_ATS | mavlink.PARACHUTE_TRIGGER_FLAGS_GEOFENCE
        self.assertEqual(msg.arm_status, armed & ~automatic)

    def test_enable_does_not_deploy(self):
        """Test that enabling and disabling automatic release does not deploy the parachute"""
        self.do_parachute(mavlink.PARACHUTE_ENABLE)
        self.do_parachute(mavlink.PARACHUTE_DISABLE)
        msg = self.request_parachute_status()
        self.assertEqual(msg.deployment_status, mavlink.PARACHUTE_DEPLOY_REASON_NONE)


class MavlinkDeployParachuteTestCase(ParachuteMavlinkTestCaseBase):
    """Test cases for releasing the parachute as an offboard component"""

    EXPECTED_REASON = mavlink.PARACHUTE_DEPLOY_REASON_OFFBOARD

    def setUp(self):
        self.reboot_parachute()

    def test_not_deployed_after_boot(self):
        """Test that the deployment reason is NONE before a release"""
        msg = self.request_parachute_status()
        self.assertEqual(msg.deployment_status, mavlink.PARACHUTE_DEPLOY_REASON_NONE)

    def test_release(self):
        """Test PARACHUTE_RELEASE deploys the parachute and reports the source as the reason"""
        self.do_parachute(mavlink.PARACHUTE_RELEASE)
        msg = self.request_parachute_status()
        self.assertEqual(msg.deployment_status, self.EXPECTED_REASON)

    def test_release_with_ats_disabled(self):
        """Test that disabling automatic release does not prevent a commanded release"""
        self.do_parachute(mavlink.PARACHUTE_DISABLE)
        self.do_parachute(mavlink.PARACHUTE_RELEASE)
        msg = self.request_parachute_status()
        self.assertEqual(msg.deployment_status, self.EXPECTED_REASON)

    def test_deployment_reason_is_latched(self):
        """Test that the deployment reason stays set after further commands"""
        self.do_parachute(mavlink.PARACHUTE_RELEASE)
        self.do_parachute(mavlink.PARACHUTE_DISABLE)
        self.do_parachute(mavlink.PARACHUTE_RELEASE)
        msg = self.request_parachute_status()
        self.assertEqual(msg.deployment_status, self.EXPECTED_REASON)

    def test_reboot_clears_deployment(self):
        """Test that the deployment reason is cleared by a reboot"""
        self.do_parachute(mavlink.PARACHUTE_RELEASE)
        self.reboot_parachute()
        msg = self.request_parachute_status()
        self.assertEqual(msg.deployment_status, mavlink.PARACHUTE_DEPLOY_REASON_NONE)


class MavlinkDeployParachuteFromAutopilotTestCase(MavlinkDeployParachuteTestCase):
    """Test cases for releasing the parachute as the autopilot component"""

    SOURCE_COMPONENT = mavlink.MAV_COMP_ID_AUTOPILOT1
    EXPECTED_REASON = mavlink.PARACHUTE_DEPLOY_REASON_FC


if __name__ == "__main__":
    unittest.main()
