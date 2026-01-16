#!/usr/bin/env python3
# This line tells the OS to use the python3 interpreter when running this script directly

# Import the csv module - provides tools for reading/writing CSV files
import csv

# Import the sys module - provides system-specific parameters and functions
import sys

# Import os module - provides operating system interactions for file and directory operations
import os

# Try block - attempts to run the code inside
try:
    # Import the yaml module - provides tools for reading/writing YAML files
    import yaml
# Except block - catches ImportError if yaml is not installed
except ImportError:
    # Print error message to console if yaml module is missing
    print("Error: pyyaml is not installed. Please install it with: pip install pyyaml")
    # Exit the script with error code 1 (non-zero means error)
    sys.exit(1)


# Define a list of input file paths with associated parameters
# Each file has: file path, TX Power (High/Middle/Low), and Zone Name
input_files = [
    {
        'file': 'repeaters/Kingston_KARC.yaml',
        'tx_power': 'High',
        'zone_name': 'Kingston'
    },
    {
        'file': 'repeaters/Lanark_AARC.yaml',
        'tx_power': 'High',
        'zone_name': 'Lanark'
    },
    {
        'file': 'repeaters/Leeds_and_Grenville_BARC.yaml',
        'tx_power': 'High',
        'zone_name': 'Leeds-and-Grenville'
    },
    {
        'file': 'repeaters/Lanark_LNLARES_RLARC.yaml',
        'tx_power': 'High',
        'zone_name': 'LNLARES'
    }
]

# Define the output CSV file path where the channel data will be written
output_file = 'tmp/dm32_channels.csv'

# Define the Baofeng DM32 format output file path
dm32_output_file = 'tmp/BaofengDM32_Channels.csv'

# Define the Zones CSV output file path
zones_output_file = 'tmp/BaofengDM32_Zones.csv'

# DMR ID for the radio (default VE3EAU)
dmr_id = 'VE3EAU'

# Create an empty list to store all channels from all YAML files
all_channels = []

# Create an empty dictionary to track zones and their channels
zones_dict = {}

