# SPDX-FileCopyrightText: 2016 Ole Martin Bjorndalen <ombdalen@gmail.com>
#
# SPDX-License-Identifier: MIT

from numbers import Integral, Real

from .specs import (
    MAX_PITCHWHEEL,
    MAX_SONGPOS,
    MIN_PITCHWHEEL,
    MIN_SONGPOS,
    SPEC_BY_TYPE,
)


def check_type(type_):
    if type_ not in SPEC_BY_TYPE:
        raise ValueError(f'invalid message type {type_!r}')


def check_channel(channel):
    if not isinstance(channel, Integral):
        raise TypeError('channel must be int')
    elif not 0 <= channel <= 15:
        raise ValueError('channel must be in range 0..15')


def check_pos(pos):
    if not isinstance(pos, Integral):
        raise TypeError('song pos must be int')
    elif not MIN_SONGPOS <= pos <= MAX_SONGPOS:
        raise ValueError('song pos must be in range {}..{}'.format(
                         MIN_SONGPOS, MAX_SONGPOS))


def check_pitch(pitch):
    if not isinstance(pitch, Integral):
        raise TypeError('pitchwheel value must be int')
    elif not MIN_PITCHWHEEL < pitch < MAX_PITCHWHEEL:
        raise ValueError('pitchwheel value must be in range {}..{}'.format(
                         MIN_PITCHWHEEL + 1, MAX_PITCHWHEEL - 1))


def check_data(data_bytes):
    for byte in data_bytes:
        check_data_byte(byte)


def check_frame_type(value):
    if not isinstance(value, Integral):
        raise TypeError('frame_type must be int')
    elif not 0 <= value <= 7:
        raise ValueError('frame_type must be in range 0..7')


def check_frame_value(value):
    if not isinstance(value, Integral):
        raise TypeError('frame_value must be int')
    elif not 0 <= value <= 15:
        raise ValueError('frame_value must be in range 0..15')


def check_data_byte(value):
    if not isinstance(value, Integral):
        raise TypeError('data byte must be int')
    elif not 0 <= value <= 127:
        raise ValueError('data byte must be in range 0..127')


def check_time(time):
    if not isinstance(time, int):
        raise TypeError('time must be int or float')


_CHECKS = {
    'channel': check_channel,
    'control': check_data_byte,
    'data': check_data,
    'frame_type': check_frame_type,
    'frame_value': check_frame_value,
    'note': check_data_byte,
    'pitch': check_pitch,
    'pos': check_pos,
    'program': check_data_byte,
    'song': check_data_byte,
    'time': check_time,
    'type': check_type,
    'value': check_data_byte,
    'velocity': check_data_byte,
}


def check_value(name, value):
    _CHECKS[name](value)


def check_msgdict(msgdict):
    """Check if a message dict is valid.
    
    Raises TypeError or ValueError if invalid.
    """
    if not isinstance(msgdict, dict):
        raise TypeError('message must be a dict')
    
    if 'type' not in msgdict:
        raise ValueError('message dict must contain "type" field')
    
    type_ = msgdict['type']
    check_type(type_)
    
    spec = SPEC_BY_TYPE[type_]
    
    # Check required attributes
    for name in spec.get('required_attributes', []):
        if name not in msgdict:
            raise ValueError(f'message type {type_!r} requires attribute {name!r}')
        check_value(name, msgdict[name])
    
    # Check optional attributes
    for name, value in msgdict.items():
        if name == 'type':
            continue
        elif name in _CHECKS:
            check_value(name, value)
        elif name not in spec.get('optional_attributes', []):
            raise ValueError(f'message type {type_!r} does not allow attribute {name!r}')