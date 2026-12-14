# Parachute Protocol

The parachute protocol allows a parachute recovery system to report its state, and to be commanded by a flight controller or ground station.

MAVLink provides the following messages and commands:

- [PARACHUTE_STATUS](#PARACHUTE_STATUS): Reports which trigger sources are armed, why the parachute deployed, safety and readiness flags, and errors.

  - Emitted at 1 Hz and on every change.

- [MAV_CMD_DO_PARACHUTE](#MAV_CMD_DO_PARACHUTE): Enables or disables automatic release, or releases the parachute immediately.

The protocol is for reporting and for a small set of commands.
How a parachute detects a failure, and how it is configured, is up to the manufacturer.

::: warning
`PARACHUTE_STATUS` and its enums are work in progress and may change.
:::

## Message/Enum Summary

| Message                                                                                         | Description                                                                 |
| ----------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| <a id="PARACHUTE_STATUS"></a>[PARACHUTE_STATUS](../messages/development.md#PARACHUTE_STATUS) (WIP) | Parachute status: armed trigger sources, deployment reason, safety flags, errors. |

| Command                                                                                          | Description                                                          |
| ------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------- |
| <a id="MAV_CMD_DO_PARACHUTE"></a>[MAV_CMD_DO_PARACHUTE](../messages/common.md#MAV_CMD_DO_PARACHUTE) | Release the parachute, or enable/disable automatic release.          |
| [MAV_CMD_DO_FLIGHTTERMINATION](../messages/common.md#MAV_CMD_DO_FLIGHTTERMINATION)                 | Sent by the parachute to the flight controller to stop the motors before it deploys. |

| Enum                                                                                                                 | Description                                                              |
| -------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| <a id="PARACHUTE_ACTION"></a>[PARACHUTE_ACTION](../messages/common.md#PARACHUTE_ACTION)                               | Actions for `MAV_CMD_DO_PARACHUTE`.                                      |
| <a id="PARACHUTE_TRIGGER_FLAGS"></a>[PARACHUTE_TRIGGER_FLAGS](../messages/development.md#PARACHUTE_TRIGGER_FLAGS) (WIP) | Trigger sources. Reported as armed sources in `PARACHUTE_STATUS.arm_status`. |
| <a id="PARACHUTE_DEPLOY_REASON"></a>[PARACHUTE_DEPLOY_REASON](../messages/development.md#PARACHUTE_DEPLOY_REASON) (WIP) | Reason for deployment. Reported in `PARACHUTE_STATUS.deployment_status`. |
| <a id="PARACHUTE_SAFETY_FLAGS"></a>[PARACHUTE_SAFETY_FLAGS](../messages/development.md#PARACHUTE_SAFETY_FLAGS) (WIP)    | Safety and readiness flags. Reported in `PARACHUTE_STATUS.safety_status`. |
| <a id="PARACHUTE_ERROR_FLAGS"></a>[PARACHUTE_ERROR_FLAGS](../messages/development.md#PARACHUTE_ERROR_FLAGS) (WIP)       | Error flags. Reported in `PARACHUTE_STATUS.error_status`.                |

## Parachute Components

A parachute that is a distinct component on the MAVLink network must:

- emit a [HEARTBEAT](../messages/common.md#HEARTBEAT) with `HEARTBEAT.type`=[MAV_TYPE_PARACHUTE](../messages/common.md#MAV_TYPE_PARACHUTE) and `HEARTBEAT.autopilot`=[MAV_AUTOPILOT_INVALID](../messages/common.md#MAV_AUTOPILOT_INVALID).
- use the component ID [MAV_COMP_ID_PARACHUTE](../messages/common.md#MAV_COMP_ID_PARACHUTE) by default.
- emit the heartbeat as soon as it has started, without waiting for the flight controller.
  A flight controller may require a healthy parachute before it reports itself ready, so a parachute that waits for the flight controller can block startup.

A parachute should also provide [PARACHUTE_STATUS](#PARACHUTE_STATUS) and [COMPONENT_INFORMATION_BASIC](../messages/common.md#COMPONENT_INFORMATION_BASIC) when they are requested using [MAV_CMD_REQUEST_MESSAGE](../messages/common.md#MAV_CMD_REQUEST_MESSAGE).

The overall health of the parachute is reported in `HEARTBEAT.system_status`.
The cause of a problem is reported in `PARACHUTE_STATUS.error_status`.

A parachute that is connected to the flight controller over a non-MAVLink bus is treated as part of the flight controller, which emits `PARACHUTE_STATUS` on its behalf.

## Trigger Sources

A parachute can be triggered from several sources.
[PARACHUTE_TRIGGER_FLAGS](#PARACHUTE_TRIGGER_FLAGS) names them:

| Source              | Meaning                                                                                              |
| ------------------- | ---------------------------------------------------------------------------------------------------- |
| `MANUAL_RF_CHANNEL` | A person triggers the parachute over its own RF link, independently of the flight controller.        |
| `ATS`               | Automatic trigger system: the parachute decides by itself, from its own sensors.                     |
| `FC`                | The flight controller commands the release.                                                          |
| `OFFBOARD`          | Another MAVLink system or component, such as a companion computer or ground station, commands the release. |
| `GEOFENCE`          | The parachute evaluates a geofence by itself and triggers when it is breached.                       |

A parachute attributes a commanded release to `FC` or `OFFBOARD` by its sender: a command from the autopilot component of its own system is `FC`, any other sender is `OFFBOARD`.
A release commanded over a non-MAVLink input from the flight controller (for example a PWM signal) is `FC`.

### Armed Sources

`PARACHUTE_STATUS.arm_status` reports the sources that can currently deploy the parachute.
A source that is not set cannot deploy it.

A source is reported as armed when it is enabled, even if the parachute currently holds it back.
In particular, a parachute may inhibit its ATS below a minimum height, which it reports in `PARACHUTE_STATUS.ats_arm_altitude`.
The height is measured from the last landing and not from the home position.
This check is internal to the parachute: the `ATS` flag stays set while the vehicle is on the ground, and [GROUND_CLEARED](#readiness) indicates whether the vehicle is currently high enough.

### Readiness

`PARACHUTE_STATUS.safety_status` reports conditions that hold right now, separately from what is armed:

- `GROUND_CLEARED`: the vehicle is high enough for the parachute to deploy.
- `ON_GROUND`: the parachute's own sensors indicate that it is on the ground.
- `GEOFENCE_MISSION_SET`: the parachute has a geofence and can be triggered by it.
- `TRIGGER_PENDING`: the trigger condition of a disarmed source is met.
  Arming that source would deploy the parachute immediately, for example when the ATS is disarmed while the vehicle is outside the geofence.
  A system should check this flag before it enables automatic release.

## Enabling, Disabling and Releasing

[MAV_CMD_DO_PARACHUTE](#MAV_CMD_DO_PARACHUTE) takes a [PARACHUTE_ACTION](#PARACHUTE_ACTION):

- `PARACHUTE_DISABLE` disables automatic release.
  The `ATS` source is disarmed until `PARACHUTE_ENABLE` is received or the parachute reboots.
- `PARACHUTE_ENABLE` enables automatic release.
  The `ATS` source is armed.
  The parachute may still hold back the ATS internally, for example below `ats_arm_altitude`.
- `PARACHUTE_RELEASE` releases the parachute.

The command is acknowledged with [COMMAND_ACK](../messages/common.md#COMMAND_ACK) in the normal way (see [Command Protocol](../services/command.md)).

There is no command to disarm an individual trigger source.
In particular the manual RF channel cannot be disabled over MAVLink.

## Deployment Sequence

Parachute lines can tangle in spinning propellers, so the motors must be stopped before the parachute is ejected.

When the flight controller initiates the deployment, it stops the motors and sends `MAV_CMD_DO_PARACHUTE` with `PARACHUTE_RELEASE`.

When the parachute initiates the deployment (manual RF channel, ATS or geofence):

1. The parachute sends [MAV_CMD_DO_FLIGHTTERMINATION](../messages/common.md#MAV_CMD_DO_FLIGHTTERMINATION) to the flight controller.
2. The flight controller stops the motors and acknowledges the command.
3. The parachute ejects, after the acknowledgement or after a timeout if there is none.

`PARACHUTE_STATUS.deployment_status` is set to the [reason](#PARACHUTE_DEPLOY_REASON) as soon as the trigger is accepted, and stays set until the parachute is reset.
`PARACHUTE_DEPLOY_REASON_NONE` means that the parachute has not been triggered.

A flight controller that sees a deployment reason other than `NONE` should treat the flight as terminated, whether or not it has received the termination command.

## Pre-flight Check

A parachute may support a pre-check of the flight termination chain that does not eject the parachute.
While the pre-check is active, `PARACHUTE_TRIGGER_FLAGS_FTS_PRECHECKING` is set in `arm_status`.
A trigger from any source then runs the normal sequence up to and including the motor stop, and `deployment_status` reports `PARACHUTE_DEPLOY_REASON_FTS_PRECHECKING`.

Before arming, a flight controller or ground station should check that:

- the parachute heartbeat is present and reports a healthy state,
- `error_status` is zero, or contains only errors that the operator accepts,
- the expected sources are set in `arm_status`,
- `deployment_status` is `PARACHUTE_DEPLOY_REASON_NONE`.

## Geofence

A parachute that supports the `GEOFENCE` source obtains the geofence from the vehicle using the [Mission Protocol](../services/mission.md).
It should fetch the geofence on startup and [monitor for changes](../services/mission.md#detecting-plan-changes).
`GEOFENCE_MISSION_SET` indicates that a geofence has been downloaded.

## Errors

`PARACHUTE_STATUS.error_status` is a bitmask of [PARACHUTE_ERROR_FLAGS](#PARACHUTE_ERROR_FLAGS).
The flags identify what is wrong; how serious it is, is reported in `HEARTBEAT.system_status`.
Manufacturer-specific detail should be sent as [STATUSTEXT](../messages/common.md#STATUSTEXT) or [events](../services/events.md).

## Test Script

The directory [assets/services/parachute](https://github.com/mavlink/mavlink-devguide/tree/master/assets/services/parachute) contains a parachute emulator and a test suite, which can also be used to validate a parachute implementation:

- `parachute.py` emulates a parachute component that communicates using MAVLink 2 over UDP.
- `test_parachute.py` checks the heartbeat, the status message, enabling and disabling of automatic release, and commanded release from the autopilot and from an offboard component.

Both use [Pymavlink](https://github.com/ArduPilot/pymavlink) with the `development` dialect.
The dialect must include `PARACHUTE_STATUS`: if the installed Pymavlink is older than the message, [generate the Python dialect](../getting_started/generate_libraries.md) from the current `development.xml`.

To run the tests against the emulator:

1. Run the parachute emulator: `python3 parachute.py`
2. Run the tests: `MAVLINK20=1 python3 test_parachute.py` (or `MAVLINK20=1 python3 -m unittest -v test_parachute.py` for more verbose output).

To test another parachute, set the environment variables `MAVLINK_UDPIN` and `MAVLINK_UDPOUT` to the connections that the test should use.

In addition to the messages and commands described above, the tests require that the parachute:

- has its `FC` and `OFFBOARD` sources armed, and reports `GROUND_CLEARED`.
- resets a latched deployment when it is rebooted using [MAV_CMD_PREFLIGHT_REBOOT_SHUTDOWN](../messages/common.md#MAV_CMD_PREFLIGHT_REBOOT_SHUTDOWN) (component action `REBOOT`), which the tests send before each test case.

::: warning
The tests release the parachute.
Run them only against the emulator, or against a parachute that is in a state where a release is safe.
:::