# Loop through each input file path in the input_files list
for file_config in input_files:
    # Extract file path, tx_power, zone_name, a_contact, and b_contact from the configuration dictionary
    file_path = file_config['file']
    tx_power = file_config['tx_power']
    zone_name = file_config['zone_name']
    # Get the A contact from configuration, use empty string if not defined
    a_contact = file_config.get('a_contact', '')
    # Get the B contact from configuration, use empty string if not defined
    b_contact = file_config.get('b_contact', '')
    
    # Check if the file exists before trying to open it
    if not os.path.exists(file_path):
        # Print a warning message if the file is not found
        print(f"Warning: File not found: {file_path}")
        # Skip to the next file in the loop using continue
        continue
    
    # Initialize the zone if it hasn't been seen before
    # Store both the channel list and the configured contacts for this zone
    if zone_name not in zones_dict:
        zones_dict[zone_name] = {
            'channels': [],           # List of channels in this zone
            'a_contact': a_contact,   # Configured A contact
            'b_contact': b_contact    # Configured B contact
        }
    
    # Try block - attempts to run the code inside
    try:
        # Open the YAML file in read mode ('r') and assign it to variable file
        with open(file_path, 'r') as file:
            # Parse the YAML content into a Python dictionary using yaml.safe_load()
            data = yaml.safe_load(file)
        
        # Check if the file has a 'Channels' section (key) in the data dictionary
        if 'Channels' not in data:
            # Skip to the next file if there are no Channels
            continue
        
        # Loop through each channel in the data['Channels'] list
        for channel in data['Channels']:
            # Skip channels that don't have a Name (Name is a required field)
            if 'Name' not in channel:
                # Continue to the next channel in the loop
                continue
            
            # Get the Mode field from the channel, default to 'FM' if not specified
            mode = channel.get('Mode', 'FM')
            
            # Only process FM, NFM, and DMR channels - skip other modes
            if mode not in ['FM', 'NFM', 'DMR']:
                # Continue to the next channel in the loop
                continue
            
            # Get the RxFrequency (receive frequency) from the channel, default to '0' if not specified
            rx_freq = channel.get('RxFrequency', '0')
            
            # Get the TxFrequencyOffset (transmit frequency offset) from the channel, default to '0' if not specified
            tx_offset = channel.get('TxFrequencyOffset', '0')
            
            # Convert RxFrequency string to float for mathematical calculation
            rx_freq_float = float(rx_freq)
            
            # Convert TxFrequencyOffset string to float for mathematical calculation
            tx_offset_float = float(tx_offset)
            
            # Calculate TxFrequency (transmit frequency) by adding offset to RxFrequency
            tx_freq_float = rx_freq_float + tx_offset_float
            
            # Round RxFrequency to 4 decimal places for consistency and precision
            rx_freq_rounded = round(rx_freq_float, 4)
            
            # Round TxFrequency to 4 decimal places for consistency and precision
            tx_freq_rounded = round(tx_freq_float, 4)
            
            # Get CtcssEncode (CTCSS Encode tone) value from channel, default to 0.0 if not specified
            ctcss_encode = channel.get('CtcssEncode', 0.0)
            
            # Get CtcssDecode (CTCSS Decode tone) value from channel, default to 0.0 if not specified
            ctcss_decode = channel.get('CtcssDecode', 0.0)
            
            # Get ColorCode value from channel, default to 0 if not specified (for DMR channels)
            color_code = channel.get('ColorCode', 0)
            
            # Get Bandwidth from YAML file if it exists, otherwise get None
            bandwidth = channel.get('Bandwidth')
            
            # If Bandwidth is not in YAML, set default value based on the mode
            if bandwidth is None:
                # FM and NFM channels default to 25 kHz bandwidth
                if mode in ['FM', 'NFM']:
                    bandwidth = '25'
                # DMR channels default to 12.5 kHz bandwidth
                elif mode == 'DMR':
                    bandwidth = '12.5'
            
            # Replace spaces in the channel name with hyphens using .replace() method
            # For example: "VE3KBR VHF FM" becomes "VE3KBR-VHF-FM"
            channel_name = channel['Name'].replace(' ', '-')
            
            # Create a dictionary with all the extracted and calculated channel data
            channel_data = {
                'Name': channel_name,              # Channel name with spaces replaced by hyphens
                'Mode': mode,                      # Channel mode (FM, NFM, or DMR)
                'Power': tx_power,                 # Transmit power from file configuration
                'RxFrequency': rx_freq_rounded,    # Receive frequency rounded to 4 decimal places
                'TxFrequency': tx_freq_rounded,    # Transmit frequency rounded to 4 decimal places
                'CtcssEncode': ctcss_encode,       # CTCSS Encode tone
                'CtcssDecode': ctcss_decode,       # CTCSS Decode tone
                'ColorCode': color_code,           # ColorCode for DMR channels
                'Bandwidth': bandwidth,            # Bandwidth in kHz
                'Zone': zone_name                  # Zone name this channel belongs to
            }
            
            # Add the channel data dictionary to the all_channels list
            all_channels.append(channel_data)
            
            # Add the channel name to the zone's channels list (accessing the 'channels' key in the dict)
            zones_dict[zone_name]['channels'].append(channel_name)
            
            # Print a message showing each channel as it's added (for user feedback)
            print(f"Added: {channel_name} ({mode}) to zone {zone_name}")
    
    # Except block - catches any errors that occur in the try block above
    except Exception as e:
        # Print error message to stderr (standard error stream) instead of stdout
        # The f-string (f"...") allows us to embed variables inside curly braces {}
        print(f"Error reading {file_path}: {e}", file=sys.stderr)

# Print a blank line for readability
print()

# Print the total number of channels found
print(f"Total channels processed: {len(all_channels)}")

# Print a blank line for readability
print()

# Check if we have any channels to write
if all_channels:
    # Display all channels in a formatted table for development purposes
    # Print the top border of the table
    print("="*175)
    # Print the header row with column names and proper alignment
    print(f"{'Name':<35} {'Mode':<6} {'Power':<8} {'RxFrequency':<15} {'TxFrequency':<15} {'CtcssEncode':<15} {'CtcssDecode':<15} {'ColorCode':<12} {'Bandwidth':<10}")
    # Print the separator line under the header
    print("-"*175)
    
    # Loop through each channel to display it on screen
    for channel in all_channels:
        # Print each channel with proper column widths and alignment
        print(f"{channel['Name']:<35} {channel['Mode']:<6} {channel['Power']:<8} {str(channel['RxFrequency']):<15} {str(channel['TxFrequency']):<15} {str(channel['CtcssEncode']):<15} {str(channel['CtcssDecode']):<15} {str(channel['ColorCode']):<12} {str(channel['Bandwidth']):<10}")
    
    # Print the bottom border of the table
    print("="*175)
    
    # Print a blank line for readability
    print()
    
    # Create the tmp directory if it doesn't exist
    # os.path.dirname(output_file) gets the directory path from the full file path
    # exist_ok=True means it won't error if the directory already exists
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    # Open the output CSV file in write mode ('w')
    # newline='' is important for CSV files to work correctly across different operating systems
    with open(output_file, 'w', newline='') as csvfile:
        # Define the CSV column headers (field names) in order
        fieldnames = ['Name', 'Mode', 'Power', 'RxFrequency', 'TxFrequency', 'CtcssEncode', 'CtcssDecode', 'ColorCode', 'Bandwidth', 'Zone']
        
        # Create a CSV writer object that writes dictionaries as rows
        # DictWriter matches dictionary keys to column names automatically
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        # Write the header row (column names) to the CSV file
        writer.writeheader()
        
        # Write each channel dictionary as a row in the CSV file
        # .writerows() writes multiple rows (plural), .writerow() would write a single row
        writer.writerows(all_channels)
    
    # Print confirmation message showing output file path and number of channels written
    print(f"Successfully wrote {len(all_channels)} channels to: {output_file}\n")
