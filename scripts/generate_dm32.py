#!/usr/bin/env python3
# This script reads configuration from dm32_config.json and generates Baofeng DM32 radio codeplug CSV files
# It is a wrapper that orchestrates the dm32_formatter module functions

# Import the yaml module to read YAML files
import yaml
# Import csv module to write CSV files
import csv
# Import sys to use system functions
import sys
# Import json module to read configuration files
import json
# Import Path from pathlib to work with file paths
from pathlib import Path
# Import tabulate to display results in a formatted table
from tabulate import tabulate
# Import the dm32_formatter module to use DM32-specific formatting functions
from dm32_formatter import (
    format_channels_for_dm32,
    format_zones_for_dm32,
    format_contacts_for_dm32,
    format_group_lists_for_dm32
)

# Create a variable that stores the path to the project root directory
# Path.cwd() returns the current working directory
# parent.parent goes up two directory levels (from scripts to root)
PROJECT_ROOT = Path(__file__).parent.parent


def load_dm32_config():
    """
    Load configuration from dm32_config.json
    Returns a dictionary containing all configuration settings
    """
    
    # Create the path to the configuration file
    config_path = Path(__file__).parent / 'dm32_config.json'
    
    # Try to open and read the configuration file
    try:
        # Open the config file in read mode
        with open(config_path, 'r') as file:
            # Use json.load to parse the JSON content into a Python dictionary
            config = json.load(file)
        
        # Return the loaded configuration
        return config
    
    # Handle errors if the configuration file cannot be read
    except FileNotFoundError:
        # Print error message if config file does not exist
        print(f'Error: Configuration file not found - {config_path}')
        # Exit the program with error code 1
        sys.exit(1)
    except json.JSONDecodeError as e:
        # Print error message if JSON parsing fails
        print(f'Error parsing configuration file: {e}')
        # Exit the program with error code 1
        sys.exit(1)


def extract_channels_from_yaml(yaml_file):
    """
    Function to read a YAML file and extract channel information
    Takes a file path as input
    Returns a list of channels with their properties
    """
    
    # Create an empty list to store channels extracted from this file
    channels = []
    
    # Try to open and read the YAML file
    try:
        # Open the YAML file in read mode
        with open(yaml_file, 'r') as file:
            # Use yaml.safe_load to safely load the YAML content into a Python dictionary
            data = yaml.safe_load(file)
        
        # Check if the data contains a 'Channels' key (expects YAML structure with Channels section)
        if 'Channels' in data:
            # Loop through each channel in the Channels list
            for channel_data in data['Channels']:
                # Extract the Mode field (should be FM, NFM, or DMR)
                mode = channel_data.get('Mode', '')
                
                # Only process channels with supported modes (FM, NFM, or DMR)
                if mode not in ['FM', 'NFM', 'DMR']:
                    # Skip this channel if mode is not supported
                    continue
                
                # Extract the channel name and replace spaces with hyphens
                name = channel_data.get('Name', 'Unknown').replace(' ', '-')
                
                # Extract RX frequency and convert to float
                rx_freq = float(channel_data.get('RxFrequency', 0))
                
                # Extract TX frequency offset and convert to float
                tx_offset = float(channel_data.get('TxFrequencyOffset', 0))
                
                # Calculate TX frequency by adding offset to RX frequency
                tx_freq = rx_freq + tx_offset
                
                # Round both frequencies to 4 decimal places to avoid floating point precision issues
                rx_freq = round(rx_freq, 4)
                tx_freq = round(tx_freq, 4)
                
                # Extract CTCSS encode tone, default to 0.0 if not present
                ctcss_encode = channel_data.get('CtcssEncode', 0.0)
                # If this is a DMR channel, set CTCSS encode to 0.0
                if mode == 'DMR':
                    ctcss_encode = 0.0
                
                # Extract CTCSS decode tone, default to 0.0 if not present
                ctcss_decode = channel_data.get('CtcssDecode', 0.0)
                # If this is a DMR channel, set CTCSS decode to 0.0
                if mode == 'DMR':
                    ctcss_decode = 0.0
                
                # Extract color code (DMR-specific), default to 0 if not present
                color_code = channel_data.get('ColorCode', 0)
                
                # Extract bandwidth, set default based on mode
                # FM and NFM typically use 25kHz, DMR uses 12.5kHz
                if mode in ['FM', 'NFM']:
                    bandwidth = 25
                else:  # DMR
                    bandwidth = 12.5
                
                # Create a dictionary containing all the channel information
                channel = {
                    'Name': name,
                    'Mode': mode,
                    'RxFrequency': rx_freq,
                    'TxFrequency': tx_freq,
                    'CtcssEncode': ctcss_encode,
                    'CtcssDecode': ctcss_decode,
                    'ColorCode': color_code,
                    'Bandwidth': bandwidth
                }
                
                # Add this channel to the list
                channels.append(channel)
    
    # Handle errors if the file cannot be read
    except FileNotFoundError:
        # Print error message if file does not exist
        print(f'Error: File not found - {yaml_file}')
    except yaml.YAMLError as e:
        # Print error message if YAML parsing fails
        print(f'Error parsing YAML in {yaml_file}: {e}')
    
    # Return the list of extracted channels
    return channels


