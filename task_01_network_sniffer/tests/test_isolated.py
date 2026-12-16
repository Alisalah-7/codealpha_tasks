import unittest
from struct import pack
from isolated import validate, MESSAGE


class CaptureContract(unittest.TestCase):
    def setUp(self):
        host = bytes([127, 0, 0, 1])
        self.packet = (pack('!BBHHHBBH', 69, 0, 47, 1, 0, 64, 17, 0)
                       + host + host + pack('!HHHH', 40000, 41000, 27, 0) + MESSAGE)

    def test_fixed_packet(self):
        self.assertEqual(validate(self.packet, 40000, 41000)['payload'], 19)

    def test_reject_mismatch(self):
        for packet in (self.packet[:-1], self.packet[:-1]+b'!', self.packet[:12]+b'X'+self.packet[13:]):
            self.assertRaises(ValueError, validate, packet, 40000, 41000)
        self.assertRaises(ValueError, validate, self.packet, 41000, 40000)
