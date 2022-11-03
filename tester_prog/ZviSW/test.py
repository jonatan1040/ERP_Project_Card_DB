import struct
import binascii

if __name__ == '__main__':
    values = (1, b'ab', 2.7)
    'Original values:', values

    endianness = [
        ('@', 'native, native'),
        ('=', 'native, standard'),
        ('<', 'little-endian'),
        ('>', 'big-endian'),
        ('!', 'network'),
    ]

    for code, name in endianness:
        packed_data = struct.pack(code +'i2sf',*values)
        print('Uses           :', packed_data.__len__(), 'bytes')
        print('Packed Value   :', binascii.hexlify(packed_data))
