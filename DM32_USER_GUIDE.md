# DM32 Script User Guide

## Overview

`generate_dm32.py` is a Python script that converts repeater frequency YAML files into Baofeng DM32 radio codeplug CSV files. It reads repeater definitions, processes channel data, and generates radio-ready configuration files that can be imported directly into Baofeng DM32 radios.

## Quick Start

### Running the Script

```bash
cd c:\repos\freq-lists
python scripts\generate_dm32.py
```

The script will process all repeaters defined in the configuration and generate CSV files in the `tmp/` directory.

### Output

The script generates 5 CSV files automatically:

```
tmp/dm32_channels.csv                    - Simple format (10 columns) for reference
tmp/BaofengDM32_Channels.csv            - Full DM32 radio format (41 columns)
tmp/BaofengDM32_Zones.csv               - Zone definitions with preferred contacts
tmp/BaofengDM32_Contacts.csv            - Talk groups/contacts for DMR
tmp/BaofengDM32_GroupLists.csv          - RX group list definitions
```

## Configuration File: dm32_config.json

The `dm32_config.json` file controls which repeaters to include and how to configure them.

### Configuration Fields Explained

**Top Level:**
- `dmr_id` - Your DMR ID (used for all DMR channels)

**input_files** - Array of repeater YAML files to process:
- `file` - Path to YAML file relative to project root
- `tx_power` - Radio TX power for all channels in this file: `High`, `Middle`, or `Low`
- `zone_name` - Zone name to group these channels (max 16 characters)
- `a_contact` - Preferred A contact for this zone (can be empty)
- `b_contact` - Preferred B contact for this zone (can be empty)

**contacts** - Talk groups for DMR channels:
- `id` - Contact ID number (must be unique)
- `name` - Contact name (used in group lists)
- `call_type` - Type of call: `Private Call`, `Group Call`, or `All Call`
- `talk_group` - Talk group number (as string)

**group_lists** - RX group assignments:
- `name` - Group list name
- `contacts` - Array of contact names to include (must match contact names above)

## Adding a New Repeater File

1. Create or obtain a YAML repeater file (e.g., `repeaters/MyCity_Repeaters.yaml`)
2. Add an entry to `input_files` in `dm32_config.json`:
   ```json
   {
     "file": "repeaters/MyCity_Repeaters.yaml",
     "tx_power": "High",
     "zone_name": "MyCity",
     "a_contact": "VE3ABC-VHF-FM",
     "b_contact": ""
   }
   ```
3. Run the script: `python scripts\generate_dm32.py`

## Adding a New Talk Group

1. Add an entry to the `contacts` array in `dm32_config.json`:
   ```json
   {
     "id": 2,
     "name": "Ontario",
     "call_type": "Group Call",
     "talk_group": "3100"
   }
   ```
2. (Optional) Add to a group list to enable RX on that group:
   ```json
   {
     "name": "Ontario-Repeaters",
     "contacts": ["Ontario"]
   }
   ```
3. Run the script to regenerate files

## Output Files Explained

### 1. dm32_channels.csv (Simple Format)
Development/reference file with 10 columns:
- Name, Mode (FM/NFM/DMR), Power, RX/TX Frequencies, CTCSS tones, Color Code, Bandwidth, Zone

### 2. BaofengDM32_Channels.csv (Radio Format)
Complete 41-column Baofeng DM32 format ready for radio import:
- Channel number, name, type (Analog/Digital)
- RX/TX frequencies (MHz)
- Power, bandwidth
- CTCSS/DCS tones
- Color code, time slot (DMR)
- RX group list, TX contact
- All DM32-specific settings with proper defaults

### 3. BaofengDM32_Zones.csv (Zone Definitions)
Zone organization:
- Zone number and name
- Zone type (A or B, alternates automatically)
- A and B preferred contacts

### 4. BaofengDM32_Contacts.csv (Talk Groups)
DMR talk groups/contacts:
- Contact ID, name, call type
- Talk group number
- Used for DMR group calls

### 5. BaofengDM32_GroupLists.csv (RX Groups)
RX group assignments:
- Group list name
- Contacts included in each group

## Channel Processing

The script processes channels from YAML files with the following rules:

**Mode Filtering:**
- Only FM, NFM, and DMR modes are included
- Other modes are automatically skipped

**Frequency Calculation:**
- TX Frequency = RX Frequency + TX Frequency Offset
- Both rounded to 4 decimal places
- Format: MHz

**Bandwidth:**
- FM/NFM: 25 kHz
- DMR: 12.5 kHz

**CTCSS Tones:**
- Analog (FM/NFM): Uses tone values from YAML
- Digital (DMR): Automatically set to 0.0

**Color Code:**
- Analog (FM/NFM): 0
- Digital (DMR): Uses value from YAML

**Zone Organization:**
- Channels are grouped by zone name
- Zones alternate between A and B types
- Preferred contacts assigned in order

## Example Console Output

```
12 channels extracted from 4 files:

Name            Mode      RX Freq    TX Freq  Power    Zone
--------------  ------  ---------  ---------  -------  -------------------
VE3KBR-VHF-FM   FM        146.94     146.34   High     Kingston
VA3UHR-VHF-FM   FM        145.55     144.95   High     Lanark
VA3AAR-UHF-FM   FM        444.3      449.3    High     Lanark
VE3IEV-UHF-FM   FM        444.45     449.45   High     Lanark
VE3HOZ-UHF-DMR  DMR       442.3      447.3    High     Lanark

Generated: C:\repos\freq-lists\tmp\dm32_channels.csv
Generated: C:\repos\freq-lists\tmp\BaofengDM32_Channels.csv
Generated: C:\repos\freq-lists\tmp\BaofengDM32_Zones.csv
Generated: C:\repos\freq-lists\tmp\BaofengDM32_Contacts.csv
Generated: C:\repos\freq-lists\tmp\BaofengDM32_GroupLists.csv

Success! Generated all CSV files.
```

## Troubleshooting

**Script fails to run:**
- Verify Python 3 is installed: `python --version`
- Install required package: `pip install pyyaml`

**Missing channels in output:**
- Check YAML file exists at path specified in config
- Verify channels have Mode: FM, NFM, or DMR (other modes are filtered out)
- Check for YAML syntax errors in repeater file

**Wrong frequencies generated:**
- Verify RxFrequency and TxFrequencyOffset values in YAML
- Check for negative offsets (TX frequency lower than RX)

**Files already exist:**
- Script overwrites previous CSV files - this is normal
- Backup important files before regenerating

## Tips

- Zone names limited to 16 characters
- Channel names (from YAML) have spaces automatically replaced with hyphens
- Power levels must be exactly: `High`, `Middle`, or `Low`
- Contact names are case-sensitive in group lists
- Keep Talk Group IDs unique across all contacts