else:
    # Print a message if no channels were found in any of the input files
    print("No channels found in the input files")

# Create Baofeng DM32 format CSV output
if all_channels:
    # Create a list to store DM32 format data
    dm32_channels = []
    
    # Loop through each channel to format it for Baofeng DM32
    for index, channel in enumerate(all_channels, start=1):
        # Determine channel type based on mode
        # Analog type for FM and NFM modes, Digital type for DMR mode
        if channel['Mode'] in ['FM', 'NFM']:
            channel_type = 'Analog'
            # For Analog channels, RX Group List is None
            rx_group_list = 'None'
            # Time slot doesn't apply to Analog
            time_slot = 'Slot 1'
            # Color code is 0 for Analog
            color_code = 0
        else:
            # DMR channels are Digital type
            channel_type = 'Digital'
            # For DMR channels, RX Group List defaults to Canada
            rx_group_list = 'Canada'
            # DMR uses time slots (Slot 1 or Slot 2)
            time_slot = 'Slot 1'
            # Use actual color code for DMR
            color_code = channel['ColorCode']
        
        # Format frequencies to 5 decimal places (MHz format for DM32)
        rx_freq_formatted = f"{float(channel['RxFrequency']):.5f}"
        tx_freq_formatted = f"{float(channel['TxFrequency']):.5f}"
        
        # Format bandwidth as string with kHz suffix
        bandwidth_str = f"{channel['Bandwidth']}KHz"
        
        # Create DM32 format channel data
        dm32_channel = {
            'No.': index,                                      # Row number
            'Channel Name': channel['Name'],                   # Channel name
            'Channel Type': channel_type,                      # Analog or Digital
            'RX Frequency[MHz]': rx_freq_formatted,           # RX frequency in MHz (5 decimals)
            'TX Frequency[MHz]': tx_freq_formatted,           # TX frequency in MHz (5 decimals)
            'Power': channel['Power'],                        # Transmit power (High/Middle/Low)
            'Band Width': bandwidth_str,                      # Bandwidth (e.g., 25KHz)
            'Scan List': 'None',                              # Default: None
            'TX Admit': 'Allow TX',                           # Default: Allow TX
            'Emergency System': 'None',                       # Default: None
            'Squelch Level': 3,                               # Default: 3
            'APRS Report Type': 'Off',                        # Default: Off
            'Forbid TX': 0,                                   # Default: 0
            'APRS Receive': 0,                                # Default: 0
            'Forbid Talkaround': 0,                           # Default: 0
            'Auto Scan': 0,                                   # Default: 0
            'Lone Work': 0,                                   # Default: 0
            'Emergency Indicator': 0,                         # Default: 0
            'Emergency ACK': 0,                               # Default: 0
            'Analog APRS PTT Mode': 0,                        # Default: 0
            'Digital APRS PTT Mode': 0,                       # Default: 0
            'TX Contact': 'Canada',                           # Default: Canada
            'RX Group List': rx_group_list,                   # None for Analog, Canada for DMR
            'Color Code': color_code,                         # 0 for Analog, actual value for DMR
            'Time Slot': time_slot,                           # Slot 1 (default)
            'Encryption': 0,                                  # Default: 0
            'Encryption ID': 'None',                          # Default: None
            'APRS Report Channel': 1,                         # Default: 1
            'Direct Dual Mode': 0,                            # Default: 0
            'Private Confirm': 0,                             # Default: 0
            'Short Data Confirm': 0,                          # Default: 0
            'DMR ID': dmr_id,                                 # DMR ID as defined in script
            'CTC/DCS Decode': channel['CtcssDecode'],        # CTCSS decode tone
            'CTC/DCS Encode': channel['CtcssEncode'],        # CTCSS encode tone
            'Scramble': 'None',                               # Default: None
            'RX Squelch Mode': 'Carrier/CTC',                # Default: Carrier/CTC
            'Signaling Type': 'None',                         # Default: None
            'PTT ID': 'OFF',                                  # Default: OFF
            'VOX Function': 0,                                # Default: 0
            'PTT ID Display': 0                               # Default: 0
        }
        
        # Add the DM32 formatted channel to the list
        dm32_channels.append(dm32_channel)
    
    # Write DM32 format CSV file
    with open(dm32_output_file, 'w', newline='') as csvfile:
        # Define all the fieldnames for DM32 format in the correct order
        fieldnames = [
            'No.', 'Channel Name', 'Channel Type', 'RX Frequency[MHz]', 'TX Frequency[MHz]', 
            'Power', 'Band Width', 'Scan List', 'TX Admit', 'Emergency System', 
            'Squelch Level', 'APRS Report Type', 'Forbid TX', 'APRS Receive', 'Forbid Talkaround', 
            'Auto Scan', 'Lone Work', 'Emergency Indicator', 'Emergency ACK', 'Analog APRS PTT Mode', 
            'Digital APRS PTT Mode', 'TX Contact', 'RX Group List', 'Color Code', 'Time Slot', 
            'Encryption', 'Encryption ID', 'APRS Report Channel', 'Direct Dual Mode', 'Private Confirm', 
            'Short Data Confirm', 'DMR ID', 'CTC/DCS Decode', 'CTC/DCS Encode', 'Scramble', 
            'RX Squelch Mode', 'Signaling Type', 'PTT ID', 'VOX Function', 'PTT ID Display'
        ]
        
        # Create a CSV writer object for DM32 format
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        # Write the header row (column names)
        writer.writeheader()
        
        # Write each DM32 formatted channel as a row
        writer.writerows(dm32_channels)
    
    # Print confirmation message for DM32 format file
    print(f"Successfully wrote {len(dm32_channels)} channels to: {dm32_output_file}\n")

