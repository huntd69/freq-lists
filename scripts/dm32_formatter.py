#!/usr/bin/env python3
# This module contains functions to format channel data specifically for Baofeng DM32 radios

# Import csv module for writing CSV files
import csv


def format_channels_for_dm32(channels, dmr_id='VE3EAU'):
    """
    Convert generic channel format to DM32 41-column format
    Takes a list of channel dictionaries and converts them to DM32-specific format
    """
    
    # Create an empty list to store DM32-formatted channels
    dm32_channels = []
    
    # Loop through each channel with its index (starting at 1, not 0)
    for idx, channel in enumerate(channels, 1):
        # Determine if this is an Analog (FM/NFM) or Digital (DMR) channel
        channel_type = 'Analog' if channel['Mode'] in ['FM', 'NFM'] else 'Digital'
        
        # For Analog channels, set RX Group List to 'None', for Digital use 'Canada'
        rx_group_list = 'None' if channel_type == 'Analog' else 'Canada'
        
        # For Analog channels, ColorCode is 0, for Digital use the actual ColorCode
        color_code = 0 if channel_type == 'Analog' else channel.get('ColorCode', 0)
        
        # For Analog channels, Time Slot is blank, for Digital use 'Slot 1'
        time_slot = '' if channel_type == 'Analog' else 'Slot 1'
        
        # For Analog channels, TX Contact is blank, for Digital use 'Canada'
        tx_contact = '' if channel_type == 'Analog' else 'Canada'
        
        # Create a dictionary with all 41 DM32 columns mapped to their values
        dm32_row = {
            'No.': idx,
            'Channel Name': channel['Name'],
            'Channel Type': channel_type,
            'RX Frequency[MHz]': f"{channel['RxFrequency']:.5f}",
            'TX Frequency[MHz]': f"{channel['TxFrequency']:.5f}",
            'Power': channel.get('Power', 'High'),
            'Band Width': f"{channel.get('Bandwidth', 25)}KHz",
            'Scan List': 'None',
            'TX Admit': 'Allow TX',
            'Emergency System': 'None',
            'Squelch Level': '3',
            'APRS Report Type': 'Off',
            'Forbid TX': '0',
            'APRS Receive': '0',
            'Forbid Talkaround': '0',
            'Auto Scan': '0',
            'Lone Work': '0',
            'Emergency Indicator': '0',
            'Emergency ACK': '0',
            'Analog APRS PTT Mode': '0',
            'Digital APRS PTT Mode': '0',
            'TX Contact': tx_contact,
            'RX Group List': rx_group_list,
            'Color Code': color_code,
            'Time Slot': time_slot,
            'Encryption': '0',
            'Encryption ID': 'None',
            'APRS Report Channel': '1',
            'Direct Dual Mode': '0',
            'Private Confirm': '0',
            'Short Data Confirm': '0',
            'DMR ID': dmr_id,
            'CTC/DCS Decode': f"{channel.get('CtcssDecode', 0.0)}",
            'CTC/DCS Encode': f"{channel.get('CtcssEncode', 0.0)}",
            'Scramble': 'None',
            'RX Squelch Mode': 'Carrier/CTC',
            'Signaling Type': 'None',
            'PTT ID': 'OFF',
            'VOX Function': '0',
            'PTT ID Display': '0'
        }
        
        # Add the formatted row to the list
        dm32_channels.append(dm32_row)
    
    # Return the list of DM32-formatted channels
    return dm32_channels


def format_zones_for_dm32(zones):
    """
    Format zones for DM32 CSV output
    Takes a list of zone dictionaries and converts to DM32 zone format
    """
    
    # Create an empty list to store DM32-formatted zones
    dm32_zones = []
    
    # Loop through each zone with its index (starting at 1, not 0)
    for idx, zone in enumerate(zones, 1):
        # Determine if this is Zone A or Zone B (alternates: 1=A, 2=B, 3=A, 4=B, etc.)
        is_a_zone = 'Yes' if idx % 2 == 1 else 'No'
        
        # Create a dictionary with all DM32 zone columns
        dm32_zone = {
            'No.': idx,
            'Zone Name': zone['name'],
            'Zone is A Zone': is_a_zone,
            'A Preferred Contact': zone.get('a_preferred', ''),
            'B Preferred Contact': zone.get('b_preferred', '')
        }
        
        # Add the formatted zone to the list
        dm32_zones.append(dm32_zone)
    
    # Return the list of DM32-formatted zones
    return dm32_zones


def format_contacts_for_dm32(contacts):
    """
    Format contacts/talk groups for DM32 CSV output
    Takes a list of contact dictionaries and converts to DM32 contact format
    """
    
    # Create an empty list to store DM32-formatted contacts
    dm32_contacts = []
    
    # Loop through each contact with its index (starting at 1, not 0)
    for idx, contact in enumerate(contacts, 1):
        # Create a dictionary with DM32 contact columns
        dm32_contact = {
            'No.': idx,
            'Contact Name': contact['name'],
            'Call Type': contact.get('call_type', 'Group Call'),
            'DMR ID': contact.get('talk_group', ''),
            'Receive Tone': '0'
        }
        
        # Add the formatted contact to the list
        dm32_contacts.append(dm32_contact)
    
    # Return the list of DM32-formatted contacts
    return dm32_contacts


def format_group_lists_for_dm32(group_lists):
    """
    Format RX group lists for DM32 CSV output
    Takes a list of group list dictionaries and converts to DM32 format
    """
    
    # Create an empty list to store DM32-formatted group lists
    dm32_group_lists = []
    
    # Loop through each group list with its index (starting at 1, not 0)
    for idx, group_list in enumerate(group_lists, 1):
        # Join all contacts in the group list with commas
        contacts_str = ','.join(group_list.get('contacts', []))
        
        # Create a dictionary with DM32 group list columns
        dm32_group_list = {
            'No.': idx,
            'Group List Name': group_list['name'],
            'Group List': contacts_str
        }
        
        # Add the formatted group list to the list
        dm32_group_lists.append(dm32_group_list)
    
    # Return the list of DM32-formatted group lists
    return dm32_group_lists
