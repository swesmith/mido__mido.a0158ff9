# SPDX-FileCopyrightText: 2014 Ole Martin Bjorndalen <ombdalen@gmail.com>
#
# SPDX-License-Identifier: MIT

"""
Read and write SYX file format
"""
import re

from .parser import Parser


def read_syx_file(filename):
    """Read sysex messages from SYX file.

    Returns a list of sysex messages.

    This handles both the text (hexadecimal) and binary
    formats. Messages other than sysex will be ignored. Raises
    ValueError if file is plain text and byte is not a 2-digit hex
    number.
    """
    messages = []
    
    try:
        # First try to open as text file
        with open(filename, 'r') as infile:
            for line in infile:
                line = line.strip()
                if line:
                    # Check if line contains valid hex digits
                    if not re.match(r'^[0-9a-fA-F]+$', line):
                        raise ValueError('SYX file contains non-hex characters')
                    
                    # Convert hex string to bytes
                    if len(line) % 2 != 0:
                        raise ValueError('SYX file contains odd number of hex digits')
                    
                    byte_data = bytearray.fromhex(line)
                    if byte_data and byte_data[0] == 0xf0 and byte_data[-1] == 0xf7:
                        messages.append(Parser.parse_sysex(byte_data))
    except (UnicodeDecodeError, ValueError) as text_error:
        # If text parsing fails, try binary
        try:
            with open(filename, 'rb') as infile:
                data = infile.read()
                
                # Find all sysex messages (starting with F0, ending with F7)
                i = 0
                while i < len(data):
                    if data[i] == 0xf0:
                        start = i
                        i += 1
                        # Find the end of this message
                        while i < len(data) and data[i] != 0xf7:
                            i += 1
                        
                        if i < len(data) and data[i] == 0xf7:
                            # Found a complete sysex message
                            sysex_data = data[start:i+1]
                            messages.append(Parser.parse_sysex(sysex_data))
                    i += 1
        except Exception as binary_error:
            # If both methods fail, raise the original text error
            raise text_error
    
    return messages

def write_syx_file(filename, messages, plaintext=False):
    """Write sysex messages to a SYX file.

    Messages other than sysex will be skipped.

    By default this will write the binary format.  Pass
    ``plaintext=True`` to write the plain text format (hex encoded
    ASCII text).
    """
    messages = [m for m in messages if m.type == 'sysex']

    if plaintext:
        with open(filename, 'w') as outfile:
            for message in messages:
                outfile.write(message.hex())
                outfile.write('\n')
    else:
        with open(filename, 'wb') as outfile:
            for message in messages:
                outfile.write(message.bin())
