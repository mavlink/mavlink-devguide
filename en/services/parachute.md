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

## Message/Command/Enum Summary

| Message                                                                                            | Description                                                                       |
| -------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| <a id="PARACHUTE_STATUS"></a>[PARACHUTE_STATUS](../messages/development.md#PARACHUTE_STATUS) (WIP) | Parachute status: armed trigger sources, deployment reason, safety flags, errors. |

| Command                                                                                             | Description                                                                                   |
| --------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| <a id="MAV_CMD_DO_PARACHUTE"></a>[MAV_CMD_DO_PARACHUTE](../messages/common.md#MAV_CMD_DO_PARACHUTE) | Release the parachute, or enable/disable automatic release.                                   |
| [MAV_CMD_DO_FLIGHTTERMINATION](../messages/common.md#MAV_CMD_DO_FLIGHTTERMINATION)                  | Used by the parachute to request that the flight controller stops the motors before ejection. |

| Enum                                                                                                                                   | Description                                                                                    |
| -------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| <a id="PARACHUTE_ACTION"></a>[PARACHUTE_ACTION](../messages/common.md#PARACHUTE_ACTION)                                                | Actions for `MAV_CMD_DO_PARACHUTE`.                                                            |
| <a id="PARACHUTE_TRIGGER_FLAGS"></a>[PARACHUTE_TRIGGER_FLAGS](../messages/development.md#PARACHUTE_TRIGGER_FLAGS) (WIP)                | Trigger sources. Reported as armed sources in `PARACHUTE_STATUS.arm_status`.                   |
| <a id="PARACHUTE_DEPLOY_REASON"></a>[PARACHUTE_DEPLOY_REASON](../messages/development.md#PARACHUTE_DEPLOY_REASON) (WIP)                | Reason for deployment. Reported in `PARACHUTE_STATUS.deployment_status`.                       |
| <a id="PARACHUTE_SAFETY_FLAGS"></a>[PARACHUTE_SAFETY_FLAGS](../messages/development.md#PARACHUTE_SAFETY_FLAGS) (WIP)                   | Safety and readiness flags. Reported in `PARACHUTE_STATUS.safety_status`.                      |
| <a id="PARACHUTE_ERROR_FLAGS"></a>[PARACHUTE_ERROR_FLAGS](../messages/development.md#PARACHUTE_ERROR_FLAGS) (WIP)                      | Error flags. Reported in `PARACHUTE_STATUS.error_status`.                                      |
| <a id="PARACHUTE_ALTITUDE_REFERENCE"></a>[PARACHUTE_ALTITUDE_REFERENCE](../messages/development.md#PARACHUTE_ALTITUDE_REFERENCE) (WIP) | Reference for the ATS arm altitude. Reported in `PARACHUTE_STATUS.ats_arm_altitude_reference`. |

## Parachute Components

A parachute that is a distinct component on the MAVLink network must:

- emit a [HEARTBEAT](../messages/common.md#HEARTBEAT) with `HEARTBEAT.type`=[MAV_TYPE_PARACHUTE](../messages/common.md#MAV_TYPE_PARACHUTE) and `HEARTBEAT.autopilot`=[MAV_AUTOPILOT_INVALID](../messages/common.md#MAV_AUTOPILOT_INVALID).
- use the component ID [MAV_COMP_ID_PARACHUTE](../messages/common.md#MAV_COMP_ID_PARACHUTE) by default.
- emit the heartbeat as soon as it has started, without waiting for the flight controller.
  A flight controller may require a healthy parachute before it reports itself ready, so a parachute that waits for the flight controller can block startup.

A parachute should also provide [PARACHUTE_STATUS](#PARACHUTE_STATUS) and [COMPONENT_INFORMATION_BASIC](../messages/common.md#COMPONENT_INFORMATION_BASIC) when they are requested using [MAV_CMD_REQUEST_MESSAGE](../messages/common.md#MAV_CMD_REQUEST_MESSAGE).

The overall health of the parachute is reported in `HEARTBEAT.system_status`: [MAV_STATE_STANDBY](../messages/common.md#MAV_STATE_STANDBY) or [MAV_STATE_ACTIVE](../messages/common.md#MAV_STATE_ACTIVE) when it is ready for use, any other state when it is not.
The cause of a problem is reported in `PARACHUTE_STATUS.error_status`.

The protocol applies to parachutes that are MAVLink components.
`PARACHUTE_STATUS` is only emitted by the parachute itself.

## Trigger Sources

A parachute can be triggered from several sources.
[PARACHUTE_TRIGGER_FLAGS](#PARACHUTE_TRIGGER_FLAGS) names them:

| Source              | Meaning                                                                                                    |
| ------------------- | ---------------------------------------------------------------------------------------------------------- |
| `MANUAL_RF_CHANNEL` | A person triggers the parachute over its own RF link, independently of the flight controller.              |
| `ATS`               | Automatic trigger system: the parachute decides by itself, from its own sensors.                           |
| `FC`                | The flight controller commands the release.                                                                |
| `OFFBOARD`          | Another MAVLink system or component, such as a companion computer or ground station, commands the release. |
| `GEOFENCE`          | The parachute evaluates a geofence by itself and triggers when it is breached.                             |

A parachute attributes a commanded release to `FC` or `OFFBOARD` by its sender: a command from the autopilot component of its own system is `FC`, any other sender is `OFFBOARD`.
A release commanded over a non-MAVLink input from the flight controller (for example a PWM signal) is `FC`.

### Armed Sources

`PARACHUTE_STATUS.arm_status` reports the sources that can currently deploy the parachute.
A source that is not set cannot deploy it.

The ATS is always disarmed below `PARACHUTE_STATUS.ats_arm_altitude`.
What that height is measured against is reported in `PARACHUTE_STATUS.ats_arm_altitude_reference`, as a [PARACHUTE_ALTITUDE_REFERENCE](#PARACHUTE_ALTITUDE_REFERENCE):

| Reference                 | Height used by the parachute                                                                                                          |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `TAKEOFF`                 | Height above the takeoff point, from the parachute's own barometer.                                                                   |
| `TERRAIN_DISTANCE_SENSOR` | Height above the terrain, measured by the parachute's own distance sensor.                                                            |
| `TERRAIN_DATA`            | Height above the terrain, from [TERRAIN_REPORT](../messages/common.md#TERRAIN_REPORT)`.current_height` sent by the flight controller. |
| `UNKNOWN`                 | The parachute does not report the reference.                                                                                          |

With `TAKEOFF`, the height is not relative to the home position, and the parachute sets its zero while it detects that it is on the ground.
With `TERRAIN_DATA`, the ATS depends on the flight controller: the parachute needs a defined behaviour for when the reports stop or are implausible, and should report this as an error.

`PARACHUTE_TRIGGER_FLAGS_ATS_AUTO_ARM` is an option, not a source: a parachute that reports only this flag is disarmed.
It indicates how the ATS becomes armed above that height:

- Set: the parachute arms its ATS by itself.
  On the ground `arm_status` then reports `ATS_AUTO_ARM` without `ATS`, and `ATS` is added once the vehicle is above `ats_arm_altitude`.
- Not set: the ATS has to be armed by command.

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

- `PARACHUTE_DISABLE` disables automatic release: the `ATS` and `GEOFENCE` sources are disarmed.
  It takes precedence over automatic arming of the ATS, until `PARACHUTE_ENABLE` is received.
- `PARACHUTE_ENABLE` enables automatic release by the `ATS` and `GEOFENCE` sources.
  `ATS` is set in `arm_status` only while the vehicle is above `ats_arm_altitude`.
- `PARACHUTE_RELEASE` releases the parachute.

The command is sent to the parachute component.
Whether automatic release is enabled after the parachute has booted is defined by the parachute.

The command is acknowledged with [COMMAND_ACK](../messages/common.md#COMMAND_ACK) in the normal way (see [Command Protocol](../services/command.md)).

There is no command to disarm an individual trigger source.
In particular the manual RF channel cannot be disabled over MAVLink.

## Deployment Sequence

Parachute lines can tangle in spinning propellers, so the motors must be stopped before the parachute is ejected.
The sequence is the same for every trigger source:

1. The flight controller enters flight termination.
2. The flight controller stops the motors.
3. The parachute is ejected.

What differs is how the sequence is started:

- When the flight controller initiates the deployment (for example from a failsafe, or when it is commanded to terminate the flight), it enters flight termination by itself, and then sends `MAV_CMD_DO_PARACHUTE` with `PARACHUTE_RELEASE` to the parachute.
- For every other source (manual RF channel, ATS, geofence, or a release commanded by an offboard component), the parachute first sends [MAV_CMD_DO_FLIGHTTERMINATION](../messages/common.md#MAV_CMD_DO_FLIGHTTERMINATION) to the flight controller.

How the parachute makes sure that the motors have stopped before it ejects is implementation specific.

`PARACHUTE_STATUS.deployment_status` is set to the [reason](#PARACHUTE_DEPLOY_REASON) as soon as the trigger is accepted, and stays set until the parachute is reset.
How a parachute is reset is internal to the parachute, for example a reboot or a power cycle.
`PARACHUTE_DEPLOY_REASON_NONE` means that the parachute has not been triggered.
A flight controller that terminates the flight on request of the parachute may still send `PARACHUTE_RELEASE`.
This does not change the reported reason.

## Pre-flight Check

Before arming, a flight controller or ground station should check that:

- the parachute heartbeat is present and reports a healthy state,
- `error_status` is zero, or contains only errors that the operator accepts,
- the expected sources are set in `arm_status` (on the ground the ATS is never armed; a parachute that arms its ATS by itself reports `ATS_AUTO_ARM`),
- `ats_arm_altitude` and its reference suit the planned flight,
- `deployment_status` is `PARACHUTE_DEPLOY_REASON_NONE`.

## Geofence

A parachute that supports the `GEOFENCE` source obtains the geofence from the vehicle using the [Mission Protocol](../services/mission.md).
It should fetch the geofence on startup and [monitor for changes](../services/mission.md#detecting-plan-changes).
`GEOFENCE_MISSION_SET` indicates that a geofence has been downloaded.

## Errors

`PARACHUTE_STATUS.error_status` is a bitmask of [PARACHUTE_ERROR_FLAGS](#PARACHUTE_ERROR_FLAGS):

| Flag                    | Description                                                                         |
| ----------------------- | ----------------------------------------------------------------------------------- |
| `BAROMETER_ERROR`       | There is an error with the parachute's barometer.                                   |
| `IMU_ERROR`             | There is an error with the parachute's IMU.                                         |
| `RF_CONNECTION_ERROR`   | There is an error with the parachute's RF device used for manual triggering.        |
| `LOW_POWER`             | The parachute's energy storage is low.                                              |
| `FC_CONNECTION_ERROR`   | There is an error with the connection between parachute and flight controller.      |
| `POD_CONNECTION_ERROR`  | There is an error with the deployment mechanism (e.g. parachute pod not connected). |
| `CHARGING_FAILED`       | Charging of the parachute's energy storage failed.                                  |
| `EXTERNAL_POWER_ERROR`  | There is an error with the parachute's external power source.                       |
| `GPS_ERROR`             | There is an error with the parachute's GNSS receiver.                               |
| `LOGGING_ERROR`         | There is an error with the parachute's internal logging.                            |
| `MODULE_RETIRED`        | The parachute is retired or needs service.                                          |
| `IMU_CALIBRATION_ERROR` | The parachute's IMU needs calibration.                                              |

The flags identify what is wrong.
The severity is reported in `HEARTBEAT.system_status`.
Manufacturer-specific detail should be sent as [STATUSTEXT](../messages/common.md#STATUSTEXT) or [events](../services/events.md).

## Other Status Fields

- `time_boot_ms`: time since the parachute booted.
- `parachute_packed_date`: date on which the parachute was packed, as `YYYY-MM-DD`.
  All zero if the parachute does not provide it.

## Test Script

[assets/services/parachute](https://github.com/mavlink/mavlink-devguide/tree/master/assets/services/parachute) contains a parachute emulator (`parachute.py`) and a test suite for it (`test_parachute.py`).
Both use [Pymavlink](https://github.com/ArduPilot/pymavlink) with a `development` dialect that includes `PARACHUTE_STATUS`.

1. Run the emulator: `python3 parachute.py`
2. Run the tests: `MAVLINK20=1 python3 test_parachute.py`

::: warning
The tests release the parachute.
Do not run them against a real parachute unless a release is safe.
:::
