<!-- THIS FILE IS AUTO-GENERATED: https://github.com/mavlink/mavlink/blob/master/doc/mavlink_xml_to_markdown.py -->

# Dialect: development

This dialect contains messages that are proposed for inclusion in the [common set](common.md), in order to ease development of prototype implementations.
They should be considered a 'work in progress' and not included in production builds.

This topic is a human-readable form of the XML definition file: [development.xml](https://github.com/mavlink/mavlink/blob/master/message_definitions/v1.0/development.xml).

<span id="mav2_extension_field"></span>

::: info

- MAVLink 2 [extension fields](../guide/define_xml_element.md#message_extensions) are displayed in blue.
- Entities from dialects are displayed only as headings (with link to original)

:::

<style>
span.ext {
    color: blue;
  }
span.warning {
    color: red;
  }
</style>
**Protocol dialect:** 0

**Protocol version:** 0

## MAVLink Include Files

- [common.xml](../messages/common.md)

## Summary

Type | Defined | Included
--- | --- | ---
[Messages](#messages) | 15 | 235
[Enums](#enumerated-types) | 16 | 159
[Commands](#mav_commands) | 9 | 171

The following sections list all entities in the dialect (both included and defined in this file).

## Messages

### ESC_EEPROM (292) — [WIP] {#ESC_EEPROM}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

ESC EEPROM data message for reading and writing ESC configuration.

Supports multiple ESC firmware types including AM32, Bluejay, and BLHeli32.
ESC data is read by sending the [MAV_CMD_REQUEST_MESSAGE](common.md#MAV_CMD_REQUEST_MESSAGE) with `param1=292` and `param2=esc_index`, where esc_index is the zero-indexed ESC number for the corresponding motor, and 255 is used to request data for all ESC.
The message can be sent to set the ESC value.
For write requests, a bitmask allows selective writing of specific bytes to avoid corrupting unchanged values.

The data format is opaque to the autopilot.
A GCS is required to understand the format in order to create an appropriate UI for display and setting configuration values, and to inform users when the ESC uses an unsupported data format.
Note that for AM32 EEPROMs the data layout is defined in: https://github.com/am32-firmware/AM32/blob/main/Inc/eeprom.h (the second byte in the structure is the eeprom_version).
The firmware field indicates which ESC firmware is in use, allowing the GCS to interpret the data correctly.

Field Name | Type | Values | Description
--- | --- | --- | ---
target_system | `uint8_t` | | System ID (ID of target system, normally flight controller). 
target_component | `uint8_t` | | Component ID (normally 0 for broadcast). 
firmware | `uint8_t` | [ESC_FIRMWARE](#ESC_FIRMWARE) | ESC firmware type. 
msg_index | `uint8_t` | | Zero-indexed sequence number of this message when multiple messages are required to transfer the complete EEPROM data. The first message has index 0. For single-message transfers, set to 0. 
msg_count | `uint8_t` | | Total number of messages required to transfer the complete EEPROM data. For single-message transfers, set to 1. Receivers should collect all messages from index 0 to msg_count-1 before reconstructing the complete data. 
esc_index | `uint8_t` | max:254 | Index of the ESC (0 = ESC1, 1 = ESC2, etc.). 
write_mask | `uint32_t[6]` | | Bitmask indicating which bytes in the data array should be written. Each bit corresponds to a byte index in the data array (bit 0 of write_mask[0] = data[0], bit 31 of write_mask[0] = data[31], bit 0 of write_mask[1] = data[32], etc.). Set bits indicate bytes to write, cleared bits indicate bytes to skip. This allows precise updates of individual parameters without overwriting the entire EEPROM. 
length | `uint8_t` | max:192 | Number of valid bytes in data array. 
data | `uint8_t[192]` | | Raw ESC EEPROM data. Unused bytes should be set to zero. 


### SET_VELOCITY_LIMITS (354) — [WIP] {#SET_VELOCITY_LIMITS}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Set temporary maximum limits for horizontal speed, vertical speed and yaw rate.

The consumer must stream the current limits in [VELOCITY_LIMITS](#VELOCITY_LIMITS) at 1 Hz or more (when limits are being set).
The consumer should latch the limits until a new limit is received or the mode is changed.

Field Name | Type | Units | Values | Description
--- | --- | --- | --- | ---
target_system | `uint8_t` | | | System ID (0 for broadcast). 
target_component | `uint8_t` | | | Component ID (0 for broadcast). 
horizontal_speed_limit | `float` | m/s | default:NaN | Limit for horizontal movement in [MAV_FRAME_LOCAL_NED](common.md#MAV_FRAME_LOCAL_NED). NaN: Field not used (ignore) 
vertical_speed_limit | `float` | m/s | default:NaN | Limit for vertical movement in [MAV_FRAME_LOCAL_NED](common.md#MAV_FRAME_LOCAL_NED). NaN: Field not used (ignore) 
yaw_rate_limit | `float` | rad/s | default:NaN | Limit for vehicle turn rate around its yaw axis. NaN: Field not used (ignore) 


### VELOCITY_LIMITS (355) — [WIP] {#VELOCITY_LIMITS}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Current limits for horizontal speed, vertical speed and yaw rate, as set by [SET_VELOCITY_LIMITS](#SET_VELOCITY_LIMITS).

Field Name | Type | Units | Values | Description
--- | --- | --- | --- | ---
horizontal_speed_limit | `float` | m/s | default:NaN | Limit for horizontal movement in [MAV_FRAME_LOCAL_NED](common.md#MAV_FRAME_LOCAL_NED). NaN: No limit applied 
vertical_speed_limit | `float` | m/s | default:NaN | Limit for vertical movement in [MAV_FRAME_LOCAL_NED](common.md#MAV_FRAME_LOCAL_NED). NaN: No limit applied 
yaw_rate_limit | `float` | rad/s | default:NaN | Limit for vehicle turn rate around its yaw axis. NaN: No limit applied 


### BATTERY_STATUS_V2 (369) — [WIP] {#BATTERY_STATUS_V2}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Battery dynamic information.

This should be streamed (nominally at 1Hz).
Static/invariant battery information is sent in [BATTERY_INFO](common.md#BATTERY_INFO).
Note that smart batteries should set the [MAV_BATTERY_STATUS_FLAGS_CAPACITY_RELATIVE_TO_FULL](#MAV_BATTERY_STATUS_FLAGS_CAPACITY_RELATIVE_TO_FULL) bit to indicate that supplied capacity values are relative to a battery that is known to be full.
Power monitors would not set this bit, indicating that capacity_consumed is relative to drone power-on, and that other values are estimated based on the assumption that the battery was full on power-on.

Field Name | Type | Units | Values | Description
--- | --- | --- | --- | ---
id | `uint8_t` | | | Battery ID<br>[Instance field]: Uniquely identifies a device/subcomponent within a single source/target MAVLink component. 
temperature | `int16_t` | cdegC | invalid:INT16_MAX | Temperature of the whole battery pack (not internal electronics). INT16_MAX field not provided. 
voltage | `float` | V | invalid:NaN | Battery voltage (total). NaN: field not provided. 
current | `float` | A | invalid:NaN | Battery current (through all cells/loads). Positive value when discharging and negative if charging. NaN: field not provided. 
capacity_consumed | `float` | Ah | invalid:NaN | Consumed charge. NaN: field not provided. This is either the consumption since power-on or since the battery was full, depending on the value of [MAV_BATTERY_STATUS_FLAGS_CAPACITY_RELATIVE_TO_FULL](#MAV_BATTERY_STATUS_FLAGS_CAPACITY_RELATIVE_TO_FULL). 
capacity_remaining | `float` | Ah | invalid:NaN | Remaining charge (until empty). NaN: field not provided. Note: If [MAV_BATTERY_STATUS_FLAGS_CAPACITY_RELATIVE_TO_FULL](#MAV_BATTERY_STATUS_FLAGS_CAPACITY_RELATIVE_TO_FULL) is unset, this value is based on the assumption the battery was full when the system was powered. 
state_of_charge | `float` | % | invalid:NaN | State of Charge (SoC). Remaining capacity relative to current fully-charged capacity as a percentage. Values: [0-100], NaN: field not provided. Note that the value may be calculated from design_capacity if current full_charge_capacity is not known (see [BATTERY_INFO](common.md#BATTERY_INFO)). 
status_flags | `uint32_t` | | [MAV_BATTERY_STATUS_FLAGS](#MAV_BATTERY_STATUS_FLAGS) | Fault, health, readiness, and other status indications. 


### RC_CHANNELS_OVERRIDE_V2 (421) — [WIP] {#RC_CHANNELS_OVERRIDE_V2}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Highly bandwidth-efficient RC override message for professional networked operations (LTE, Zigbee, GCP).
Supersedes [RC_CHANNELS_OVERRIDE](common.md#RC_CHANNELS_OVERRIDE) by adding 32-channel support and a bitmask for multi-master conflict avoidance.
Uses centered-at-zero values and extension-field placement to maximize MAVLink 2 trailing-zero truncation.

Field Name | Type | Values | Description
--- | --- | --- | ---
target_system | `uint8_t` | | System ID. 
target_component | `uint8_t` | | Component ID. 
active_mask | `uint32_t` | | Bitmap of included channels (bit 0 = CH1). 1: Valid/Override, 0: Ignore. 
<span class='ext'>channels</span> <a href='#mav2_extension_field'>++</a> | `int16_t[32]` | min:-4096 max:4096 | RC channels in centered 13-bit format. Range: -4096 to 4096, Center: 0.<br>Conversion to PWM: (x * 5/32) + 1500.<br>Unused channels must be set to 0 to enable MAVLink 2 trailing-zero trimming. 


### GNSS_INTEGRITY (441) — [WIP] {#GNSS_INTEGRITY}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Information about key components of GNSS receivers, like signal authentication, interference and system errors.

Field Name | Type | Units | Values | Description
--- | --- | --- | --- | ---
id | `uint8_t` | | | GNSS receiver id. Must match instance ids of other messages from same receiver.<br>[Instance field]: Uniquely identifies a device/subcomponent within a single source/target MAVLink component. 
system_errors | `uint32_t` | | [GPS_SYSTEM_ERROR_FLAGS](#GPS_SYSTEM_ERROR_FLAGS) | Errors in the GPS system. 
authentication_state | `uint8_t` | | [GPS_AUTHENTICATION_STATE](#GPS_AUTHENTICATION_STATE) | Signal authentication state of the GPS system. 
jamming_state | `uint8_t` | | [GPS_JAMMING_STATE](#GPS_JAMMING_STATE) | Signal jamming state of the GPS system. 
spoofing_state | `uint8_t` | | [GPS_SPOOFING_STATE](#GPS_SPOOFING_STATE) | Signal spoofing state of the GPS system. 
raim_state | `uint8_t` | | [GPS_RAIM_STATE](#GPS_RAIM_STATE) | The state of the RAIM processing. 
raim_hfom | `uint16_t` | cm | invalid:UINT16_MAX | Horizontal expected accuracy using satellites successfully validated using RAIM. 
raim_vfom | `uint16_t` | cm | invalid:UINT16_MAX | Vertical expected accuracy using satellites successfully validated using RAIM. 
corrections_quality | `uint8_t` | | invalid:UINT8_MAX min:0 max:10 | An abstract value representing the estimated quality of incoming corrections, or 255 if not available. 
system_status_summary | `uint8_t` | | invalid:UINT8_MAX min:0 max:10 | An abstract value representing the overall status of the receiver, or 255 if not available. 
gnss_signal_quality | `uint8_t` | | invalid:UINT8_MAX min:0 max:10 | An abstract value representing the quality of incoming GNSS signals, or 255 if not available. 
post_processing_quality | `uint8_t` | | invalid:UINT8_MAX min:0 max:10 | An abstract value representing the estimated PPK quality, or 255 if not available. 


### EFI_PERFORMANCE (442) — [WIP] {#EFI_PERFORMANCE}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

EFI performance and health telemetry. Primarily intended for debugging EFI system faults to determine whether problems are within the engine, fuel pump, actuators, or the ECU. Nominal stream rate is 1 Hz. Core engine telemetry (RPM, temperatures, pressures, fuel flow) is carried in [EFI_STATUS](common.md#EFI_STATUS); this message carries the electrical/actuator/diagnostic data not present there.

Field Name | Type | Units | Values | Description
--- | --- | --- | --- | ---
ecu_index | `uint8_t` | | | Electronic Control Unit (ECU) index for systems with multiple EFI units. Set to 0 for the first (or only) ECU.<br>[Instance field]: Uniquely identifies a device/subcomponent within a single source/target MAVLink component. 
fuel_pump_duty_cycle | `uint8_t` | % | invalid:UINT8_MAX min:0 max:100 | Fuel pump power output, as a percentage of maximum. 0 = off, 100 = full power. 
fuel_pump_voltage | `uint16_t` | mV | invalid:UINT16_MAX | Fuel pump supply voltage. 
fuel_pump_current | `uint16_t` | cA | invalid:UINT16_MAX | Fuel pump current draw. 
ecu_supply_voltage | `uint16_t` | mV | invalid:UINT16_MAX | ECU supply voltage. 
ecu_current | `uint16_t` | cA | invalid:UINT16_MAX | ECU current draw. 
ecu_temperature | `int16_t` | cdegC | invalid:INT16_MAX | ECU/electronics board temperature. 
ecu_cpu_load | `uint8_t` | % | invalid:UINT8_MAX min:0 max:100 | ECU processor load. 
servo_supply_voltage | `uint16_t` | mV | invalid:UINT16_MAX | Throttle-servo / actuator supply voltage. 
servo_output_level | `uint8_t` | % | invalid:UINT8_MAX min:0 max:100 | Electronic-throttle / servo commanded output level. 
water_pump_duty_cycle | `uint8_t` | % | invalid:UINT8_MAX min:0 max:100 | Coolant-pump power output, as a percentage of maximum. 
injector_duty_cycle | `uint8_t` | % | invalid:UINT8_MAX min:0 max:100 | Primary injector duty cycle. 
fuel_mass_rate | `float` | g/min | invalid:NaN | Instantaneous fuel consumption by mass. NaN if not provided. 
commanded_rpm | `float` | rpm | invalid:NaN | Governor/target RPM setpoint. 
engine_runtime | `uint32_t` | s | invalid:UINT32_MAX | Cumulative engine run time (hobbs). 
error_memory_count | `uint8_t` | | invalid:UINT8_MAX | Number of faults currently stored in the ECU error memory. 
boost_pressure | `float` | kPa | invalid:NaN | Forced-induction boost pressure. NaN if not provided. 
coolant_pressure | `float` | kPa | invalid:NaN | Coolant-circuit pressure. NaN if not provided. 
engine_torque | `int16_t` | % | invalid:INT16_MAX | Percent engine torque (signed; negative = motoring/braking). 
status_flags | `uint64_t` | | [EFI_PERFORMANCE_STATUS_FLAGS](#EFI_PERFORMANCE_STATUS_FLAGS) | EFI status flags. 


### TARGET_ABSOLUTE (510) — [WIP] {#TARGET_ABSOLUTE}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Position and motion of a target as determined from sensors on the target.

Sent by the target, or a system acting for it, to vehicles that track, follow or land on it.
Complements [FOLLOW_TARGET](common.md#FOLLOW_TARGET), adding a target id and velocity and acceleration uncertainty for fusion in the receiver's target estimator.
Fields that are not measured are set to their invalid value.

Field Name | Type | Units | Values | Description
--- | --- | --- | --- | ---
time_usec | `uint64_t` | us | | Timestamp (UNIX Epoch time or time since system boot). The receiving end can infer timestamp format (since 1.1.1970 or since system boot) by checking for the magnitude of the number. 
id | `uint8_t` | | | Target ID, unique within the sender (system and component). 0 if the sender only has one target. The receiver decides which [TARGET_ABSOLUTE](#TARGET_ABSOLUTE) and [TARGET_RELATIVE](#TARGET_RELATIVE) streams describe the same target.<br>[Instance field]: Uniquely identifies a device/subcomponent within a single source/target MAVLink component. 
frame | `uint8_t` | | [MAV_FRAME](common.md#MAV_FRAME) | Frame of alt. Valid options are: [MAV_FRAME_GLOBAL](common.md#MAV_FRAME_GLOBAL) = 0 (AMSL), [MAV_FRAME_GLOBAL_RELATIVE_ALT](common.md#MAV_FRAME_GLOBAL_RELATIVE_ALT) = 3 (relative to the home position; the sender and receiver must share a home position), [MAV_FRAME_GLOBAL_TERRAIN_ALT](common.md#MAV_FRAME_GLOBAL_TERRAIN_ALT) = 10 (relative to the terrain under the target). 
lat | `int32_t` | degE7 | invalid:INT32_MAX | Target's latitude (WGS84). INT32_MAX if unknown. 
lon | `int32_t` | degE7 | invalid:INT32_MAX | Target's longitude (WGS84). INT32_MAX if unknown. 
alt | `float` | m | invalid:NaN | Target's altitude (AMSL, relative to home or relative to terrain, depending on frame). NaN if unknown. 
vel | `float[3]` | m/s | invalid:[NaN] | Target's velocity in [MAV_FRAME_LOCAL_NED](common.md#MAV_FRAME_LOCAL_NED). NaN for unknown components. 
acc | `float[3]` | m/s/s | invalid:[NaN] | Target's linear acceleration in [MAV_FRAME_LOCAL_NED](common.md#MAV_FRAME_LOCAL_NED). NaN for unknown components. 
q_target | `float[4]` | | invalid:[0] | Target's orientation as a quaternion rotating from the target's body frame (FRD) to [MAV_FRAME_LOCAL_NED](common.md#MAV_FRAME_LOCAL_NED) (w, x, y, z order, zero-rotation is 1, 0, 0, 0). Set to [0, 0, 0, 0] if unknown. 
rates | `float[3]` | rad/s | invalid:[NaN] | Target's angular rates (roll, pitch, yaw) in the target's body frame (FRD). NaN for unknown components. 
position_std | `float[2]` | m | invalid:[NaN] | Standard deviation of horizontal (eph) and vertical (epv) position errors. NaN if unknown. 
vel_std | `float[3]` | m/s | invalid:[NaN] | Standard deviation of the target's velocity, in the same frame as vel. NaN if unknown. 
acc_std | `float[3]` | m/s/s | invalid:[NaN] | Standard deviation of the target's acceleration, in the same frame as acc. NaN if unknown. 


### TARGET_RELATIVE (511) — [WIP] {#TARGET_RELATIVE}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Position, velocity and orientation of a target, as measured by the vehicle's onboard sensors.

Sent by the onboard sensor or vision pipeline (e.g. a companion computer) to the autopilot, one message per observation.
Complements [LANDING_TARGET](common.md#LANDING_TARGET), adding the relative velocity, the uncertainties and the sensor orientation (q_sensor) for fusion in the autopilot's target estimator.
Sensors that report only angles to the target should use [LANDING_TARGET](common.md#LANDING_TARGET).
The fields x, y, z, vel, q_target, position_std and vel_std are expressed in the observation frame: the sensor frame if q_sensor is set, otherwise the frame given by frame.
The sender must correct for the sensor's mounting position (lever arm) on the vehicle: the receiver applies no translation, only the rotation from q_sensor or frame.

Field Name | Type | Units | Values | Description
--- | --- | --- | --- | ---
time_usec | `uint64_t` | us | | Timestamp (UNIX Epoch time or time since system boot). The receiving end can infer timestamp format (since 1.1.1970 or since system boot) by checking for the magnitude of the number. 
id | `uint8_t` | | | Target ID, unique within the sender (system and component). 0 if the sender only has one target. The receiver decides which [TARGET_ABSOLUTE](#TARGET_ABSOLUTE) and [TARGET_RELATIVE](#TARGET_RELATIVE) streams describe the same target.<br>[Instance field]: Uniquely identifies a device/subcomponent within a single source/target MAVLink component. 
frame | `uint8_t` | | [MAV_FRAME](common.md#MAV_FRAME) | Observation frame, used when q_sensor is [0, 0, 0, 0]. Valid options are: [MAV_FRAME_LOCAL_NED](common.md#MAV_FRAME_LOCAL_NED) = 1, [MAV_FRAME_LOCAL_OFFSET_NED](common.md#MAV_FRAME_LOCAL_OFFSET_NED) = 7, [MAV_FRAME_BODY_FRD](common.md#MAV_FRAME_BODY_FRD) = 12. If q_sensor is set, the observation frame is the sensor frame and this field is ignored: send 0 (meaning "not used" in this context). 
x | `float` | m | | X Position of the target in the observation frame 
y | `float` | m | | Y Position of the target in the observation frame 
z | `float` | m | | Z Position of the target in the observation frame 
position_std | `float[3]` | m | invalid:[NaN] | Standard deviation of the target's position (x, y, z) in the observation frame. NaN if unknown. 
vel | `float[3]` | m/s | invalid:[NaN] | Target's velocity minus the vehicle's velocity, both relative to the earth, rotated into the observation frame. When that frame rotates ([MAV_FRAME_BODY_FRD](common.md#MAV_FRAME_BODY_FRD) or the sensor frame), this is not the rate of change of x, y, z. Relative also when frame is [MAV_FRAME_LOCAL_NED](common.md#MAV_FRAME_LOCAL_NED). NaN for unknown components. 
vel_std | `float[3]` | m/s | invalid:[NaN] | Standard deviation of the target's relative velocity (vel) in the observation frame. NaN if unknown. 
yaw_std | `float` | rad | invalid:NaN | Standard deviation of the yaw of q_target after rotation to NED (the target's heading). NaN if unknown. 
q_target | `float[4]` | | invalid:[0] | Target's orientation as a quaternion rotating from the target's body frame (FRD) to the observation frame (w, x, y, z order, zero-rotation is 1, 0, 0, 0). Set to [0, 0, 0, 0] if unknown. 
q_sensor | `float[4]` | | invalid:[0] | Sensor's orientation as a quaternion rotating from the sensor frame to [MAV_FRAME_LOCAL_OFFSET_NED](common.md#MAV_FRAME_LOCAL_OFFSET_NED) (w, x, y, z order, zero-rotation is 1, 0, 0, 0). Set to [0, 0, 0, 0] if not used (frame then applies). 
type | `uint8_t` | | [LANDING_TARGET_TYPE](common.md#LANDING_TARGET_TYPE) | Type of target 


### CONTROL_STATUS (512) — [WIP] {#CONTROL_STATUS}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Information about GCS(s) in control of this MAV.

This should be broadcast at low rate (nominally 1 Hz) and emitted when ownership or takeover status change.
Components in the system should only accept "state changing commands/messages" from any system id in `gcs_main` or  `gcs_secondary`.

- In single-owner mode there is a single GCS that can send "state changing commands/messages" listed in `gcs_main` (`gcs_secondary` must be set to all-zero).
- In multi-owner mode, all GCS with ids in `gcs_main` and `gcs_secondary` can send "state changing commands/messages".
However `gcs_main` is the only GCS that can perform "special controlled operations" such as manual control.
- Control over ownership of the `gcs_main` role is requested using [MAV_CMD_REQUEST_OPERATOR_CONTROL](#MAV_CMD_REQUEST_OPERATOR_CONTROL).
- GCS in `gcs_secondary` are set by the flight stack (cannot be set by this mechanism).
It should only include IDs for connected GCS.
If more than 11 GCS are in control and visible, the flight stack will at most be able to publish 11.

Field Name | Type | Values | Description
--- | --- | --- | ---
flags | `uint8_t` | [GCS_CONTROL_STATUS_FLAGS](#GCS_CONTROL_STATUS_FLAGS) | Control status. For example, whether takeover of the `gcs_main` role is allowed, and whether this [CONTROL_STATUS](#CONTROL_STATUS) instance defines the default controlling GCS for the whole system. 
gcs_main | `uint8_t` | invalid:0 | System ID of GCS in control. 0: no GCS in control. 
gcs_secondary | `uint8_t[10]` | invalid:[0,] | System IDs from which the system can receive state-changing commands/messages in multi-control mode. All values should be zero for single-owner mode. 


### RANGING_BEACON (513) — [WIP] {#RANGING_BEACON}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Range information from a radio beacon for trilateration-based positioning.

This message is telemetry intended for consumption by an autopilot (MAVLink does not define the mechanism used to determine the range).

Field Name | Type | Units | Values | Description
--- | --- | --- | --- | ---
time_usec | `uint64_t` | us | | Timestamp (UNIX Epoch time or time since system boot). The receiving end can infer timestamp format (since 1.1.1970 or since system boot) by checking for the magnitude of the number. 
target_system | `uint8_t` | | | System ID. 
target_component | `uint8_t` | | | Component ID. 
beacon_id | `uint16_t` | | | ID of the ranging beacon/station.<br>[Instance field]: Uniquely identifies a device/subcomponent within a single source/target MAVLink component. 
range | `uint32_t` | mm | invalid:UINT32_MAX | Range measurement between a beacon and a vehicle. 
lat | `int32_t` | degE7 | invalid:INT32_MAX | Beacon latitude (WGS84). 
lon | `int32_t` | degE7 | invalid:INT32_MAX | Beacon longitude (WGS84). 
alt | `float` | m | invalid:NaN | Beacon altitude (frame defined in alt_type). 
alt_type | `uint8_t` | | [RANGING_BEACON_ALT_TYPE](#RANGING_BEACON_ALT_TYPE) | Altitude frame for alt field. [RANGING_BEACON_ALT_TYPE_WGS84](#RANGING_BEACON_ALT_TYPE_WGS84) (0) preferred. 
hacc_est | `uint32_t` | mm | invalid:UINT32_MAX | Beacon 1-sigma horizontal accuracy estimate. 
vacc_est | `uint32_t` | mm | invalid:UINT32_MAX | Beacon 1-sigma vertical accuracy estimate. 
carrier_freq | `uint16_t` | MHz | invalid:UINT16_MIN | Ranging carrier frequency. 
range_accuracy | `uint32_t` | mm | invalid:UINT32_MAX | Estimated 1-sigma range measurement accuracy. 
sequence | `uint8_t` | | | Measurement sequence number. 
status | `uint8_t` | | [RANGING_BEACON_STATUS_FLAG](#RANGING_BEACON_STATUS_FLAG) | Ranging beacon status. 


### ESTIMATOR_SENSOR_FUSION_STATUS (514) — [WIP] {#ESTIMATOR_SENSOR_FUSION_STATUS}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Status of estimator sensor fusion sources. Each array is indexed by [ESTIMATOR_SENSOR_FUSION_SOURCE](#ESTIMATOR_SENSOR_FUSION_SOURCE). Each element of intended and active is a per-instance bitmask (bit 0 = instance 0, etc.). For single-instance sources only bit 0 is used. For multi-instance sources like AGP, multiple bits may be set.

Field Name | Type | Values | Description
--- | --- | --- | ---
estimator_instance | `uint8_t` | default:0 min:0 | Estimator instance that is reporting its fusion status. 
intended | `uint8_t[9]` | | Per-source instance bitmask of sensors the estimator intends to fuse (reflects CTRL params with runtime overrides via [MAV_CMD_ESTIMATOR_SENSOR_ENABLE](#MAV_CMD_ESTIMATOR_SENSOR_ENABLE)). 
active | `uint8_t[9]` | | Per-source instance bitmask of sensors the estimator is actively fusing. 
test_ratio | `float[9]` | invalid:[NaN] | Lowest per-source normalized innovation test ratio among the active instances. NaN if not available. 


### MANUAL_INPUT_STATUS (515) — [WIP] {#MANUAL_INPUT_STATUS}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Status of the manual control input arbitration on the autopilot: which source is currently active and, when a MAVLink enabled input device is selected, which system/component is providing it. Emitted by the autopilot for ground stations to display the active manual control source.

Field Name | Type | Values | Description
--- | --- | --- | ---
source | `uint8_t` | [MAV_MANUAL_INPUT_SOURCE](#MAV_MANUAL_INPUT_SOURCE) | Current manual control source active. 
sender_system_id | `uint8_t` | | System ID of the MAVLink enabled input device currently providing manual control. Set whenever a MAVLink enabled input device is contributing, i.e. for both [MAV_MANUAL_INPUT_SOURCE_MAVLINK](#MAV_MANUAL_INPUT_SOURCE_MAVLINK) and [MAV_MANUAL_INPUT_SOURCE_MIXED](#MAV_MANUAL_INPUT_SOURCE_MIXED). 0 otherwise. 
sender_component_id | `uint8_t` | | Component ID of the MAVLink enabled input device currently providing manual control. Set whenever a MAVLink enabled input device is contributing, i.e. for both [MAV_MANUAL_INPUT_SOURCE_MAVLINK](#MAV_MANUAL_INPUT_SOURCE_MAVLINK) and [MAV_MANUAL_INPUT_SOURCE_MIXED](#MAV_MANUAL_INPUT_SOURCE_MIXED). 0 otherwise. 


### DISTANCE_SENSOR_INFO (516) — [WIP] {#DISTANCE_SENSOR_INFO}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Static characteristics of a distance sensor (onboard rangefinder).

Measurements are sent in [DISTANCE_SENSOR_V2](#DISTANCE_SENSOR_V2).

Field Name | Type | Units | Values | Description
--- | --- | --- | --- | ---
id | `uint8_t` | | | Sensor ID. Matches the id field of [DISTANCE_SENSOR_V2](#DISTANCE_SENSOR_V2).<br>[Instance field]: Uniquely identifies a device/subcomponent within a single source/target MAVLink component. 
type | `uint8_t` | | [MAV_DISTANCE_SENSOR](common.md#MAV_DISTANCE_SENSOR) | Type of distance sensor. 
min_distance | `float` | m | invalid:NaN | Minimum distance the sensor can measure. 
max_distance | `float` | m | invalid:NaN | Maximum distance the sensor can measure. 
orientation | `uint8_t` | | [MAV_SENSOR_ORIENTATION](common.md#MAV_SENSOR_ORIENTATION) | Direction the sensor faces. 
horizontal_fov | `float` | rad | invalid:NaN min:0 | Horizontal Field of View (angle) where the distance measurement is valid. NaN if unknown. 
vertical_fov | `float` | rad | invalid:NaN min:0 | Vertical Field of View (angle) where the distance measurement is valid. NaN if unknown. 
<span class='ext'>quaternion</span> <a href='#mav2_extension_field'>++</a> | `float[4]` | | invalid:[0] | Quaternion of the sensor orientation in vehicle body frame (w, x, y, z order, zero-rotation is 1, 0, 0, 0). Zero-rotation is along the vehicle body x-axis. This field is required if orientation is set to [MAV_SENSOR_ROTATION_CUSTOM](common.md#MAV_SENSOR_ROTATION_CUSTOM). Set it to 0 if invalid. 


### DISTANCE_SENSOR_V2 (517) — [WIP] {#DISTANCE_SENSOR_V2}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Distance sensor measurement, for an onboard rangefinder described by [DISTANCE_SENSOR_INFO](#DISTANCE_SENSOR_INFO). Streamed at the sensor update rate.

Field Name | Type | Units | Values | Description
--- | --- | --- | --- | ---
time_boot_ms | `uint32_t` | ms | | Timestamp (time since system boot) 
id | `uint8_t` | | | Sensor ID. Matches the id field of [DISTANCE_SENSOR_INFO](#DISTANCE_SENSOR_INFO).<br>[Instance field]: Uniquely identifies a device/subcomponent within a single source/target MAVLink component. 
distance | `float` | m | invalid:NaN | Current distance reading. NaN if not provided. 
signal_quality | `int8_t` | % | invalid:INT8_MAX | Signal quality (sensor-type specific). Represents the relation of the signal strength with the target reflectivity, distance, size or aspect, but normalised as a percentage. Values: [0-100], 0 = unusable signal, 100 = perfect signal. INT8_MAX = unknown/not provided. 


## Enumerated Types

### MAV_BATTERY_STATUS_FLAGS — [WIP] {#MAV_BATTERY_STATUS_FLAGS}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

(Bitmask) Battery status flags for fault, health and state indication.

Value | Name | Description
--- | --- | ---
<a id='MAV_BATTERY_STATUS_FLAGS_NOT_READY_TO_USE'></a>1 | [MAV_BATTERY_STATUS_FLAGS_NOT_READY_TO_USE](#MAV_BATTERY_STATUS_FLAGS_NOT_READY_TO_USE) | The battery is not ready to use (fly).<br>Set if the battery has faults or other conditions that make it unsafe to fly with.<br>Note: It will be the logical OR of other status bits (chosen by the manufacturer/integrator). 
<a id='MAV_BATTERY_STATUS_FLAGS_CHARGING'></a>2 | [MAV_BATTERY_STATUS_FLAGS_CHARGING](#MAV_BATTERY_STATUS_FLAGS_CHARGING) | Battery is charging. 
<a id='MAV_BATTERY_STATUS_FLAGS_CELL_BALANCING'></a>4 | [MAV_BATTERY_STATUS_FLAGS_CELL_BALANCING](#MAV_BATTERY_STATUS_FLAGS_CELL_BALANCING) | Battery is cell balancing (during charging).<br>Not ready to use ([MAV_BATTERY_STATUS_FLAGS_NOT_READY_TO_USE](#MAV_BATTERY_STATUS_FLAGS_NOT_READY_TO_USE) may be set). 
<a id='MAV_BATTERY_STATUS_FLAGS_FAULT_CELL_IMBALANCE'></a>8 | [MAV_BATTERY_STATUS_FLAGS_FAULT_CELL_IMBALANCE](#MAV_BATTERY_STATUS_FLAGS_FAULT_CELL_IMBALANCE) | Battery cells are not balanced.<br>Not ready to use. 
<a id='MAV_BATTERY_STATUS_FLAGS_AUTO_DISCHARGING'></a>16 | [MAV_BATTERY_STATUS_FLAGS_AUTO_DISCHARGING](#MAV_BATTERY_STATUS_FLAGS_AUTO_DISCHARGING) | Battery is auto discharging (towards storage level).<br>Not ready to use ([MAV_BATTERY_STATUS_FLAGS_NOT_READY_TO_USE](#MAV_BATTERY_STATUS_FLAGS_NOT_READY_TO_USE) would be set). 
<a id='MAV_BATTERY_STATUS_FLAGS_REQUIRES_SERVICE'></a>32 | [MAV_BATTERY_STATUS_FLAGS_REQUIRES_SERVICE](#MAV_BATTERY_STATUS_FLAGS_REQUIRES_SERVICE) | Battery requires service (not safe to fly).<br>This is set at vendor discretion.<br>It is likely to be set for most faults, and may also be set according to a maintenance schedule (such as age, or number of recharge cycles, etc.). 
<a id='MAV_BATTERY_STATUS_FLAGS_BAD_BATTERY'></a>64 | [MAV_BATTERY_STATUS_FLAGS_BAD_BATTERY](#MAV_BATTERY_STATUS_FLAGS_BAD_BATTERY) | Battery is faulty and cannot be repaired (not safe to fly).<br>This is set at vendor discretion.<br>The battery should be disposed of safely. 
<a id='MAV_BATTERY_STATUS_FLAGS_PROTECTIONS_ENABLED'></a>128 | [MAV_BATTERY_STATUS_FLAGS_PROTECTIONS_ENABLED](#MAV_BATTERY_STATUS_FLAGS_PROTECTIONS_ENABLED) | Automatic battery protection monitoring is enabled.<br>When enabled, the system will monitor for certain kinds of faults, such as cells being over-voltage.<br>If a fault is triggered then and protections are enabled then a safety fault ([MAV_BATTERY_STATUS_FLAGS_FAULT_PROTECTION_SYSTEM](#MAV_BATTERY_STATUS_FLAGS_FAULT_PROTECTION_SYSTEM)) will be set and power from the battery will be stopped.<br>Note that battery protection monitoring should only be enabled when the vehicle is landed. Once the vehicle is armed, or starts moving, the protections should be disabled to prevent false positives from disabling the output. 
<a id='MAV_BATTERY_STATUS_FLAGS_FAULT_PROTECTION_SYSTEM'></a>256 | [MAV_BATTERY_STATUS_FLAGS_FAULT_PROTECTION_SYSTEM](#MAV_BATTERY_STATUS_FLAGS_FAULT_PROTECTION_SYSTEM) | The battery fault protection system had detected a fault and cut all power from the battery.<br>This will only trigger if [MAV_BATTERY_STATUS_FLAGS_PROTECTIONS_ENABLED](#MAV_BATTERY_STATUS_FLAGS_PROTECTIONS_ENABLED) is set.<br>Other faults like [MAV_BATTERY_STATUS_FLAGS_FAULT_OVER_VOLT](#MAV_BATTERY_STATUS_FLAGS_FAULT_OVER_VOLT) may also be set, indicating the cause of the protection fault. 
<a id='MAV_BATTERY_STATUS_FLAGS_FAULT_OVER_VOLT'></a>512 | [MAV_BATTERY_STATUS_FLAGS_FAULT_OVER_VOLT](#MAV_BATTERY_STATUS_FLAGS_FAULT_OVER_VOLT) | One or more cells are above their maximum voltage rating. 
<a id='MAV_BATTERY_STATUS_FLAGS_FAULT_UNDER_VOLT'></a>1024 | [MAV_BATTERY_STATUS_FLAGS_FAULT_UNDER_VOLT](#MAV_BATTERY_STATUS_FLAGS_FAULT_UNDER_VOLT) | One or more cells are below their minimum voltage rating.<br>A battery that had deep-discharged might be irrepairably damaged, and set both [MAV_BATTERY_STATUS_FLAGS_FAULT_UNDER_VOLT](#MAV_BATTERY_STATUS_FLAGS_FAULT_UNDER_VOLT) and [MAV_BATTERY_STATUS_FLAGS_BAD_BATTERY](#MAV_BATTERY_STATUS_FLAGS_BAD_BATTERY). 
<a id='MAV_BATTERY_STATUS_FLAGS_FAULT_OVER_TEMPERATURE'></a>2048 | [MAV_BATTERY_STATUS_FLAGS_FAULT_OVER_TEMPERATURE](#MAV_BATTERY_STATUS_FLAGS_FAULT_OVER_TEMPERATURE) | Over-temperature fault. 
<a id='MAV_BATTERY_STATUS_FLAGS_FAULT_UNDER_TEMPERATURE'></a>4096 | [MAV_BATTERY_STATUS_FLAGS_FAULT_UNDER_TEMPERATURE](#MAV_BATTERY_STATUS_FLAGS_FAULT_UNDER_TEMPERATURE) | Under-temperature fault. 
<a id='MAV_BATTERY_STATUS_FLAGS_FAULT_OVER_CURRENT'></a>8192 | [MAV_BATTERY_STATUS_FLAGS_FAULT_OVER_CURRENT](#MAV_BATTERY_STATUS_FLAGS_FAULT_OVER_CURRENT) | Over-current fault. 
<a id='MAV_BATTERY_STATUS_FLAGS_FAULT_SHORT_CIRCUIT'></a>16384 | [MAV_BATTERY_STATUS_FLAGS_FAULT_SHORT_CIRCUIT](#MAV_BATTERY_STATUS_FLAGS_FAULT_SHORT_CIRCUIT) | Short circuit event detected.<br>The battery may or may not be safe to use (check other flags). 
<a id='MAV_BATTERY_STATUS_FLAGS_FAULT_INCOMPATIBLE_VOLTAGE'></a>32768 | [MAV_BATTERY_STATUS_FLAGS_FAULT_INCOMPATIBLE_VOLTAGE](#MAV_BATTERY_STATUS_FLAGS_FAULT_INCOMPATIBLE_VOLTAGE) | Voltage not compatible with power rail voltage (batteries on same power rail should have similar voltage). 
<a id='MAV_BATTERY_STATUS_FLAGS_FAULT_INCOMPATIBLE_FIRMWARE'></a>65536 | [MAV_BATTERY_STATUS_FLAGS_FAULT_INCOMPATIBLE_FIRMWARE](#MAV_BATTERY_STATUS_FLAGS_FAULT_INCOMPATIBLE_FIRMWARE) | Battery firmware is not compatible with current autopilot firmware. 
<a id='MAV_BATTERY_STATUS_FLAGS_FAULT_INCOMPATIBLE_CELLS_CONFIGURATION'></a>131072 | [MAV_BATTERY_STATUS_FLAGS_FAULT_INCOMPATIBLE_CELLS_CONFIGURATION](#MAV_BATTERY_STATUS_FLAGS_FAULT_INCOMPATIBLE_CELLS_CONFIGURATION) | Battery is not compatible due to cell configuration (e.g. 5s1p when vehicle requires 6s). 
<a id='MAV_BATTERY_STATUS_FLAGS_CAPACITY_RELATIVE_TO_FULL'></a>262144 | [MAV_BATTERY_STATUS_FLAGS_CAPACITY_RELATIVE_TO_FULL](#MAV_BATTERY_STATUS_FLAGS_CAPACITY_RELATIVE_TO_FULL) | Battery capacity_consumed and capacity_remaining values are relative to a full battery (they sum to the total capacity of the battery).<br>This flag would be set for a smart battery that can accurately determine its remaining charge across vehicle reboots and discharge/recharge cycles.<br>If unset the capacity_consumed indicates the consumption since vehicle power-on, as measured using a power monitor. The capacity_remaining, if provided, indicates the estimated remaining capacity on the assumption that the battery was full on vehicle boot.<br>If unset a GCS is recommended to advise that users fully charge the battery on power on. 
<a id='MAV_BATTERY_STATUS_FLAGS_EXTENDED'></a>2147483648 | [MAV_BATTERY_STATUS_FLAGS_EXTENDED](#MAV_BATTERY_STATUS_FLAGS_EXTENDED) | Reserved (not used). If set, this will indicate that an additional status field exists for higher status values. 

### MAV_FENCE_ACTION — [WIP] {#MAV_FENCE_ACTION}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Action taken when a fence area is breached, used in [MAV_CMD_NAV_SET_FENCE_ACTION](#MAV_CMD_NAV_SET_FENCE_ACTION).

[MAV_FENCE_ACTION_DEFAULT](#MAV_FENCE_ACTION_DEFAULT) and [MAV_FENCE_ACTION_CONTINGENCY](#MAV_FENCE_ACTION_CONTINGENCY) stand for an action configured on the vehicle.

Value | Name | Description
--- | --- | ---
<a id='MAV_FENCE_ACTION_DEFAULT'></a>0 | [MAV_FENCE_ACTION_DEFAULT](#MAV_FENCE_ACTION_DEFAULT) | The action configured on the vehicle for a fence breach (as a fallback action: the flight stack's own fallback behaviour). 
<a id='MAV_FENCE_ACTION_REPORT'></a>1 | [MAV_FENCE_ACTION_REPORT](#MAV_FENCE_ACTION_REPORT) | Report the breach to the GCS only; the vehicle carries on. 
<a id='MAV_FENCE_ACTION_HOLD'></a>2 | [MAV_FENCE_ACTION_HOLD](#MAV_FENCE_ACTION_HOLD) | Hold position, in the way appropriate to the vehicle (e.g. hover, loiter, stop). 
<a id='MAV_FENCE_ACTION_GOTO_RETURN_POINT'></a>3 | [MAV_FENCE_ACTION_GOTO_RETURN_POINT](#MAV_FENCE_ACTION_GOTO_RETURN_POINT) | Go to the fence return point ([MAV_CMD_NAV_FENCE_RETURN_POINT](common.md#MAV_CMD_NAV_FENCE_RETURN_POINT)) and hold there. 
<a id='MAV_FENCE_ACTION_BREADCRUMB_RETURN'></a>4 | [MAV_FENCE_ACTION_BREADCRUMB_RETURN](#MAV_FENCE_ACTION_BREADCRUMB_RETURN) | Return to launch along the path travelled. 
<a id='MAV_FENCE_ACTION_RTL'></a>5 | [MAV_FENCE_ACTION_RTL](#MAV_FENCE_ACTION_RTL) | Return to launch ([MAV_CMD_NAV_RETURN_TO_LAUNCH](common.md#MAV_CMD_NAV_RETURN_TO_LAUNCH)). 
<a id='MAV_FENCE_ACTION_LAND'></a>6 | [MAV_FENCE_ACTION_LAND](#MAV_FENCE_ACTION_LAND) | Land at the current location. 
<a id='MAV_FENCE_ACTION_DESCEND'></a>7 | [MAV_FENCE_ACTION_DESCEND](#MAV_FENCE_ACTION_DESCEND) | Descend and land without using a position estimate (e.g. level attitude at a fixed descent rate). 
<a id='MAV_FENCE_ACTION_TERMINATE'></a>8 | [MAV_FENCE_ACTION_TERMINATE](#MAV_FENCE_ACTION_TERMINATE) | Flight termination ([MAV_CMD_DO_FLIGHTTERMINATION](common.md#MAV_CMD_DO_FLIGHTTERMINATION)). 
<a id='MAV_FENCE_ACTION_CONTINGENCY'></a>9 | [MAV_FENCE_ACTION_CONTINGENCY](#MAV_FENCE_ACTION_CONTINGENCY) | The action for a contingency fence breach.<br>The specific action is configured on the flight stack.<br>Flight stacks that support two-layer fences with progressively more severe fence actions, where the actions are configured in the flight stack, should use [MAV_FENCE_ACTION_CONTINGENCY](#MAV_FENCE_ACTION_CONTINGENCY) for the less severe action, and [MAV_FENCE_ACTION_DEFAULT](#MAV_FENCE_ACTION_DEFAULT) for the more severe action. 

### GCS_CONTROL_STATUS_FLAGS — [WIP] {#GCS_CONTROL_STATUS_FLAGS}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

(Bitmask) [CONTROL_STATUS](#CONTROL_STATUS) flags.

Value | Name | Description
--- | --- | ---
<a id='GCS_CONTROL_STATUS_FLAGS_SYSTEM_MANAGER'></a>1 | [GCS_CONTROL_STATUS_FLAGS_SYSTEM_MANAGER](#GCS_CONTROL_STATUS_FLAGS_SYSTEM_MANAGER) | If set, this [CONTROL_STATUS](#CONTROL_STATUS) publishes the controlling GCS(s) of the whole system.<br>If unset, the [CONTROL_STATUS](#CONTROL_STATUS) indicates the controlling GCS(s) for just the component emitting the message.<br>Note that to request control of the system a GCS should send [MAV_CMD_REQUEST_OPERATOR_CONTROL](#MAV_CMD_REQUEST_OPERATOR_CONTROL) to the component emitting [CONTROL_STATUS](#CONTROL_STATUS) with this flag set. 
<a id='GCS_CONTROL_STATUS_FLAGS_TAKEOVER_ALLOWED'></a>2 | [GCS_CONTROL_STATUS_FLAGS_TAKEOVER_ALLOWED](#GCS_CONTROL_STATUS_FLAGS_TAKEOVER_ALLOWED) | Takeover allowed (requests for control will be granted). If not set requests for control will be rejected, but the controlling GCS will be notified (and may release control or allow takeover). 

### GPS_SYSTEM_ERROR_FLAGS — [WIP] {#GPS_SYSTEM_ERROR_FLAGS}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

(Bitmask) Flags indicating errors in a GPS receiver.

Value | Name | Description
--- | --- | ---
<a id='GPS_SYSTEM_ERROR_INCOMING_CORRECTIONS'></a>1 | [GPS_SYSTEM_ERROR_INCOMING_CORRECTIONS](#GPS_SYSTEM_ERROR_INCOMING_CORRECTIONS) | There are problems with incoming correction streams. 
<a id='GPS_SYSTEM_ERROR_CONFIGURATION'></a>2 | [GPS_SYSTEM_ERROR_CONFIGURATION](#GPS_SYSTEM_ERROR_CONFIGURATION) | There are problems with the configuration. 
<a id='GPS_SYSTEM_ERROR_SOFTWARE'></a>4 | [GPS_SYSTEM_ERROR_SOFTWARE](#GPS_SYSTEM_ERROR_SOFTWARE) | There are problems with the software on the GPS receiver. 
<a id='GPS_SYSTEM_ERROR_ANTENNA'></a>8 | [GPS_SYSTEM_ERROR_ANTENNA](#GPS_SYSTEM_ERROR_ANTENNA) | There are problems with an antenna connected to the GPS receiver. 
<a id='GPS_SYSTEM_ERROR_EVENT_CONGESTION'></a>16 | [GPS_SYSTEM_ERROR_EVENT_CONGESTION](#GPS_SYSTEM_ERROR_EVENT_CONGESTION) | There are problems handling all incoming events. 
<a id='GPS_SYSTEM_ERROR_CPU_OVERLOAD'></a>32 | [GPS_SYSTEM_ERROR_CPU_OVERLOAD](#GPS_SYSTEM_ERROR_CPU_OVERLOAD) | The GPS receiver CPU is overloaded. 
<a id='GPS_SYSTEM_ERROR_OUTPUT_CONGESTION'></a>64 | [GPS_SYSTEM_ERROR_OUTPUT_CONGESTION](#GPS_SYSTEM_ERROR_OUTPUT_CONGESTION) | The GPS receiver is experiencing output congestion. 

### GPS_AUTHENTICATION_STATE — [WIP] {#GPS_AUTHENTICATION_STATE}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Signal authentication state in a GPS receiver.

Value | Name | Description
--- | --- | ---
<a id='GPS_AUTHENTICATION_STATE_UNKNOWN'></a>0 | [GPS_AUTHENTICATION_STATE_UNKNOWN](#GPS_AUTHENTICATION_STATE_UNKNOWN) | The GPS receiver does not provide GPS signal authentication info. 
<a id='GPS_AUTHENTICATION_STATE_INITIALIZING'></a>1 | [GPS_AUTHENTICATION_STATE_INITIALIZING](#GPS_AUTHENTICATION_STATE_INITIALIZING) | The GPS receiver is initializing signal authentication. 
<a id='GPS_AUTHENTICATION_STATE_ERROR'></a>2 | [GPS_AUTHENTICATION_STATE_ERROR](#GPS_AUTHENTICATION_STATE_ERROR) | The GPS receiver encountered an error while initializing signal authentication. 
<a id='GPS_AUTHENTICATION_STATE_OK'></a>3 | [GPS_AUTHENTICATION_STATE_OK](#GPS_AUTHENTICATION_STATE_OK) | The GPS receiver has correctly authenticated all signals. 
<a id='GPS_AUTHENTICATION_STATE_DISABLED'></a>4 | [GPS_AUTHENTICATION_STATE_DISABLED](#GPS_AUTHENTICATION_STATE_DISABLED) | GPS signal authentication is disabled on the receiver. 

### GPS_JAMMING_STATE — [WIP] {#GPS_JAMMING_STATE}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Signal jamming state in a GPS receiver.

Value | Name | Description
--- | --- | ---
<a id='GPS_JAMMING_STATE_UNKNOWN'></a>0 | [GPS_JAMMING_STATE_UNKNOWN](#GPS_JAMMING_STATE_UNKNOWN) | The GPS receiver does not provide GPS signal jamming info. 
<a id='GPS_JAMMING_STATE_NOT_JAMMED'></a>1 | [GPS_JAMMING_STATE_NOT_JAMMED](#GPS_JAMMING_STATE_NOT_JAMMED) | The GPS receiver detected no signal jamming. 
<a id='GPS_JAMMING_STATE_MITIGATED'></a>2 | [GPS_JAMMING_STATE_MITIGATED](#GPS_JAMMING_STATE_MITIGATED) | The GPS receiver detected and mitigated signal jamming. 
<a id='GPS_JAMMING_STATE_DETECTED'></a>3 | [GPS_JAMMING_STATE_DETECTED](#GPS_JAMMING_STATE_DETECTED) | The GPS receiver detected signal jamming. 

### GPS_SPOOFING_STATE — [WIP] {#GPS_SPOOFING_STATE}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Signal spoofing state in a GPS receiver.

Value | Name | Description
--- | --- | ---
<a id='GPS_SPOOFING_STATE_UNKNOWN'></a>0 | [GPS_SPOOFING_STATE_UNKNOWN](#GPS_SPOOFING_STATE_UNKNOWN) | The GPS receiver does not provide GPS signal spoofing info. 
<a id='GPS_SPOOFING_STATE_NOT_SPOOFED'></a>1 | [GPS_SPOOFING_STATE_NOT_SPOOFED](#GPS_SPOOFING_STATE_NOT_SPOOFED) | The GPS receiver detected no signal spoofing. 
<a id='GPS_SPOOFING_STATE_MITIGATED'></a>2 | [GPS_SPOOFING_STATE_MITIGATED](#GPS_SPOOFING_STATE_MITIGATED) | The GPS receiver detected and mitigated signal spoofing. 
<a id='GPS_SPOOFING_STATE_DETECTED'></a>3 | [GPS_SPOOFING_STATE_DETECTED](#GPS_SPOOFING_STATE_DETECTED) | The GPS receiver detected signal spoofing but still has a fix. 

### GPS_RAIM_STATE — [WIP] {#GPS_RAIM_STATE}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

State of RAIM processing.

Value | Name | Description
--- | --- | ---
<a id='GPS_RAIM_STATE_UNKNOWN'></a>0 | [GPS_RAIM_STATE_UNKNOWN](#GPS_RAIM_STATE_UNKNOWN) | RAIM capability is unknown. 
<a id='GPS_RAIM_STATE_DISABLED'></a>1 | [GPS_RAIM_STATE_DISABLED](#GPS_RAIM_STATE_DISABLED) | RAIM is disabled. 
<a id='GPS_RAIM_STATE_OK'></a>2 | [GPS_RAIM_STATE_OK](#GPS_RAIM_STATE_OK) | RAIM integrity check was successful. 
<a id='GPS_RAIM_STATE_FAILED'></a>3 | [GPS_RAIM_STATE_FAILED](#GPS_RAIM_STATE_FAILED) | RAIM integrity check failed. 

### ACTUATOR_TEST_GROUP — [WIP] {#ACTUATOR_TEST_GROUP}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Actuator groups to test in [MAV_CMD_ACTUATOR_GROUP_TEST](#MAV_CMD_ACTUATOR_GROUP_TEST).

Value | Name | Description
--- | --- | ---
<a id='ACTUATOR_TEST_GROUP_ROLL_TORQUE'></a>0 | [ACTUATOR_TEST_GROUP_ROLL_TORQUE](#ACTUATOR_TEST_GROUP_ROLL_TORQUE) | Actuators that contribute to roll torque. 
<a id='ACTUATOR_TEST_GROUP_PITCH_TORQUE'></a>1 | [ACTUATOR_TEST_GROUP_PITCH_TORQUE](#ACTUATOR_TEST_GROUP_PITCH_TORQUE) | Actuators that contribute to pitch torque. 
<a id='ACTUATOR_TEST_GROUP_YAW_TORQUE'></a>2 | [ACTUATOR_TEST_GROUP_YAW_TORQUE](#ACTUATOR_TEST_GROUP_YAW_TORQUE) | Actuators that contribute to yaw torque. 
<a id='ACTUATOR_TEST_GROUP_COLLECTIVE_TILT'></a>3 | [ACTUATOR_TEST_GROUP_COLLECTIVE_TILT](#ACTUATOR_TEST_GROUP_COLLECTIVE_TILT) | Actuators that affect collective tilt. 
<a id='ACTUATOR_TEST_GROUP_X_THRUST'></a>4 | [ACTUATOR_TEST_GROUP_X_THRUST](#ACTUATOR_TEST_GROUP_X_THRUST) | Actuators that contribute to x (longitudinal, positive = forward) thrust. 
<a id='ACTUATOR_TEST_GROUP_Y_THRUST'></a>5 | [ACTUATOR_TEST_GROUP_Y_THRUST](#ACTUATOR_TEST_GROUP_Y_THRUST) | Actuators that contribute to y (lateral, positive = right) thrust. 
<a id='ACTUATOR_TEST_GROUP_Z_THRUST'></a>6 | [ACTUATOR_TEST_GROUP_Z_THRUST](#ACTUATOR_TEST_GROUP_Z_THRUST) | Actuators that contribute to z (vertical, positive = down) thrust. 

### ESC_FIRMWARE — [WIP] {#ESC_FIRMWARE}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

ESC firmware type identifier.

Value | Name | Description
--- | --- | ---
<a id='ESC_FIRMWARE_UNKNOWN'></a>0 | [ESC_FIRMWARE_UNKNOWN](#ESC_FIRMWARE_UNKNOWN) | Unknown firmware. 
<a id='ESC_FIRMWARE_AM32'></a>1 | [ESC_FIRMWARE_AM32](#ESC_FIRMWARE_AM32) | AM32 open source ESC firmware. 
<a id='ESC_FIRMWARE_BLUEJAY'></a>2 | [ESC_FIRMWARE_BLUEJAY](#ESC_FIRMWARE_BLUEJAY) | Bluejay open source ESC firmware. 
<a id='ESC_FIRMWARE_BLHELI32'></a>3 | [ESC_FIRMWARE_BLHELI32](#ESC_FIRMWARE_BLHELI32) | BLHeli32 ESC firmware. 

### RANGING_BEACON_ALT_TYPE — [WIP] {#RANGING_BEACON_ALT_TYPE}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Altitude reference for [RANGING_BEACON](#RANGING_BEACON) alt field.

Value | Name | Description
--- | --- | ---
<a id='RANGING_BEACON_ALT_TYPE_WGS84'></a>0 | [RANGING_BEACON_ALT_TYPE_WGS84](#RANGING_BEACON_ALT_TYPE_WGS84) | Altitude above WGS84 ellipsoid. 
<a id='RANGING_BEACON_ALT_TYPE_MSL'></a>1 | [RANGING_BEACON_ALT_TYPE_MSL](#RANGING_BEACON_ALT_TYPE_MSL) | Altitude above Mean Sea Level (AMSL). 

### RANGING_BEACON_STATUS_FLAG — [WIP] {#RANGING_BEACON_STATUS_FLAG}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

(Bitmask) Status flags for a [RANGING_BEACON](#RANGING_BEACON).

Value | Name | Description
--- | --- | ---
<a id='RANGING_BEACON_STATUS_FLAG_STATION_SIGNAL_POOR'></a>1 | [RANGING_BEACON_STATUS_FLAG_STATION_SIGNAL_POOR](#RANGING_BEACON_STATUS_FLAG_STATION_SIGNAL_POOR) | Station signal is poor. This might indicate channel fading, interference, or other signal quality issues. 

### ESTIMATOR_SENSOR_FUSION_SOURCE — [WIP] {#ESTIMATOR_SENSOR_FUSION_SOURCE}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Estimator sensor fusion source types. Used in [MAV_CMD_ESTIMATOR_SENSOR_ENABLE](#MAV_CMD_ESTIMATOR_SENSOR_ENABLE) and as array index in [ESTIMATOR_SENSOR_FUSION_STATUS](#ESTIMATOR_SENSOR_FUSION_STATUS).

Value | Name | Description
--- | --- | ---
<a id='ESTIMATOR_SENSOR_FUSION_SOURCE_GPS'></a>0 | [ESTIMATOR_SENSOR_FUSION_SOURCE_GPS](#ESTIMATOR_SENSOR_FUSION_SOURCE_GPS) | GNSS 
<a id='ESTIMATOR_SENSOR_FUSION_SOURCE_OF'></a>1 | [ESTIMATOR_SENSOR_FUSION_SOURCE_OF](#ESTIMATOR_SENSOR_FUSION_SOURCE_OF) | Optical Flow 
<a id='ESTIMATOR_SENSOR_FUSION_SOURCE_EV'></a>2 | [ESTIMATOR_SENSOR_FUSION_SOURCE_EV](#ESTIMATOR_SENSOR_FUSION_SOURCE_EV) | External Vision 
<a id='ESTIMATOR_SENSOR_FUSION_SOURCE_AGP'></a>3 | [ESTIMATOR_SENSOR_FUSION_SOURCE_AGP](#ESTIMATOR_SENSOR_FUSION_SOURCE_AGP) | Auxiliary Global Position 
<a id='ESTIMATOR_SENSOR_FUSION_SOURCE_BARO'></a>4 | [ESTIMATOR_SENSOR_FUSION_SOURCE_BARO](#ESTIMATOR_SENSOR_FUSION_SOURCE_BARO) | Barometer 
<a id='ESTIMATOR_SENSOR_FUSION_SOURCE_RNG'></a>5 | [ESTIMATOR_SENSOR_FUSION_SOURCE_RNG](#ESTIMATOR_SENSOR_FUSION_SOURCE_RNG) | Range Finder 
<a id='ESTIMATOR_SENSOR_FUSION_SOURCE_MAG'></a>6 | [ESTIMATOR_SENSOR_FUSION_SOURCE_MAG](#ESTIMATOR_SENSOR_FUSION_SOURCE_MAG) | Magnetometer 
<a id='ESTIMATOR_SENSOR_FUSION_SOURCE_ASPD'></a>7 | [ESTIMATOR_SENSOR_FUSION_SOURCE_ASPD](#ESTIMATOR_SENSOR_FUSION_SOURCE_ASPD) | Airspeed 
<a id='ESTIMATOR_SENSOR_FUSION_SOURCE_RANGING_BEACON'></a>8 | [ESTIMATOR_SENSOR_FUSION_SOURCE_RANGING_BEACON](#ESTIMATOR_SENSOR_FUSION_SOURCE_RANGING_BEACON) | Ranging Beacon 

### ESTIMATOR_SENSOR_FUSION_ACTION — [WIP] {#ESTIMATOR_SENSOR_FUSION_ACTION}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Estimator sensor fusion action types. Used in [MAV_CMD_ESTIMATOR_SENSOR_ENABLE](#MAV_CMD_ESTIMATOR_SENSOR_ENABLE). Stack is always cleared after an apply command.

Value | Name | Description
--- | --- | ---
<a id='ESTIMATOR_SENSOR_FUSION_ACTION_ADD'></a>0 | [ESTIMATOR_SENSOR_FUSION_ACTION_ADD](#ESTIMATOR_SENSOR_FUSION_ACTION_ADD) | Stack the enable/disable actions on top of the currently cached ones. No changes are applied. 
<a id='ESTIMATOR_SENSOR_FUSION_ACTION_APPLY'></a>1 | [ESTIMATOR_SENSOR_FUSION_ACTION_APPLY](#ESTIMATOR_SENSOR_FUSION_ACTION_APPLY) | Apply the currently cached changes. 
<a id='ESTIMATOR_SENSOR_FUSION_ACTION_CLEAR'></a>2 | [ESTIMATOR_SENSOR_FUSION_ACTION_CLEAR](#ESTIMATOR_SENSOR_FUSION_ACTION_CLEAR) | Clears the current stash of changes and starts a new one. No changes are applied. 
<a id='ESTIMATOR_SENSOR_FUSION_ACTION_CLEAR_AND_APPLY'></a>3 | [ESTIMATOR_SENSOR_FUSION_ACTION_CLEAR_AND_APPLY](#ESTIMATOR_SENSOR_FUSION_ACTION_CLEAR_AND_APPLY) | Clear the cache, add the actions and apply them. 

### MAV_MANUAL_INPUT_SOURCE — [WIP] {#MAV_MANUAL_INPUT_SOURCE}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Source of manual control input currently selected by the autopilot's manual control arbitration.

Value | Name | Description
--- | --- | ---
<a id='MAV_MANUAL_INPUT_SOURCE_NONE'></a>0 | [MAV_MANUAL_INPUT_SOURCE_NONE](#MAV_MANUAL_INPUT_SOURCE_NONE) | No manual input messages are currently being provided. 
<a id='MAV_MANUAL_INPUT_SOURCE_RC'></a>1 | [MAV_MANUAL_INPUT_SOURCE_RC](#MAV_MANUAL_INPUT_SOURCE_RC) | Manual input messages are being provided by a radio control (RC) receiver. 
<a id='MAV_MANUAL_INPUT_SOURCE_MAVLINK'></a>2 | [MAV_MANUAL_INPUT_SOURCE_MAVLINK](#MAV_MANUAL_INPUT_SOURCE_MAVLINK) | Manual input messages are being provided by a MAVLink enabled input device (e.g. via [MANUAL_CONTROL](common.md#MANUAL_CONTROL) messages). The specific device is identified by the sender_system_id and sender_component_id fields. 
<a id='MAV_MANUAL_INPUT_SOURCE_MIXED'></a>3 | [MAV_MANUAL_INPUT_SOURCE_MIXED](#MAV_MANUAL_INPUT_SOURCE_MIXED) | Manual input messages are being provided simultaneously by both a radio control (RC) receiver and a MAVLink enabled input device. 

### EFI_PERFORMANCE_STATUS_FLAGS — [WIP] {#EFI_PERFORMANCE_STATUS_FLAGS}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

(Bitmask) Status flags for the EFI Electronic Control Unit (ECU). Reported in [EFI_PERFORMANCE](#EFI_PERFORMANCE). Each bit is an independent boolean condition. A flag that is 0 means either "not asserted" or "not supported by this ECU"; the two cannot be distinguished from the bitmask alone.

Value | Name | Description
--- | --- | ---
<a id='EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_RUNNING'></a>1 | [EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_RUNNING](#EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_RUNNING) | Engine is running. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_STARTER_ACTIVE'></a>2 | [EFI_PERFORMANCE_STATUS_FLAGS_STARTER_ACTIVE](#EFI_PERFORMANCE_STATUS_FLAGS_STARTER_ACTIVE) | Starter motor is engaged / engine is cranking. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_SHUTTING_DOWN'></a>4 | [EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_SHUTTING_DOWN](#EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_SHUTTING_DOWN) | Controlled engine shutdown is in progress. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_EMERGENCY_STOP'></a>8 | [EFI_PERFORMANCE_STATUS_FLAGS_EMERGENCY_STOP](#EFI_PERFORMANCE_STATUS_FLAGS_EMERGENCY_STOP) | Emergency stop has been asserted. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_REV_LIMIT_EXCEEDED'></a>16 | [EFI_PERFORMANCE_STATUS_FLAGS_REV_LIMIT_EXCEEDED](#EFI_PERFORMANCE_STATUS_FLAGS_REV_LIMIT_EXCEEDED) | Engine rev limiter is active. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_FAULT'></a>32 | [EFI_PERFORMANCE_STATUS_FLAGS_FAULT](#EFI_PERFORMANCE_STATUS_FLAGS_FAULT) | An unclassified fault (check-engine) has been detected by the ECU. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_WARNING_LEVEL_1'></a>64 | [EFI_PERFORMANCE_STATUS_FLAGS_WARNING_LEVEL_1](#EFI_PERFORMANCE_STATUS_FLAGS_WARNING_LEVEL_1) | Severity level 1 warning is active. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_WARNING_LEVEL_2'></a>128 | [EFI_PERFORMANCE_STATUS_FLAGS_WARNING_LEVEL_2](#EFI_PERFORMANCE_STATUS_FLAGS_WARNING_LEVEL_2) | Severity level 2 warning is active. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_MAINTENANCE_REQUIRED'></a>256 | [EFI_PERFORMANCE_STATUS_FLAGS_MAINTENANCE_REQUIRED](#EFI_PERFORMANCE_STATUS_FLAGS_MAINTENANCE_REQUIRED) | ECU reports that maintenance/service is due. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_COMMS_ERROR'></a>512 | [EFI_PERFORMANCE_STATUS_FLAGS_COMMS_ERROR](#EFI_PERFORMANCE_STATUS_FLAGS_COMMS_ERROR) | ECU/engine internal communication error. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_POWER_REDUCTION_ACTIVE'></a>1024 | [EFI_PERFORMANCE_STATUS_FLAGS_POWER_REDUCTION_ACTIVE](#EFI_PERFORMANCE_STATUS_FLAGS_POWER_REDUCTION_ACTIVE) | ECU is limiting/reducing engine output power. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_CRANK_SENSOR_FAULT'></a>2048 | [EFI_PERFORMANCE_STATUS_FLAGS_CRANK_SENSOR_FAULT](#EFI_PERFORMANCE_STATUS_FLAGS_CRANK_SENSOR_FAULT) | Crankshaft / RPM sensor has faulted. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_THROTTLE_SENSOR_FAULT'></a>4096 | [EFI_PERFORMANCE_STATUS_FLAGS_THROTTLE_SENSOR_FAULT](#EFI_PERFORMANCE_STATUS_FLAGS_THROTTLE_SENSOR_FAULT) | Throttle-position sensor has faulted. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_TEMP_SENSOR_FAULT'></a>8192 | [EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_TEMP_SENSOR_FAULT](#EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_TEMP_SENSOR_FAULT) | Engine-temperature sensor has faulted. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_AIR_TEMP_SENSOR_FAULT'></a>16384 | [EFI_PERFORMANCE_STATUS_FLAGS_AIR_TEMP_SENSOR_FAULT](#EFI_PERFORMANCE_STATUS_FLAGS_AIR_TEMP_SENSOR_FAULT) | Intake-air-temperature sensor has faulted. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_AIR_PRESSURE_SENSOR_FAULT'></a>32768 | [EFI_PERFORMANCE_STATUS_FLAGS_AIR_PRESSURE_SENSOR_FAULT](#EFI_PERFORMANCE_STATUS_FLAGS_AIR_PRESSURE_SENSOR_FAULT) | Intake-air-pressure sensor has faulted. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_ECU_OVER_TEMPERATURE'></a>65536 | [EFI_PERFORMANCE_STATUS_FLAGS_ECU_OVER_TEMPERATURE](#EFI_PERFORMANCE_STATUS_FLAGS_ECU_OVER_TEMPERATURE) | ECU temperature has exceeded the warning threshold. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_OVER_TEMPERATURE'></a>131072 | [EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_OVER_TEMPERATURE](#EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_OVER_TEMPERATURE) | Engine temperature has exceeded the fault threshold (overheating). 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_TEMP_ABOVE_NOMINAL'></a>262144 | [EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_TEMP_ABOVE_NOMINAL](#EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_TEMP_ABOVE_NOMINAL) | Engine temperature is above nominal (warning). 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_TEMP_BELOW_NOMINAL'></a>524288 | [EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_TEMP_BELOW_NOMINAL](#EFI_PERFORMANCE_STATUS_FLAGS_ENGINE_TEMP_BELOW_NOMINAL) | Engine temperature is below nominal (not yet warmed up). 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_EGT_ABOVE_NOMINAL'></a>1048576 | [EFI_PERFORMANCE_STATUS_FLAGS_EGT_ABOVE_NOMINAL](#EFI_PERFORMANCE_STATUS_FLAGS_EGT_ABOVE_NOMINAL) | Exhaust-gas temperature is above nominal. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_LOW_COOLANT_LEVEL'></a>2097152 | [EFI_PERFORMANCE_STATUS_FLAGS_LOW_COOLANT_LEVEL](#EFI_PERFORMANCE_STATUS_FLAGS_LOW_COOLANT_LEVEL) | Coolant level is low. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_COOLANT_FLOW_FAULT'></a>4194304 | [EFI_PERFORMANCE_STATUS_FLAGS_COOLANT_FLOW_FAULT](#EFI_PERFORMANCE_STATUS_FLAGS_COOLANT_FLOW_FAULT) | Coolant water-flow fault. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_FUEL_PUMP_ACTIVE'></a>8388608 | [EFI_PERFORMANCE_STATUS_FLAGS_FUEL_PUMP_ACTIVE](#EFI_PERFORMANCE_STATUS_FLAGS_FUEL_PUMP_ACTIVE) | Fuel pump is active. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_LOW_FUEL_PRESSURE'></a>16777216 | [EFI_PERFORMANCE_STATUS_FLAGS_LOW_FUEL_PRESSURE](#EFI_PERFORMANCE_STATUS_FLAGS_LOW_FUEL_PRESSURE) | Fuel pressure is below the minimum operating threshold. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_HIGH_FUEL_PRESSURE'></a>33554432 | [EFI_PERFORMANCE_STATUS_FLAGS_HIGH_FUEL_PRESSURE](#EFI_PERFORMANCE_STATUS_FLAGS_HIGH_FUEL_PRESSURE) | Fuel pressure is above the maximum operating threshold. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_WATER_IN_FUEL'></a>67108864 | [EFI_PERFORMANCE_STATUS_FLAGS_WATER_IN_FUEL](#EFI_PERFORMANCE_STATUS_FLAGS_WATER_IN_FUEL) | Water has been detected in the fuel. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_LOW_OIL_PRESSURE'></a>134217728 | [EFI_PERFORMANCE_STATUS_FLAGS_LOW_OIL_PRESSURE](#EFI_PERFORMANCE_STATUS_FLAGS_LOW_OIL_PRESSURE) | Oil pressure is below the minimum operating threshold. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_HIGH_OIL_PRESSURE'></a>268435456 | [EFI_PERFORMANCE_STATUS_FLAGS_HIGH_OIL_PRESSURE](#EFI_PERFORMANCE_STATUS_FLAGS_HIGH_OIL_PRESSURE) | Oil pressure is above the maximum operating threshold. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_LOW_OIL_LEVEL'></a>536870912 | [EFI_PERFORMANCE_STATUS_FLAGS_LOW_OIL_LEVEL](#EFI_PERFORMANCE_STATUS_FLAGS_LOW_OIL_LEVEL) | Oil level is low. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_IGNITION_ACTIVE'></a>1073741824 | [EFI_PERFORMANCE_STATUS_FLAGS_IGNITION_ACTIVE](#EFI_PERFORMANCE_STATUS_FLAGS_IGNITION_ACTIVE) | Ignition system is active. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_IGNITION_REDUNDANCY_LOST'></a>2147483648 | [EFI_PERFORMANCE_STATUS_FLAGS_IGNITION_REDUNDANCY_LOST](#EFI_PERFORMANCE_STATUS_FLAGS_IGNITION_REDUNDANCY_LOST) | Redundant (dual) ignition degraded - only one spark source is firing. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_PREHEAT_ACTIVE'></a>4294967296 | [EFI_PERFORMANCE_STATUS_FLAGS_PREHEAT_ACTIVE](#EFI_PERFORMANCE_STATUS_FLAGS_PREHEAT_ACTIVE) | Glow/preheat is active. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_LOW_SUPPLY_VOLTAGE'></a>8589934592 | [EFI_PERFORMANCE_STATUS_FLAGS_LOW_SUPPLY_VOLTAGE](#EFI_PERFORMANCE_STATUS_FLAGS_LOW_SUPPLY_VOLTAGE) | ECU supply/system voltage is low. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_CHARGING_ACTIVE'></a>17179869184 | [EFI_PERFORMANCE_STATUS_FLAGS_CHARGING_ACTIVE](#EFI_PERFORMANCE_STATUS_FLAGS_CHARGING_ACTIVE) | Alternator/charging system is active. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_DETONATION_OBSERVED'></a>34359738368 | [EFI_PERFORMANCE_STATUS_FLAGS_DETONATION_OBSERVED](#EFI_PERFORMANCE_STATUS_FLAGS_DETONATION_OBSERVED) | Detonation/knock has been observed. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_MISFIRE_OBSERVED'></a>68719476736 | [EFI_PERFORMANCE_STATUS_FLAGS_MISFIRE_OBSERVED](#EFI_PERFORMANCE_STATUS_FLAGS_MISFIRE_OBSERVED) | Misfire has been observed. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_DEBRIS_DETECTED'></a>137438953472 | [EFI_PERFORMANCE_STATUS_FLAGS_DEBRIS_DETECTED](#EFI_PERFORMANCE_STATUS_FLAGS_DEBRIS_DETECTED) | Foreign debris has been detected. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_HIGH_BOOST_PRESSURE'></a>274877906944 | [EFI_PERFORMANCE_STATUS_FLAGS_HIGH_BOOST_PRESSURE](#EFI_PERFORMANCE_STATUS_FLAGS_HIGH_BOOST_PRESSURE) | Boost pressure is above threshold. 
<a id='EFI_PERFORMANCE_STATUS_FLAGS_EGR_SYSTEM_FAULT'></a>549755813888 | [EFI_PERFORMANCE_STATUS_FLAGS_EGR_SYSTEM_FAULT](#EFI_PERFORMANCE_STATUS_FLAGS_EGR_SYSTEM_FAULT) | Exhaust-gas-recirculation (EGR) system fault. 

## Commands (MAV_CMD) {#mav_commands}

### MAV_CMD_ACTUATOR_GROUP_TEST (309) — [WIP] <span class="VPBadge info" title="Can be sent as a command (COMMAND_INT/COMMAND_LONG)">Command</span> {#MAV_CMD_ACTUATOR_GROUP_TEST}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Command to test groups of related actuators together.

This might include groups such as the actuators that contribute to roll, pitch, or yaw torque, actuators that contribute to thrust in x, y, z axis, tilt mechanisms, flaps and spoilers, and so on.
This is similar to [MAV_CMD_ACTUATOR_TEST](common.md#MAV_CMD_ACTUATOR_TEST), except that multiple actuators may be affected.
Different groups may also affect the same actuators (as in the case of controls that affect torque in different axes).

Param (Label) | Description | Values
--- | --- | ---
1 (Group) | Actuator group to check, such as actuators related to roll torque. | [ACTUATOR_TEST_GROUP](#ACTUATOR_TEST_GROUP) 
2 (Value) | Value to set. This is a normalized value across the full range of the tested group [-1,1]. | min: -1 max: 1 
3 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
4 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
5 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
6 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
7 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   


### MAV_CMD_DO_SET_SYS_CMP_ID (610) — [WIP] <span class="VPBadge info" title="Can be sent as a command (COMMAND_INT/COMMAND_LONG)">Command</span> {#MAV_CMD_DO_SET_SYS_CMP_ID}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Set system and component id.
This allows moving of a system and all its components to a new system id, or moving a particular component to a new system/component id.
Recipients must reject command addressed to broadcast system ID.

Param (Label) | Description | Values
--- | --- | ---
1 (System ID) | New system ID for target component(s). 0: ignore and reject command (broadcast system ID not allowed). | min: 1 max: 255 inc: 1 
2 (Component ID) | New component ID for target component(s). 0: ignore (component IDs don't change). | min: 0 max: 255 inc: 1 
3 (Reboot) | Reboot components after ID change. Any non-zero value triggers the reboot. |   
4 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
5 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
6 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
7 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   


### MAV_CMD_EXTERNAL_ATTITUDE_ESTIMATE (620) — [WIP] <span class="VPBadge info" title="Can be sent as a command (COMMAND_INT/COMMAND_LONG)">Command</span> {#MAV_CMD_EXTERNAL_ATTITUDE_ESTIMATE}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Set an external estimate of vehicle attitude.

This might be used to provide an initial attitude (especially heading) estimate to the estimator (EKF). Angles are defined in a 3-2-1 (yaw-pitch-roll) intrinsic Tait-Bryan sequence.

Param (Label) | Description | Values | Units
--- | --- | --- | ---
1 (Roll) | Roll angle. Set to NaN if unknown. | min: 0 max: 360 | deg 
2 (Pitch) | Pitch angle. Set to NaN if unknown. | min: 0 max: 360 | deg 
3 (Yaw) | Yaw/heading (relative to true north) angle. Set to NaN if unknown. | min: 0 max: 360 | deg 
4 (Tilt accuracy) | Estimated 1 sigma accuracy of roll and pitch angles. Set to NaN if unknown. |   | deg 
5 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   |   
6 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   |   
7 (Yaw accuracy) | Estimated 1 sigma accuracy of yaw angle. Set to NaN if unknown. |   | deg 


### MAV_CMD_CAMERA_START_MTI (2020) — [WIP] <span class="VPBadge info" title="Can be sent as a command (COMMAND_INT/COMMAND_LONG)">Command</span> {#MAV_CMD_CAMERA_START_MTI}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Enable Moving Target Indicators (MTI) on streamed video.

Support for feature can be checked with [CAMERA_CAP_FLAGS_HAS_MTI](common.md#CAMERA_CAP_FLAGS_HAS_MTI), and disabled with [MAV_CMD_CAMERA_STOP_MTI](#MAV_CMD_CAMERA_STOP_MTI).

Param (Label) | Description | Values
--- | --- | ---
1 (Target Camera ID) | Target camera ID. 7 to 255: MAVLink camera component id. 1 to 6 for cameras attached to the autopilot, which don't have a distinct component id. 0: all cameras. This is used to target specific autopilot-connected cameras. It is also used to target specific cameras when the [MAV_CMD](#mav_commands) is used in a mission. | min: 0 max: 255 inc: 1 
2 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
3 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
4 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
5 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
6 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
7 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   


### MAV_CMD_CAMERA_STOP_MTI (2021) — [WIP] <span class="VPBadge info" title="Can be sent as a command (COMMAND_INT/COMMAND_LONG)">Command</span> {#MAV_CMD_CAMERA_STOP_MTI}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Disable Moving Target Indicators (MTI) on streamed video.

Param (Label) | Description | Values
--- | --- | ---
1 (Target Camera ID) | Target camera ID. 7 to 255: MAVLink camera component id. 1 to 6 for cameras attached to the autopilot, which don't have a distinct component id. 0: all cameras. This is used to target specific autopilot-connected cameras. It is also used to target specific cameras when the [MAV_CMD](#mav_commands) is used in a mission. | min: 0 max: 255 inc: 1 
2 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
3 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
4 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
5 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
6 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
7 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   


### MAV_CMD_NAV_SET_FENCE_ACTION (5006) — [WIP] <span class="VPBadge warning" title="Can be used in a geofence plan">Fence</span> {#MAV_CMD_NAV_SET_FENCE_ACTION}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Breach action for the next fence area in a geofence definition.

This item applies only to the fence area immediately after it: a polygon (all of its vertices, e.g. [MAV_CMD_NAV_FENCE_POLYGON_VERTEX_INCLUSION](common.md#MAV_CMD_NAV_FENCE_POLYGON_VERTEX_INCLUSION)) or a circle (e.g. [MAV_CMD_NAV_FENCE_CIRCLE_INCLUSION](common.md#MAV_CMD_NAV_FENCE_CIRCLE_INCLUSION) or [MAV_CMD_NAV_FENCE_CIRCLE_EXCLUSION](common.md#MAV_CMD_NAV_FENCE_CIRCLE_EXCLUSION)).
Fence areas without a preceding [MAV_CMD_NAV_SET_FENCE_ACTION](#MAV_CMD_NAV_SET_FENCE_ACTION) use the action configured on the vehicle.
The actions are tried in order: if the vehicle cannot start an action when the area is breached (for example RTL without a home position), it tries the next one.
[MAV_FENCE_ACTION_DEFAULT](#MAV_FENCE_ACTION_DEFAULT) (or NaN) ends the list; any later actions must also be [MAV_FENCE_ACTION_DEFAULT](#MAV_FENCE_ACTION_DEFAULT).
The actions of a fence area are taken when that area becomes breached. If several areas become breached at the same time (for example where they overlap), which area's actions are taken is undefined.
A flight stack must reject a geofence definition containing an action it does not support ([MAV_MISSION_INVALID_PARAM1](common.md#MAV_MISSION_INVALID_PARAM1) to [MAV_MISSION_INVALID_PARAM3](common.md#MAV_MISSION_INVALID_PARAM3)), or in which this item is not immediately followed by a polygon or circle fence area ([MAV_MISSION_ERROR](common.md#MAV_MISSION_ERROR)).
Flight stacks that do not support this item reject the geofence definition with [MAV_MISSION_UNSUPPORTED](common.md#MAV_MISSION_UNSUPPORTED).

Param (Label) | Description | Values
--- | --- | ---
1 (Action) | Action on breach. [MAV_FENCE_ACTION_DEFAULT](#MAV_FENCE_ACTION_DEFAULT): the action configured on the vehicle. | [MAV_FENCE_ACTION](#MAV_FENCE_ACTION) 
2 (Fallback Action) | Action if the Action cannot be taken. [MAV_FENCE_ACTION_DEFAULT](#MAV_FENCE_ACTION_DEFAULT): the flight stack's own fallback behaviour. | [MAV_FENCE_ACTION](#MAV_FENCE_ACTION) 
3 (Second Fallback Action) | Action if the Fallback Action cannot be taken either. [MAV_FENCE_ACTION_DEFAULT](#MAV_FENCE_ACTION_DEFAULT): the flight stack's own fallback behaviour. | [MAV_FENCE_ACTION](#MAV_FENCE_ACTION) 
4 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
5 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
6 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
7 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   


### MAV_CMD_ODID_SET_EMERGENCY (12900) — [WIP] <span class="VPBadge info" title="Can be sent as a command (COMMAND_INT/COMMAND_LONG)">Command</span> {#MAV_CMD_ODID_SET_EMERGENCY}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Used to manually set/unset emergency status for remote id.

This is for compliance with MOC ASTM docs, specifically F358 section 7.7: "Emergency Status Indicator".
The requirement can also be satisfied by automatic setting of the emergency status by flight stack, and that approach is preferred.
See https://mavlink.io/en/services/opendroneid.html for more information.

Param (Label) | Description | Values
--- | --- | ---
1 (Number) | Set/unset emergency 0: unset, 1: set | min: 0 inc: 1 
2 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
3 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
4 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
5 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
6 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
7 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   


### MAV_CMD_REQUEST_OPERATOR_CONTROL (32100) — [WIP] <span class="VPBadge info" title="Can be sent as a command (COMMAND_INT/COMMAND_LONG)">Command</span> {#MAV_CMD_REQUEST_OPERATOR_CONTROL}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Request exclusive control of a system or special system feature by a GCS.


The operator control protocol supports two modes:
- In single-owner mode there is a single GCS "owner" that can send state changing operations to the whole system, and this command can be used to request takeover of that ownership role.
- In multi-owner mode the flight stack allows multiple GCS to be "owners" and send (most) state changing operations (which GCS those are is implementation-dependent, and not controlled by this protocol).
However only one GCS owner can control manual input of the vehicle: this command can be used to request takeover of that ownership role.

A controlled system should only accept MAVLink operations that change the state of the vehicle, such as commands and command-like messages, which are sent by its controlling GCS(s) (or from other components in its own system/with the same system id, such as a companion computer).
Commands to control the vehicle from other systems should be rejected with [MAV_RESULT_NOT_IN_CONTROL](common.md#MAV_RESULT_NOT_IN_CONTROL) (except for this command, which may be acknowledged with [MAV_RESULT_ACCEPTED](common.md#MAV_RESULT_ACCEPTED) if control is granted).
Messages and commands that don't control or change vehicle movement or functionality, such as telemetry requests, may still be send from (and to) a controlled system.

GCS control of the whole system is managed via a single component that we will refer to here as the "system manager component".
This component streams the [CONTROL_STATUS](#CONTROL_STATUS) message and sets the [GCS_CONTROL_STATUS_FLAGS_SYSTEM_MANAGER](#GCS_CONTROL_STATUS_FLAGS_SYSTEM_MANAGER) flag.
Other components in the system should monitor for the [CONTROL_STATUS](#CONTROL_STATUS) message with this flag, and set their controlling GCS(s) to match its published system id(s).
A GCS that wants to control the system should also monitor for the same message and flag, and address the [MAV_CMD_REQUEST_OPERATOR_CONTROL](#MAV_CMD_REQUEST_OPERATOR_CONTROL) to its component id.
Note that integrators are required to ensure that there is only one system manager component in the system (i.e. one component emitting the message with [GCS_CONTROL_STATUS_FLAGS_SYSTEM_MANAGER](#GCS_CONTROL_STATUS_FLAGS_SYSTEM_MANAGER) set).

The [MAV_CMD_REQUEST_OPERATOR_CONTROL](#MAV_CMD_REQUEST_OPERATOR_CONTROL) command is sent by a GCS to the system manager component to request or release control of a system, specifying whether subsequent takeover requests from another GCS are automatically granted, or require permission.
The command may request control for a single GCS system ID or a range of GCS system IDs: the sender of the command must have a system id that is in the requested range.

The system manager component should grant control to the requested GCS(s) if the system does not require takeover permission (or is uncontrolled) and ACK the request with [MAV_RESULT_ACCEPTED](common.md#MAV_RESULT_ACCEPTED).
The system manager component should then stream [CONTROL_STATUS](#CONTROL_STATUS) indicating its controlling system(s): all other components in the system (with the same system id) should monitor this message and set their own controlling GCS(s) to match that of the system manager component.

If the system manager component cannot grant control because takeover requires permission, the request should be rejected with [MAV_RESULT_FAILED](common.md#MAV_RESULT_FAILED).
The system manager component should then send this same command to the owning GCS with the lowest system ID that has a heartbeat, in order to notify of the request.
That owning GCS must ACK with [MAV_RESULT_ACCEPTED](common.md#MAV_RESULT_ACCEPTED), and may choose to release control of the vehicle, or re-request control with the takeover bit set to allow permission.
In case it choses to re-request control with takeover bit set to allow permission, the requester GCS will only have 10 seconds to get control, otherwise owning GCS will re-request control with takeover bit set to disallow permission, and requester GCS will need repeat the request if still interested in getting control.
Note that the pilots of both GCS should coordinate safe handover offline.

While any owning GCS are connected the system should consider itself connected to a GCS, and still owned by all GCS (even those that are not connected).
If all owning GCS are disconnected the vehicle should GCS loss failsafe, and broadcast a [CONTROL_STATUS](#CONTROL_STATUS) indicating that it has no owner(s).
In simultaneous-owner scenarios this allows an owner to disconnect and reconnect without the vehicle failsafing, provided at least one owner is connected.

Note that in most systems the only controlled component will be the "system manager component", and that will be the autopilot (although it could be a companion computer).
However separate GCS control of a particular component is also permitted, if supported by the component.
In this case the GCS will address [MAV_CMD_REQUEST_OPERATOR_CONTROL](#MAV_CMD_REQUEST_OPERATOR_CONTROL) to the specific component it wants to control.
The component will then stream [CONTROL_STATUS](#CONTROL_STATUS) for its controlling GCS (it must not set [GCS_CONTROL_STATUS_FLAGS_SYSTEM_MANAGER](#GCS_CONTROL_STATUS_FLAGS_SYSTEM_MANAGER)).
The component should fall back to the system GCS (if any) when it is not directly controlled, and may stop emitting [CONTROL_STATUS](#CONTROL_STATUS).
The flow is otherwise the same as for requesting control over the whole system.

Param (Label) | Description | Values | Units
--- | --- | --- | ---
1 (Action) | 0: Release control, 1: Request control. |   |   
2 (Allow takeover) | Enable automatic granting of ownership on request (by default reject request and notify current owner). 0: Ask current owner and reject request, 1: Allow automatic takeover. |   |   
3 (Request timeout) | Timeout in seconds before a request to a GCS to allow takeover is assumed to be rejected. This is used to display the timeout graphically on requester and GCS in control. | min: 3 max: 60 | s 
4 (GCS Sysid) | System ID of GCS requesting control. For a range of GCS in control, this the minimum id (and the sender system ID may be anywhere in the range). |   |   
5 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   |   
6 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   |   
7 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   |   


### MAV_CMD_ESTIMATOR_SENSOR_ENABLE (43006) — [WIP] <span class="VPBadge info" title="Can be sent as a command (COMMAND_INT/COMMAND_LONG)">Command</span> {#MAV_CMD_ESTIMATOR_SENSOR_ENABLE}

<span class="warning">**WORK IN PROGRESS**: Do not use in stable production environments (it may change).</span>

Enable or disable a specific estimator sensor fusion sources at runtime.

This allows a GCS or companion computer to dynamically control which sensors the estimator fuses without changing parameters.
Multiple commands can be stacked together and the final changes applied atomically through the usage of [ESTIMATOR_SENSOR_FUSION_ACTION](#ESTIMATOR_SENSOR_FUSION_ACTION).

Param (Label) | Description | Values
--- | --- | ---
1 (Source) | Sensor fusion source type. | [ESTIMATOR_SENSOR_FUSION_SOURCE](#ESTIMATOR_SENSOR_FUSION_SOURCE) 
2 (Instance mask) | Mask to select which sensor instances to control. | min: 0 max: 255 inc: 1 
3 (Enable mask) | Mask to enable or disable the selected sensor instances | min: 0 max: 255 inc: 1 
4 (Estimator Instance) | Estimator instance (0-based, for systems with multiple estimators). | min: 0 inc: 1 
5 (Action) | Action to perform. | [ESTIMATOR_SENSOR_FUSION_ACTION](#ESTIMATOR_SENSOR_FUSION_ACTION) 
6 | Reserved. Default: INT32_MAX ([COMMAND_INT](common.md#COMMAND_INT)/[MISSION_ITEM_INT](common.md#MISSION_ITEM_INT)) or NaN ([COMMAND_LONG](common.md#COMMAND_LONG)). Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   
7 | Reserved. Default: NaN. Note: Implementations that currently accept 0 as the sentinel values are planning to migrate (check their documentation on the state). |   


