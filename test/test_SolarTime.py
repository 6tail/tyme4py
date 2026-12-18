# -*- coding:utf-8 -*-
import unittest

from tyme4py.solar import SolarTime


class TestSolarTime(unittest.TestCase):
    def test0(self):
        time: SolarTime = SolarTime(2023, 1, 1, 13, 5, 20)
        assert time.get_name() == '13:05:20'
        assert time.next(-21).get_name() == '13:04:59'
        assert time.next(41).get_name() == '13:06:01'

    def test1(self):
        time: SolarTime = SolarTime(2020, 1, 1, 0, 0, 0)
        target: SolarTime = time.next(-90000)
        assert target.__str__() == '2019年12月30日 23:00:00'
        assert target.subtract(time) == -90000
        assert time.subtract(target) == 90000
        assert time.next(90000).__str__() == '2020年1月2日 01:00:00'

    def test2(self):
        time: SolarTime = SolarTime(1883, 10, 8, 23, 30, 0)
        assert time.get_term().get_name() == '寒露'
        assert time.get_lunar_hour().get_eight_char().get_month().get_name() == '壬戌'
