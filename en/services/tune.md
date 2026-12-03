# Tune Protocol (Buzzer)

The tune protocol allows a GCS or companion computer to play a tune on a vehicle's buzzer/tone generator.

A tune is a text string in a format based on the Microsoft QBasic 1.1 `PLAY` statement, described in [MAVLink QBasic 1.1 PLAY Format](#mavlink_qbasic_play) below.

## Message/Enum Summary

| Message                                                                              | Description                                                                                                                     |
| ------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------- |
| <a id="PLAY_TUNE_V2"></a>[PLAY_TUNE_V2](../messages/common.md#PLAY_TUNE_V2)          | Play a tune. Specifies the tune format and a tune string of up to 247 characters.                                               |
| <a id="SUPPORTED_TUNES"></a>[SUPPORTED_TUNES](../messages/common.md#SUPPORTED_TUNES) | Bitmask of the tune formats supported by the vehicle (requested using `MAV_CMD_REQUEST_MESSAGE`).                               |
| <a id="PLAY_TUNE"></a>[PLAY_TUNE](../messages/common.md#PLAY_TUNE)                   | Play a tune (superseded). Format undefined ([MAVLink QBasic 1.1 PLAY](#mavlink_qbasic_play) supported in recent flight stacks). |

| Enum                                                                     | Description   |
| ------------------------------------------------------------------------ | ------------- |
| <a id="TUNE_FORMAT"></a>[TUNE_FORMAT](../messages/common.md#TUNE_FORMAT) | Tune formats. |

## MAVLink QBasic 1.1 PLAY Format {#mavlink_qbasic_play}

Tunes follow the syntax of the Microsoft GWBasic/QBasic `PLAY` statement, with some exceptions and extensions.
This is broadly equivalent to the [MML](https://en.wikipedia.org/wiki/Music_Macro_Language) syntax used in BASIC `PLAY` implementations.

Commands are case-insensitive.
Whitespace is ignored.
Commands are executed in the order they appear in the string, and any command that changes a property applies to the notes that follow it.

| Command  | Description                                                                                                                                                                                                                                                                                                           |
| -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `A`-`G`  | Play the note in the current octave. A following `+` or `#` raises it by a semitone (sharp), and `-` lowers it by a semitone (flat). A following number sets the length of this note only, using the same values as `L`. For example, `L4 CDE F8G8 AB` plays F and G as eighth notes and the others as quarter notes. |
| `Ln`     | Sets the default note length. `n` is the note type, not a duration: `L1` whole note, `L2` half note, `L4` quarter note, and so on (`L8`, `L16`, `L32`, `L64`). Use `L3`, `L6`, `L12`... for triplets, and `L5`, `L10`, `L20`... for quintets. Default `L4`.                                                           |
| `On`     | Sets the current octave. Valid values are 0 to 6. An octave begins with C and ends with B (so `C-` is equivalent to B in the octave below). Default `O4`.                                                                                                                                                             |
| `<`, `>` | Moves the current octave down or up by one.                                                                                                                                                                                                                                                                           |
| `Nn`     | Plays note `n` in the seven-octave range. Valid values are 0 to 84 (`N0` is a pause). Cannot be used with sharp, flat or the length shorthand.                                                                                                                                                                        |
| `MN`     | Music Normal: notes play for 7/8 of the length set by `L`. Default.                                                                                                                                                                                                                                                   |
| `ML`     | Music Legato: notes play for the full length set by `L`.                                                                                                                                                                                                                                                              |
| `MS`     | Music Staccato: notes play for 3/4 of the length set by `L`.                                                                                                                                                                                                                                                          |
| `MF`     | Play the tune once and then stop. Default.                                                                                                                                                                                                                                                                            |
| `MB`     | Repeat the tune when it ends.                                                                                                                                                                                                                                                                                         |
| `Pn`     | Pause (silence) for note length `n` (values as for `L`).                                                                                                                                                                                                                                                              |
| `Rn`     | Same as `P`.                                                                                                                                                                                                                                                                                                          |
| `Tn`     | Sets the tempo, in quarter notes (`L4`) per minute. Valid values are 32 to 255. Default `T120`.                                                                                                                                                                                                                       |
| `Vn`     | Sets the volume of the notes that follow. The range is implementation-specific, and an implementation may ignore it.                                                                                                                                                                                                  |
| `.`      | After a note or pause, extends its duration by half (a "dotted" note). For example, `L4 C#.` plays C sharp as a dotted quarter note.                                                                                                                                                                                  |

Differences from QBasic 1.1 `PLAY`:

- `MF`/`MB` play the tune once/repeatedly (in QBasic they play it in the foreground/background).
- `R` (alias for `P`) and `V` (volume) are added.
- `X` (execute a substring) and `=variable;` arguments are not supported.

## Implementations

PX4 (from v1.18) and ArduPilot both support [MAVLink QBasic 1.1 PLAY](#mavlink_qbasic_play).

- PX4 supports this in both [PLAY_TUNE_V2](#PLAY_TUNE_V2) and [PLAY_TUNE](#PLAY_TUNE).
- ArduPilot handles [PLAY_TUNE](#PLAY_TUNE) only and truncates the tune at 99 characters.
- Neither emits [SUPPORTED_TUNES](#SUPPORTED_TUNES), so a GCS cannot query the supported formats.

See below for detail.

### PX4

PX4 handles [PLAY_TUNE_V2](#PLAY_TUNE_V2) with format `TUNE_FORMAT_QBASIC1_1` (other formats are rejected), and [PLAY_TUNE](#PLAY_TUNE).
It does not emit [SUPPORTED_TUNES](#SUPPORTED_TUNES).

PX4 v1.18 and later support the tune format above, but ignore the volume (`V`).
Earlier versions do not support `R` or `V`.

Source code:

- [src/lib/tunes/tunes.cpp](https://github.com/PX4/PX4-Autopilot/blob/c35fe59271bfc1e0114318fcfd855b93358bd21b/src/lib/tunes/tunes.cpp) (parser)
- [src/lib/tunes/tune_definition.desc](https://github.com/PX4/PX4-Autopilot/blob/c35fe59271bfc1e0114318fcfd855b93358bd21b/src/lib/tunes/tune_definition.desc) (format description)
- [MavlinkReceiver::handle_message_play_tune_v2()](https://github.com/PX4/PX4-Autopilot/blob/c35fe59271bfc1e0114318fcfd855b93358bd21b/src/modules/mavlink/mavlink_receiver.cpp#L2279-L2299)
- [PX4-Autopilot#26224](https://github.com/PX4/PX4-Autopilot/pull/26224): adds `R` and `V`.

### ArduPilot

ArduPilot handles [PLAY_TUNE](#PLAY_TUNE) only: `tune` and `tune2` are concatenated and truncated to 99 characters.
It does not handle [PLAY_TUNE_V2](#PLAY_TUNE_V2) or emit [SUPPORTED_TUNES](#SUPPORTED_TUNES).

ArduPilot supports the tune format above, including volume (`V`, 0 to 255, default 255).

Source code:

- [libraries/AP_Notify/MMLPlayer.cpp](https://github.com/ArduPilot/ardupilot/blob/3e1903bf0ca36b4516f4390a232c73e05c03243b/libraries/AP_Notify/MMLPlayer.cpp) (parser)
- [AP_Notify::handle_play_tune()](https://github.com/ArduPilot/ardupilot/blob/3e1903bf0ca36b4516f4390a232c73e05c03243b/libraries/AP_Notify/ToneAlarm.cpp#L450-L471)

### MAVProxy

MAVProxy's `play_tune` command sends the MAVLink `PLAY_TUNE` message to the autopilot.

### MAVSDK

The MAVSDK [Tune plugin](https://github.com/mavlink/MAVSDK/blob/main/cpp/src/mavsdk/plugins/tune/tune_impl.cpp) sends [PLAY_TUNE_V2](#PLAY_TUNE_V2) with format `TUNE_FORMAT_QBASIC1_1`.
