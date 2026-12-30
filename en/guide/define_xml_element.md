# How to Define MAVLink Messages & Enums

MAVLink enums, messages, commands, and other elements are [defined within XML files](../messages/index.md) and then converted to libraries for [supported programming languages](../index.md#supported_languages) using a _code generator_.

This topic provides practical guidance for defining and extending MAVLink XML elements, including conventions and best-practice.

::: info
For detailed information about the file format see [MAVLink XML Schema](../guide/xml_schema.md) (you can also inspect [common.xml](https://github.com/mavlink/mavlink/tree/master/message_definitions/v1.0/common.xml) and other dialect files).
:::

::: tip
Before submitting a pull request for a change to a [dialect xml file](../messages/index.md), you should first [regenerate the dialect library](../getting_started/generate_libraries.md) _with validation enabled_, and then run the [./scripts/format_xml.sh](https://github.com/mavlink/mavlink/blob/master/scripts/format_xml.sh) script.
:::

## Messages vs Commands

There are two ways to send information between MAVLink systems (including commands, information and acknowledgments):

- [Messages](#messages) are encoded using `message` elements. The message structure/fields and handling are largely unconstrained (i.e. up to the creator).
- [MAVLink Commands](#mavlink_commands) are defined as entries in the [MAV_CMD](../messages/common.md#mav_commands) enum, and encoded into real messages that are sent using the [Mission Protocol](../services/mission.md) or [Command Protocol](../services/command.md).
  Their structure is defined (they have 7 `float` parameters _or_ 5 `float` and 2 `int32_t` parameters) and handling/responses depend on the protocol used to send them.

The guidance below provides some suggestions on when one or the other might be more appropriate.

Consider using a proper message if:

- The required information does not fit into a command (i.e. it can't fit into the 7 available numeric fields).
- The message is part of another protocol.
- The message must be broadcast or streamed (i.e. no ACK required)

Consider using a command if:

- The message should be executed as part of a mission.
- There is an existing mission command that you wish to use outside of missions.
  Depending on the autopilot you may be able to handle the message using the same code for both modes.
- You're working with MAVLink 1 and there is no free id for the new message
  (MAVLink 1 has a much larger free pool of ids for MAVLink commands than for message ids).
- It is important that your command message is not missed, so an ACK/NACK is required.
  Using the existing protocol acknowledgments may be faster/easier than defining another message for acknowledgments.

Otherwise either method may freely be used.

## Where are the MAVLink XML Files Located?

The "official" project XML files are stored in the Github repo [mavlink/mavlink](https://github.com/mavlink/mavlink/) under [/message_definitions/v1.0/](https://github.com/mavlink/mavlink/tree/master/message_definitions/v1.0/).

MAVLink systems typically fork and maintain a copy of this repo (e.g. [ArduPilot/mavlink](https://github.com/ArduPilot/mavlink)). The downstream repo should pull **common.xml** changes (see next section) down from the main repo and push dialect-specific changes back to it.

::: tip
The official repo is forked and/or cloned into your environment when you [Install MAVLink](../getting_started/installation.md).
:::

::: info
A project/dialect doesn't _have to_ push changes back to MAVLink.
However this makes sense if you want to publish your messages more widely, and potentially get them moved into the **common.xml** message set.
:::

## Where Should MAVLink Elements be Created?

The enums and messages that are generally useful for many flight stacks and ground stations are stored in a file named [common.xml](../messages/common.md), which is managed by the MAVLink project.
The MAVLink elements supported by a particular autopilot system or protocol are referred to as _dialects_.
The _dialects_ are stored in separate XML files, which typically `include` (import) **common.xml** and define just the elements needed for system-specific functionality.

::: info
When a MAVLink library is generated from a dialect file, code is created for all messages in both the dialect and any included files (e.g. **common.xml**), and entries for a particular enum are merged.
The generator reports errors if there are name or id clashes between imported messages or enum entries.
:::

Where you define an element depends on whether it is common or a dialect, and whether the project is public or private.

**Elements that are potentially useful for multiple ground stations and autopilots**

- Add these elements to **common.xml** ([mavlink/message_definitions/v1.0/common.xml](https://github.com/mavlink/mavlink/tree/master/message_definitions/v1.0/common.xml)) in the Github **mavlink/mavlink** repo.
- Raise a PR with your suggested changes and discuss with the MAVLink project through that mechanism.

**Elements specific to a particular MAVLink dialect**

- Add these elements to the dialect file in the owning system's fork of the repo.
- Raise a PR with your suggested changes and discuss with the dialect project through that mechanism.
- The dialect project should then (ideally) push the changes back to _mavlink/mavlink_.

**Elements for a private project**

- If your enums/messages won't ever sync back to the MAVLink project then define them wherever you like!

## Creating a Dialect File

To create a new dialect file:

1. Fork [mavlink/mavlink](https://github.com/mavlink/mavlink/) for your system and clone to your system
1. Create a dialect file named after your MAVLink system (e.g. flight stack) in **message_definitions/v1.0/**
1. Copy the following text into the new file.

   ```xml
   <?xml version="1.0"?>
   <mavlink>

       <include>common.xml</include>
       <!-- <version>9</version> -->
       <dialect>8</dialect>

       <enums>
           <!-- Enums are defined here (optional) -->
       </enums>

       <messages>
           <!-- Messages are defined here (optional) -->
       </messages>

   </mavlink>
   ```

   The template assumes that your dialect:
   - imports **common.xml** (`<include>common.xml</include>`)
   - takes its version from **common.xml** (which is why the `version` tags are commented out).

1. Update the `include`(s):
   - if the dialect is not based on **common.xml** remove the existing `include` line
   - Add additional `<include> </include>` elements to import additional files/dialects.

     ::: info
     Includes in nested files are ignored.
     :::

1. Update the `version`:
   - Most dialects should leave the version commented out (i.e. all dialects that include **common.xml**).
   - Dialects that are _not_ based on **common.xml** can uncomment the `<version>6</version>` line and use whatever version is desired.

     ::: info
     The `version` specified in the top level file is used by default, if present.
     If it is not present in the file, then a `version` from an included file is used.
     :::

1. Update the `<dialect>8</dialect>` line to replace `8` with the next-largest unused dialect number (based on the other files in the folder).
1. Optionally remove the `enums` or `messages` sections if you don't plan on declaring any elements of these types.
1. Add enums or messages as described in the following sections.
1. Save the file, and create a PR to push it back to the **mavlink/mavlink** project repo.

## Messages {#messages}

[Messages](../guide/xml_schema.md#messages) are used to send data between MAVLink systems (including commands, information and acknowledgments).

Every message has mandatory `id`, `name`, and `description` attributes, and at least one `field`.
[Serialised packets](../guide/serialization.md#packet_format) include the `id` in the [message id](../guide/serialization.md#v1_msgid) section and an encoded form of the message data within the [payload](../guide/serialization.md#v1_payload) section.
The `name` is typically used by generators to name methods for encoding and decoding the specific message type.
When a message is received the MAVLink library extracts the message id to determine the specific message, and uses that to find the appropriately named method for decoding the payload.

A typical message ([SAFETY_SET_ALLOWED_AREA](../messages/common.md#SAFETY_SET_ALLOWED_AREA)) is shown below:

```xml
    <message id="54" name="SAFETY_SET_ALLOWED_AREA">
      <description>Set a safety zone (volume), which is defined by two corners of a cube. This message can be used to tell the MAV which setpoints/waypoints to accept and which to reject. Safety areas are often enforced by national or competition regulations.</description>
      <field type="uint8_t" name="target_system">System ID</field>
      <field type="uint8_t" name="target_component">Component ID</field>
      <field type="uint8_t" name="frame" enum="MAV_FRAME">Coordinate frame. Can be either global, GPS, right-handed with Z axis up or local, right handed, Z axis down.</field>
      <field type="float" name="p1x" units="m">x position 1 / Latitude 1</field>
      <field type="float" name="p1y" units="m">y position 1 / Longitude 1</field>
      <field type="float" name="p1z" units="m">z position 1 / Altitude 1</field>
      <field type="float" name="p2x" units="m">x position 2 / Latitude 2</field>
      <field type="float" name="p2y" units="m">y position 2 / Longitude 2</field>
      <field type="float" name="p2z" units="m">z position 2 / Altitude 2</field>
    </message>
```

### Creating a Message

Messages must be declared between the `<messages></messages>` tags in either **common.xml** or _dialect_ files.
Each message is defined using `<message id="" name="LIBRARY_UNIQUE_NAME"> ... </message>` tags (with unique `id` and `name` attributes).

::: tip
The only difference between messages defined in **common.xml** or _dialect_ files is they they must use different `id` ranges in order to ensure that the `ids` are unique. See [Message Id Ranges](#message_id_ranges) for more information.
:::

The main rules for messages are:

- Messages **must** include the mandatory `id` and `name`
  - These must be unique across the generated library.
  - See [Message Id Ranges](#message_id_ranges) below for more information.
- Messages _should_ (very highly recommended) include a `description`. <!-- update if this becomes mandatory -->
- [Point to point messages](../about/overview.md#point-to-point-mode) _must_ include a `field` for `target_system` (exactly as shown above).
- [Point to point messages](../about/overview.md#point-to-point-mode) that are relevant to components _must_ include a `field` for `target_component`(exactly as shown above).
- The total payload size (for all fields) must not exceed 255 bytes.
- All other fields are optional.
- There must be at least one field and no more than 64 fields.
- The `<wip/>` tag may be added to messages that are still being tested.
- Fields:
  - must have unique `name`s within a message.
  - _should_ have a description.
  - _should_ use the `units` attribute rather than including units in the description.
    Each field should only have **one** or no units.
  - _should_ use the `enum` attribute where possible results are finite/well understood.
  - _should_ have a description that leaves only one way to fill the field in (see [Field Descriptions](#field_descriptions)).

::: warning
You cannot rely on generators to fully test for compliance with the above rules.
The _mavgen_ code generator tests for duplicate message ids, duplicate field names, messages with no fields, and messages with more than 64 fields.
It does not check for other issues (e.g. duplicate names, or over-size payloads).
Other generators may provide better validation
:::

#### Field Descriptions {#field_descriptions}

A field description that can be read more than one way will be implemented more than one way, and once implementations disagree the field cannot be fixed (see [Changing a Field's Meaning](#changing_field_meaning)).
In particular, state:

- **Angles:** the range (for example 0 to 360, or -180 to 180), also given in the `minValue` and `maxValue` attributes, and the reference direction (for example clockwise from true north).
  For a direction of motion, say whether it is the vehicle's heading (where it points) or its course (where it travels).
- **Errors and differences:** what is subtracted from what (for example "setpoint minus current value"), or which sign means what in words (for example "positive when the vehicle is below the target altitude").
- **Lateral offsets:** which side is positive (for example "positive when the vehicle is to the right of the track, looking along the direction of travel").
- **Speeds:** which speed is meant (equivalent airspeed, true airspeed, groundspeed or speed through water), or add a field giving its type, and the sign when the vehicle reverses.
- **Setpoints:** whether the value is the final target or an intermediate (for example rate-limited) setpoint.
- **Altitudes:** the reference (for example above mean sea level, above home, or above terrain).
- **Values that may not be available:** what to send when the value is unknown or not applicable, using the [invalid](../guide/xml_schema.md#field) attribute.

#### Message Id Ranges {#message_id_ranges}

All messages within a particular generated library must have a unique ID - this is important because the `id` is used to determine the format of the message payload (i.e. what generated method can decode the message).

For MAVLink 2, each dialect is allocated a specific range from which an id can be selected.
This ensures that any dialect can include any other dialect (or common.xml) without clashes.
It also means that messages can move from a dialect to common.xml without any code needing to change.

When creating a new message you should select the next unused id for your dialect (after the last one defined in your target dialect file).

Allocated ranges are listed below (a more complete list is provided in the comments in [all.xml](https://github.com/mavlink/mavlink/blob/master/message_definitions/v1.0/all.xml)):

| Dialect           | Range         |
| ----------------- | ------------- |
| Common.xml        | 300 - 10000   |
| uAvionix.xml      | 10001 - 10049 |
| loweheiser.xml    | 10150 - 10199 |
| ArduPilotMega.xml | 11000 - 11999 |
| icarous.xml       | 42000 - 42999 |

::: tip
If you are creating a new public dialect, [create an issue](https://github.com/mavlink/mavlink/issues/new) to request your own message id range. For private dialects, you can use whatever range you like.
:::

You should not create messages with ids in the "MAVLink 1" range (MAVLink v1 only has 8 bit message IDs, and hence can only support messages with ids 0 - 255).

<!-- Note, historically ids 150 to 230 were reserved for dialects. People should not be creating messages in this range, so I'm not going to explain that-->

### Modifying a Message

Changing the name or id of a message will make it incompatible with older versions of the generated library.

Adding or removing a field, or changing the name or type of a field, will make a message incompatible with older versions of the generated library (the generated message decoding method is hard coded with the field number, [order](../guide/serialization.md#crc_extra), type and position at build time - if these change, decoding will fail).

::: tip
[Message Extensions](#message_extensions) (see below) allow you to add new fields to a MAVLink 2 message without breaking compatibility for a receiver that has not been updated. Note that you can only add messages, not modify or delete them using this mechanism.
:::

If a message needs to be changed in these ways then there are several options:

- A new message can be created with the desired behaviour.
  At some point the old message may be marked as [deprecated](../guide/xml_schema.md#deprecated).
- The message can be updated, and the dialect version number iterated.

For either case, all users of the message will need to be updated with new client libraries.

For a message in **common.xml** either change requires the agreement of major stakeholders

- Create a PR and discuss in the MAVLink developer meeting.

  ::: tip
  Before proposing changes to **common.xml** check the codebase of major stakeholders to confirm impact.
  :::

It is possible to change the message and field descriptions without breaking binary compatibility.
Care should still be taken to ensure that any changes that alter the way that the field is interpreted are agreed by stakeholders, and handled with proper version control.

Messages are very rarely deleted, as this may break compatibility with legacy MAVLink 1 hardware that is unlikely to be updated to more recent versions.

#### Changing a Field's Meaning {#changing_field_meaning}

Changing a field's description does not change the wire format, so neither the generators nor the API-break checks will detect it.
It can still break compatibility: if the change alters what the field means (its units, sign, frame, range, or what it measures), existing senders and receivers will disagree about its value, and a receiver has no way to tell which meaning a sender uses.

A description may be clarified to match what all existing senders already do.
Before proposing a clarification, check what each major implementation actually puts in the field (for each vehicle type, and each mode where it differs), and what receivers do with it.

If the meaning needs to change, add a new field (as a [message extension](#message_extensions)) or a new message instead, and keep the old field as a [legacy field](#legacy_fields).

#### Legacy Fields {#legacy_fields}

A field whose meaning varies between senders cannot be fixed in place.
Nor can it be fixed by adding a flag that tells receivers the field now has the documented meaning: receivers that predate the flag ignore it and keep using the field, so a sender that changed the field would break them.

Instead:

- Leave the old field's meaning unchanged, so that existing senders and receivers keep working.
- Add a new field with the intended definition, and a way to tell when it is valid (see [Designing Extension Fields](#designing_extension_fields)).
- Update the old field's description to say what senders actually put in it, that it is kept for receivers that predate the new field, and that receivers should use the new field instead whenever the new field is valid.

For example, one autopilot sends `NAV_CONTROLLER_OUTPUT.aspd_error` in cm/s rather than m/s, and cannot change this without breaking existing ground stations ([ArduPilot/ardupilot#335](https://github.com/ArduPilot/ardupilot/issues/335)).
[mavlink/mavlink#2642](https://github.com/mavlink/mavlink/pull/2642) therefore adds a `speed_error` field, and marks `aspd_error` as legacy:

```xml
<field type="float" name="aspd_error">Current airspeed error: senders differ in units (m/s or cm/s), sign and speed type. Kept for receivers that predate speed_error. If NAV_CONTROLLER_SETPOINT_FLAGS_SPEED_VALID is set, receivers should ignore this field and use speed_error.</field>
```

### Message Extensions (MAVLink 2) {#message_extensions}

MAVLink 2 defines _extension fields_, which can be added to an existing message without breaking binary compatibility for receivers that have not been updated.

<!-- add note here WHY you would use this:  -->

Any field that is defined after the `<extensions>` tag in a message is an extension field.
For example, the `OPTICAL_FLOW` has `flow_rate_x` and `flow_rate_y` fields that will only be send in MAVLink 2:

```xml
    <message id="100" name="OPTICAL_FLOW">
      <description>Optical flow from a flow sensor (e.g. optical mouse sensor)</description>
      <field type="uint64_t" name="time_usec" units="us">Timestamp (UNIX Epoch time or time since system boot). The receiving end can infer timestamp format (since 1.1.1970 or since system boot) by checking for the magnitude of the number.</field>
      <field type="uint8_t" name="sensor_id">Sensor ID</field>
      <field type="int16_t" name="flow_x" units="dpix">Flow in x-sensor direction</field>
      <field type="int16_t" name="flow_y" units="dpix">Flow in y-sensor direction</field>
      <field type="float" name="flow_comp_m_x" units="m/s">Flow in x-sensor direction, angular-speed compensated</field>
      <field type="float" name="flow_comp_m_y" units="m/s">Flow in y-sensor direction, angular-speed compensated</field>
      <field type="uint8_t" name="quality">Optical flow quality / confidence. 0: bad, 255: maximum quality</field>
      <field type="float" name="ground_distance" units="m">Ground distance. Positive value: distance known. Negative value: Unknown distance</field>
      <extensions/>
      <field type="float" name="flow_rate_x" units="rad/s">Flow rate about X axis</field>
      <field type="float" name="flow_rate_y" units="rad/s">Flow rate about Y axis</field>
    </message>
```

The rules for extensions messages are:

- Extension fields can be added messages with any id, including those in the MAVLink 1 message id range.
- Extension fields are not sent when a message is encoded using the _MAVLink 1_ protocol.
- If received by an implementation that doesn't have the extensions fields then the fields will not be seen.
- If sent by an implementation that doesn't have the extensions fields then the recipient will see zero values for the extensions fields.
- Extension fields are [not reordered](../guide/serialization.md#field_reordering) or included in the [CRC_EXTRA](../guide/serialization.md#crc_extra) when messages are serialized.
- New extension fields must be added to the end of the message definition (for extension fields the serialization order is defined by XML definition order).

Otherwise the rules are the same; once added you cannot modify or remove fields.
You can however continue to add new fields to the end of the message as long as you do not exceed the maximum field number or payload size limits.

#### Designing Extension Fields {#designing_extension_fields}

A receiver sees zero in every extension field from a sender that predates the extension, so it needs a way to tell "not provided" from a real value of zero:

- An [invalid value](../guide/xml_schema.md#field) other than zero (for example `NaN`) does not work on its own, because an older sender's zero looks like a valid value.
- Instead, either define zero as the "not provided" value, or add a flags field in which a set bit marks a field as valid (so that an older sender's zero flags mean "nothing valid").

A receiver also cannot tell an older sender from a newer one that currently has nothing valid.
If the difference matters (for example, to decide whether to fall back to a [legacy field](#legacy_fields)), a receiver can treat a sender as up to date once it has sent any non-zero flags.

<!-- A FEW NOTES

common.xml
- MAVLink 1: 0-93, 100-149, 230-235,241, 254
- MAVLink 2 - 256-270, 299-300, 310, 311, 320-324, 330-333
APM
- MAVLink 1: 150 - 219, 226
- MAVLink 2: ardupilot specific mavlink2 messages starting at 11000 - 11000->11032 (not filled)
uAvionix.xml
- MAVLink 2: 10001
icarous.xml
- MAVLink 2: 42000
ASLUAV
-MAVLink 1:  78, 79, 201-212
MatrixPilot
- MAVLink 1: 150-158, 170-188

Open questions:
- What other rules/guidance can we give. Some ideas:
  - GCS find it easier to index /parse arrays, so consider using arrays for fields that represent sequential items - e.g. port values.
  - Future proof - don't assume that values will be static forever.
  - ?

-->

## Enums {#enums}

[Enums](../guide/xml_schema.md#enum) are used to define named values that may be used as options in messages - for example to represent errors, states, or modes.

Every enum has mandatory `name` attribute and may contain a number of `entry` elements (with enum-unique names) for the supported values.
The _same_ `enum` may be declared in **common.xml** and multiple dialects.
The generated library will merge the entry values, and should report an error if there are any duplicate names.

A typical enum ([LANDING_TARGET_TYPE](../messages/common.md#LANDING_TARGET_TYPE)) is shown below:

```xml
<enum name="LANDING_TARGET_TYPE">
    <description>Type of landing target</description>
    <entry value="0" name="LANDING_TARGET_TYPE_LIGHT_BEACON">
        <description>Landing target signaled by light beacon (ex: IR-LOCK)</description>
    </entry>
    <entry value="1" name="LANDING_TARGET_TYPE_RADIO_BEACON">
        <description>Landing target signaled by radio beacon (ex: ILS, NDB)</description>
    </entry>
    <entry value="2" name="LANDING_TARGET_TYPE_VISION_FIDUCIAL">
        <description>Landing target represented by a fiducial marker (ex: ARTag)</description>
    </entry>
    <entry value="3" name="LANDING_TARGET_TYPE_VISION_OTHER">
        <description>Landing target represented by a pre-defined visual shape/feature (ex: X-marker, H-marker, square)</description>
    </entry>
```

### Creating an Enum

Enums must be declared between the `<enums></enums>` tags in **common.xml** and/or _dialect_ files.
Each enum is defined using `<enum name="SOME_NAME"> ... </enum>` tags (with a `name` attribute).

::: tip
There is no difference between enums defined in **common.xml** or _dialect_ files (other than management of the namespace).
:::

The main rules for enums are:

- Enums **must** include the mandatory `name` attribute.
  - Entries are merged for all enums that share the same `name`.
- Enums _should_ (very highly recommended) include a `description`. <!-- update if this becomes mandatory -->
  If enums are merged, only one description will be used (usually the first that is encountered).
- Enums _may_ be marked as deprecated.
- Enums _must_ have at least one enum entry.
- Enums that define bitmasks (values that increase by a power of 2) should be marked with the attribute `bitmask="true"`.
  This allows users to render a checkbox UI for things that can be represented as flags.
- Entries:
  - _must_ have a `name` attribute.
    - The `name` must be unique across all entries in the enum.
    - By _convention_, the `name` should be prefixed with the enum name (e.g. enum `LANDING_TARGET_TYPE` has entry `LANDING_TARGET_TYPE_LIGHT_BEACON`).
  - _should_ have a `value` attribute, and if assigned this must be unique within the (merged) enum.
    Missing values will automatically be sequentially assigned (starting from 1, if the first value is not assigned).

    ::: tip
    We recommend you assign values because then new entries can be added within the range without breaking compatibility.
    :::

  - _should_ (very highly recommended) include a `description` element.
  - _may_ be marked as deprecated.

::: warning
You cannot rely on specific generators to fully test for compliance with the above rules.
_mavgen_ tests for duplicate names in enums, duplicate names for (merged) enum entries, duplicate values for enum entries.
:::

### Modifying an Enum

Changing the name or removing an enum _will_ make any messages that use the enum incompatible with older versions of the generated library.
Similarly, changing an enum entry `name` or `value`, or removing an enum entry, _will_ make messages that use the enum incompatible with older versions of the generated library.

Care must be taken when adding a new enum entry/value as this _may_ make the generated library incompatible:

- Autogenerated entry values may change
- Client code may not handle new values.

If an enum needs to be changed then there are several options:

- A new enum can be created with the desired entries.
  At some point the old enum may be marked as [deprecated](../guide/xml_schema.md#deprecated).
- The enum can be updated, and the dialect version number iterated.

For either case, all users of the enum will need to be updated with new generated libraries.

::: tip
Before proposing changes to **common.xml** check the codebase of major stakeholders to confirm impact.
:::

For an enum in **common.xml** either change requires the agreement of major stakeholders

- Create a PR and discuss in the MAVLink developer meeting.

It is possible to change enum/enum entry descriptions without breaking binary compatibility.
Care should still be taken to ensure that any changes that alter the way that they are interpreted are agreed by stakeholders, and handled with proper version control.

Enums are very rarely deleted, as this may break compatibility with legacy MAVLink 1 hardware that is unlikely to be updated to more recent versions.

## Commands {#mavlink_commands}

MAVLink commands are defined as entries in the [MAV_CMD](../messages/common.md#mav_commands) enum.
They are used to define operations used in autonomous missions (see [Mission Protocol](../services/mission.md)) or to send commands in any mode (see [Command Protocol](../services/command.md)).

::: tip
The schema for commands is documented [here](../guide/xml_schema.md#MAV_CMD).
:::

A typical mission command is ([MAV_CMD_NAV_WAYPOINT](../messages/common.md#MAV_CMD_NAV_WAYPOINT)) is shown below:

```xml
    <enum name="MAV_CMD">
      <description>Commands to be executed by the MAV. They can be executed on user request, or as part of a mission script. If the action is used in a mission, the parameter mapping to the waypoint/mission message is as follows: Param 1, Param 2, Param 3, Param 4, X: Param 5, Y:Param 6, Z:Param 7. This command list is similar what ARINC 424 is for commercial aircraft: A data format how to interpret waypoint/mission data.</description>
      <entry value="16" name="MAV_CMD_NAV_WAYPOINT">
        <description>Navigate to waypoint.</description>
        <param index="1">Hold time in decimal seconds. (ignored by fixed wing, time to stay at waypoint for rotary wing)</param>
        <param index="2">Acceptance radius in meters (if the sphere with this radius is hit, the waypoint counts as reached)</param>
        <param index="3">0 to pass through the WP, if &gt; 0 radius in meters to pass by WP. Positive value for clockwise orbit, negative value for counter-clockwise orbit. Allows trajectory control.</param>
        <param index="4">Desired yaw angle at waypoint (rotary wing). NaN for unchanged.</param>
        <param index="5">Latitude</param>
        <param index="6">Longitude</param>
        <param index="7">Altitude</param>
      </entry>
      ...
    </enum>
```

The rules for MAVLink commands are exactly the same as for other [enums](#enums).
There are a few of additional conventions.

### Command (Entry) Values {#command_values}

All mission command entries _must_ have a value (this is not enforced by the toolchain but, as for other enums, it reduces the chance of values unintentionally changing and breaking other systems).

Each dialect is allocated a specific range from which entry ids can be selected.
This ensures that any dialect can include any commands from any other dialect (or **common.xml**) without clashes.
It also means that messages can move from a dialect to **common.xml** without any code needing to change.

Dialects can choose any values within their range for any message.
However we recommend that all _related_ commands be kept in the same block of ids, and if there are likely to be more similar commands in future then spaces might be left for new commands.

The allocated ranges are listed below (a more complete list is provided in the comments in [all.xml](https://github.com/mavlink/mavlink/blob/master/message_definitions/v1.0/all.xml)):

| Dialect           | Range         |
| ----------------- | ------------- |
| Common.xml        | 0 - 39999     |
| asluav.xml        | 40001 - 41999 |
| ArduPilotMega.xml | 42000 - 42999 |

::: tip
If you are creating a new public dialect, [create an issue](https://github.com/mavlink/mavlink/issues/new) to request your own command id range. For private dialects, you can use whatever range you like.
:::

There are a number of common and ArduPilot commands that are outside the ranges (e.g. 16, 200, etc.).
Generally you would only use these ranges in order to give a new command an id that is close to related to that of related commands.
This can be done provided that the command id value is not used by any other XML file in the _mavlink/mavlink_ repo.

### Entry Names {#command_names}

As with other enums, enum entry names should be prefixed with the enum name (i.e. `MAV_CMD_`).
In addition, there are some other "standard" prefixes which are used for common types of commands:

- `MAV_CMD_NAV_`: `NAV` commands are used for navigation/movement commands (commands to go to a particular waypoint or move in a particular way).
- `MAV_CMD_DO_`: `DO` commands are used for setting modes, changing altitude or speed etc.
- `MAV_CMD_CONDITION_`: `CONDITION_` commands are used to define conditions before the mission state machine will move to the next item (e.g. a time after reaching a waypoint before taking a picture).

::: tip
The rules for the above prefixes are flexible; some DO commands might reasonably be NAV commands.
It is not uncommon for `DO_` commands to omit the DO, in particular where the rest of the command makes the function obvious.
:::

### Parameters (param) {#param}

Message data is encoded in the [param](../guide/xml_schema.md#param) values/attributes.

#### Standard Mappings

Parameters (`params`) must have an index from 1 to 7.

Where a command contains position information, this is always stored in: Param 5 (x / latitude), Param 6 (y / longitude), Param 7 (z, altitude).
Whether the value is local (x,y,z) or global (latitude, longitude, altitude) depends on the command and the frame used (frame often defined in the parent message).

#### Data types

The `param` data for index 1-4, 7 are always exchanged in a field with size `float`, while index 5, 6 may also be sent as an `int32` (depending on the message used).
The implication is that index 5 and 6 should not be used for data that may need to be sent in a floating point value (like a `NaN`).

<!--
ArduPilot: 211, 212, 83, 42000-42005, 42424 (MAG_CAL) 42426, 42650
ASLUAV : 40001,40002
Autoquad 1,2,4
Common - 16 - 34, 80-85, 92 - 95, 112-115, 159, 176 - 186, 189 - 252, 300, 400, 410, 500, 510, 530, 2000-2003, 2500, scattered up to 5000 then 30001-31014 (scattered
-->

#### Reserved/Undefined Parameters {#reserved}

Many commands do not _need_ seven (or any) `param` values.
All params that a command does not use are _reserved_, and are not declared in the XML.
This allows them to be reused later if the command needs to be extended.

A reserved `param` **should** always be sent with the value that indicates to the recipient that the value has "no action" or is "not supported".
The values depend on the message in which they are sent:

- `COMMAND_LONG`: Use `NaN` in all params.
- `COMMAND_INT`, `MISSION_ITEM_INT`: Use `NaN` in params 1-4 and 7, and `INT32_MAX` for param 5, 6.

If the param is reused the original default value must still mean "no action", so that an updated system can still interact with a system that has not been updated.

::: warning
Historically MAVLink has also allowed `0` as a sentinel value.
Implementations that currently accept `0` are planning to migrate to the above sentinel values: check your flight stack documentation and use the appropriate value.
:::

For example, [MAV_CMD_DO_JUMP](../messages/common.md#MAV_CMD_DO_JUMP) only uses params 1 and 2, so only those are declared:

```xml
<entry value="177" name="MAV_CMD_DO_JUMP" mission="true">
  <description>Jump to the desired command in the mission list.  Repeat this action only the specified number of times</description>
  <param index="1" label="Number" minValue="0" increment="1">Sequence number</param>
  <param index="2" label="Repeat" minValue="0" increment="1">Repeat count</param>
</entry>
```

::: info
The toolchain also treats a declared param as reserved if it has `reserved="true"`, has no description, or its description starts with "Reserved", "Empty", "Unused", "Not used", "N/A" or "Spare".
The param's `default` and text are then ignored, and the standard reserved description is used.
Any other declared param is treated as used, and is documented with its own description and default.
Do not use this to give a reserved param a different sentinel value.
:::

#### GUI Param Attributes

A number of [param](../guide/xml_schema.md#param) attributes are provided as "GUI hints".

These attributes are used to better display params:

- `label` - Label for param in GCS/UI.
  All words in label should be capitalised (e.g. "Hold Altitude").
- `units` - SI units for the value.
- `decimalPlaces` - Hint to a UI about how many decimal places to use if the parameter value is displayed.

These attributes help a GCS customise the editing experience (e.g. controls can choose to only offer allowed values).

- `enum` - Enum containing possible values for the parameter (if applicable).
- `increment` - Allowed increments for the parameter value.
- `minValue` - Minimum value for param.
- `maxValue` - Maximum value for the param.
