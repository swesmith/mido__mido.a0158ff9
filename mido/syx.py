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
    with open(filename, 'rb') as infile:
        data = infile.read()

    if len(data) == 0:
        # Empty file.
        return []

    parser = Parser()

    if data[0] == 240:
        # Binary format.
        parser.feed(data)
    else:
        text = data.decode('latin1')
        data = bytearray.fromhex(re.sub(r'\s', ' ', text))
        parser.feed(data)

    return [msg for msg in parser if msg.type == 'sysex']


def write_syx_file(filename, messages, plaintext=False):
    """Write sysex messages to a SYX file.

    Messages other than sysex will be skipped.

    By default this will write the binary format.  Pass
    ``plaintext=True`` to write the plain text format (hex encoded
    ASCII text).
    """
    sysex_messages = [msg for msg in messages if msg.type == 'sysex']
    
    if not sysex_messages:
        # No sysex messages to write
        with open(filename, 'wb') as outfile:
            pass
        return
    
    # Collect all sysex data
    data = bytearray()
    for msg in sysex_messages:
        data.extend(msg.data)
    
    # Write to file
    with open(filename, 'wb') as outfile:
        if plaintext:
            # Convert to hex text format
            hex_text = ' '.join(f'{byte:02X}' for byte in data)
            outfile.write(hex_text.encode('ascii'))
        else:
            # Write binary format
            outfile.write(data)