# Create Baofeng DM32 Zones CSV output
if zones_dict:
    # Create a list to store zone data
    zones_data = []
    
    # Loop through each zone to create zone entries
    for zone_number, (zone_name, zone_info) in enumerate(zones_dict.items(), start=1):
        # Extract the channels list and configured contacts from zone_info
        channels = zone_info['channels']
        configured_a_contact = zone_info['a_contact']
        configured_b_contact = zone_info['b_contact']
        
        # Determine if this is an A zone (odd zone numbers) or B zone (even zone numbers)
        zone_is_a_zone = 'Yes' if zone_number % 2 == 1 else 'No'
        
        # Use the configured A contact if specified, otherwise use the first channel
        preferred_a_contact = configured_a_contact if configured_a_contact else (channels[0] if len(channels) > 0 else '')
        
        # Use the configured B contact if specified, otherwise use the second channel
        preferred_b_contact = configured_b_contact if configured_b_contact else (channels[1] if len(channels) > 1 else '')
        
        # Create zone data dictionary
        zone_data = {
            'Zone Number': zone_number,                    # Sequential zone number
            'Zone Name': zone_name,                        # Zone name from configuration
            'Zone is A Zone': zone_is_a_zone,             # Whether this is an A zone (alternating)
            'A Preferred Contact': preferred_a_contact,   # Configured or first channel in zone
            'B Preferred Contact': preferred_b_contact    # Configured or second channel in zone
        }
        
        # Add the zone data to the zones_data list
        zones_data.append(zone_data)
        
        # Print zone information
        print(f"Zone {zone_number}: {zone_name} ({len(channels)} channels) - A:{preferred_a_contact} B:{preferred_b_contact}")
    
    # Write Zones CSV file
    with open(zones_output_file, 'w', newline='') as csvfile:
        # Define the zone fieldnames
        zone_fieldnames = ['Zone Number', 'Zone Name', 'Zone is A Zone', 'A Preferred Contact', 'B Preferred Contact']
        
        # Create a CSV writer object for zones
        writer = csv.DictWriter(csvfile, fieldnames=zone_fieldnames)
        
        # Write the header row (column names)
        writer.writeheader()
        
        # Write each zone as a row
        writer.writerows(zones_data)
    
    # Print confirmation message for zones file
    print(f"Successfully wrote {len(zones_data)} zones to: {zones_output_file}\n")
