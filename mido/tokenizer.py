# SPDX-FileCopyrightText: 2017 Ole Martin Bjorndalen <ombdalen@gmail.com>
#
# SPDX-License-Identifier: MIT

from collections import deque
from numbers import Integral

from .messages.specs import SPEC_BY_STATUS, SYSEX_END, SYSEX_START


class Tokenizer:
    """
    Splits a MIDI byte stream into messages.
    """
    def __init__(self, data=None):
        """Create a new decoder."""

        self._status = 0
        self._bytes = []
        self._messages = deque()
        self._datalen = 0

        if data is not None:
            self.feed(data)

    def _feed_status_byte(self, status):
        """Handle a status byte in the MIDI stream.
    
        This method processes status bytes (>=128) and prepares the tokenizer
        to receive the appropriate number of data bytes based on the message type.
        """
        # Handle SYSEX messages
        if status == SYSEX_START:
            # Start a new SYSEX message
            self._status = status
            self._bytes = [status]
            self._len = float('inf')  # SYSEX messages have variable length
            return
        elif status == SYSEX_END:
            # End a SYSEX message if one is in progress
            if self._status == SYSEX_START:
                self._bytes.append(status)
                self._messages.append(self._bytes)
                self._status = 0
            return
    
        # Look up the spec for this status byte
        spec = SPEC_BY_STATUS.get(status)
        if spec:
            # Start a new message
            self._status = status
            self._bytes = [status]
            self._len = spec['length'] - 1  # -1 because status byte is already counted
        else:
            # Ignore unrecognized status bytes
            pass
    def _feed_data_byte(self, byte):
        if self._status:
            self._bytes.append(byte)
            if len(self._bytes) == self._len:
                # Complete message.
                self._messages.append(self._bytes)
                self._status = 0
        else:
            # Ignore stray data byte.
            pass

    def feed_byte(self, byte):
        """Feed MIDI byte to the decoder.

        Takes an int in range [0..255].
        """
        if not isinstance(byte, Integral):
            raise TypeError('message byte must be integer')

        if 0 <= byte <= 255:
            if byte <= 127:
                return self._feed_data_byte(byte)
            else:
                return self._feed_status_byte(byte)
        else:
            raise ValueError(f'invalid byte value {byte!r}')

    def feed(self, data):
        """Feed MIDI bytes to the decoder.

        Takes an iterable of ints in in range [0..255].
        """
        for byte in data:
            self.feed_byte(byte)

    def __len__(self):
        return len(self._messages)

    def __iter__(self):
        """Yield messages that have been parsed so far."""
        while len(self._messages):
            yield self._messages.popleft()