def main():
    """
    Main function to orchestrate the entire process
    Loads configuration, reads YAML files, processes channels, generates output CSVs
    """
    
    # Call load_dm32_config to read the configuration from JSON file
    config = load_dm32_config()
    
    # Extract the DMR ID from the configuration
    dmr_id = config.get('dmr_id', 'VE3EAU')
    
    # Extract the input files list from the configuration
    input_files = config.get('input_files', [])
    
    # Extract the contacts list from the configuration
    contacts = config.get('contacts', [])
    
    # Extract the group lists from the configuration
    group_lists = config.get('group_lists', [])
    
    # Create empty lists to store all data from all files
    all_channels = []
    zones_dict = {}
    
    # Loop through each file configuration in the input_files list from config
    for file_config in input_files:
        # Extract the file path from the configuration
        file_path = file_config['file']
        # Extract the TX power from the configuration
        tx_power = file_config['tx_power']
        # Extract the zone name from the configuration
        zone_name = file_config['zone_name']
        # Extract the A preferred contact from the configuration
        a_contact = file_config['a_contact']
        # Extract the B preferred contact from the configuration
        b_contact = file_config['b_contact']
        
        # Create the full file path by combining project root with relative file path
        full_path = PROJECT_ROOT / file_path
        
        # Call the extract_channels_from_yaml function to get channels from this file
        channels = extract_channels_from_yaml(full_path)
        
        # Loop through each channel extracted from this YAML file
        for channel in channels:
            # Add the TX power to this channel
            channel['Power'] = tx_power
            # Add the zone name to this channel
            channel['Zone'] = zone_name
            
            # Add this channel to the overall list of all channels
            all_channels.append(channel)
        
        # Initialize this zone in zones_dict if it doesn't already exist
        if zone_name not in zones_dict:
            # Create a dictionary for this zone with its metadata
            zones_dict[zone_name] = {
                'channels': [],
                'a_contact': a_contact,
                'b_contact': b_contact
            }
        
        # Add each channel name to this zone's channel list
        for channel in channels:
            # Append the channel name to the zone's channel list
            zones_dict[zone_name]['channels'].append(channel['Name'])
    
    # Display results in a table format
    print(f'\n{len(all_channels)} channels extracted from {len(input_files)} files:\n')
    
    # Create a list containing only the fields we want to display in the table
    display_data = [
        [
            ch['Name'],
            ch['Mode'],
            f"{ch['RxFrequency']:.4f}",
            f"{ch['TxFrequency']:.4f}",
            ch['Power'],
            ch['Zone']
        ]
        for ch in all_channels
    ]
    
    # Print the table with headers
    print(tabulate(display_data, headers=['Name', 'Mode', 'RX Freq', 'TX Freq', 'Power', 'Zone']))
    
    # Create output directory path for CSV files
    output_dir = PROJECT_ROOT / 'tmp'
    # Create output directory if it doesn't exist
    output_dir.mkdir(exist_ok=True)
    
    # =============================================================================
    # Generate simple CSV file (for reference/debugging)
    # =============================================================================
    
    # Create the file path for simple CSV output
    simple_csv_path = output_dir / 'dm32_channels.csv'
    
    # Open the file for writing
    with open(simple_csv_path, 'w', newline='') as csvfile:
        # Define the column names for the simple CSV
        fieldnames = ['Name', 'Mode', 'Power', 'RxFrequency', 'TxFrequency', 'CtcssEncode', 'CtcssDecode', 'ColorCode', 'Bandwidth', 'Zone']
        
        # Create a CSV writer object
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        # Write the header row
        writer.writeheader()
        
        # Write each channel as a row in the CSV
        for channel in all_channels:
            # Write the channel data to the CSV
            writer.writerow({
                'Name': channel['Name'],
                'Mode': channel['Mode'],
                'Power': channel['Power'],
                'RxFrequency': f"{channel['RxFrequency']:.4f}",
                'TxFrequency': f"{channel['TxFrequency']:.4f}",
                'CtcssEncode': f"{channel['CtcssEncode']}",
                'CtcssDecode': f"{channel['CtcssDecode']}",
                'ColorCode': channel['ColorCode'],
                'Bandwidth': channel['Bandwidth'],
                'Zone': channel['Zone']
            })
    
    print(f'\nGenerated: {simple_csv_path}')
    
    # =============================================================================
    # Generate Baofeng DM32 Channels CSV file (41 columns) using dm32_formatter
    # =============================================================================
    
    # Call the format_channels_for_dm32 function to convert channels to DM32 format
    dm32_channels = format_channels_for_dm32(all_channels, dmr_id)
    
    # Create the file path for DM32 Channels CSV output
    dm32_channels_path = output_dir / 'BaofengDM32_Channels.csv'
    
    # Open the file for writing
    with open(dm32_channels_path, 'w', newline='') as csvfile:
        # Define all 41 column names for DM32 format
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
        
        # Create a CSV writer object
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        # Write the header row
        writer.writeheader()
        
        # Write each DM32-formatted channel as a row in the CSV
        writer.writerows(dm32_channels)
    
    print(f'Generated: {dm32_channels_path}')
    
    # =============================================================================
    # Generate Baofeng DM32 Zones CSV file using dm32_formatter
    # =============================================================================
    
    # Create a list of zone dictionaries for formatting
    zones_list = []
    # Loop through each zone in the zones_dict
    for zone_name, zone_data in zones_dict.items():
        # Create a zone dictionary with required fields
        zone = {
            'name': zone_name,
            'a_preferred': zone_data['a_contact'],
            'b_preferred': zone_data['b_contact']
        }
        # Add the zone to the list
        zones_list.append(zone)
    
    # Call the format_zones_for_dm32 function to convert zones to DM32 format
    dm32_zones = format_zones_for_dm32(zones_list)
    
    # Create the file path for DM32 Zones CSV output
    dm32_zones_path = output_dir / 'BaofengDM32_Zones.csv'
    
    # Open the file for writing
    with open(dm32_zones_path, 'w', newline='') as csvfile:
        # Define the column names for DM32 Zones format
        fieldnames = ['No.', 'Zone Name', 'Zone is A Zone', 'A Preferred Contact', 'B Preferred Contact']
        
        # Create a CSV writer object
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        # Write the header row
        writer.writeheader()
        
        # Write each DM32-formatted zone as a row in the CSV
        writer.writerows(dm32_zones)
    
    print(f'Generated: {dm32_zones_path}')
    
    # =============================================================================
    # Generate Contacts CSV file using dm32_formatter (if contacts exist in config)
    # =============================================================================
    
    # Check if there are any contacts in the configuration
    if contacts:
        # Call the format_contacts_for_dm32 function to convert contacts to DM32 format
        dm32_contacts = format_contacts_for_dm32(contacts)
        
        # Create the file path for DM32 Contacts CSV output
        dm32_contacts_path = output_dir / 'BaofengDM32_Contacts.csv'
        
        # Open the file for writing
        with open(dm32_contacts_path, 'w', newline='') as csvfile:
            # Define the column names for DM32 Contacts format
            fieldnames = ['No.', 'Contact Name', 'Call Type', 'DMR ID', 'Receive Tone']
            
            # Create a CSV writer object
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            # Write the header row
            writer.writeheader()
            
            # Write each DM32-formatted contact as a row in the CSV
            writer.writerows(dm32_contacts)
        
        print(f'Generated: {dm32_contacts_path}')
    
    # =============================================================================
    # Generate Group Lists CSV file using dm32_formatter (if group lists exist in config)
    # =============================================================================
    
    # Check if there are any group lists in the configuration
    if group_lists:
        # Call the format_group_lists_for_dm32 function to convert group lists to DM32 format
        dm32_group_lists = format_group_lists_for_dm32(group_lists)
        
        # Create the file path for DM32 Group Lists CSV output
        dm32_group_lists_path = output_dir / 'BaofengDM32_GroupLists.csv'
        
        # Open the file for writing
        with open(dm32_group_lists_path, 'w', newline='') as csvfile:
            # Define the column names for DM32 Group Lists format
            fieldnames = ['No.', 'Group List Name', 'Group List']
            
            # Create a CSV writer object
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            # Write the header row
            writer.writeheader()
            
            # Write each DM32-formatted group list as a row in the CSV
            writer.writerows(dm32_group_lists)
        
        print(f'Generated: {dm32_group_lists_path}')
    
    print(f'\nSuccess! Generated all CSV files.')


# Check if this script is being run directly (not imported as a module)
if __name__ == '__main__':
    # Call the main function to start processing
    main()
