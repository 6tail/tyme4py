# -*- coding:utf-8 -*-
from __future__ import annotations

from abc import ABC, abstractmethod
from math import floor
from typing import TYPE_CHECKING, List, Union

from tyme4py import AbstractTyme, AbstractCulture

if TYPE_CHECKING:
    from tyme4py.culture import Week


class YearUnit(AbstractTyme, ABC):
    """年"""

    def __init__(self, year: int):
        self._year = year

    def get_year(self) -> int:
        return self._year

    def get_compare_index(self) -> int:
        """用于比较大小的索引"""
        return self._year * 10000

    def is_before(self, target: YearUnit) -> bool:
        """
        是否在指定时间之前
        :param target: 目标
        :return: true/false
        """
        return self.get_compare_index() < target.get_compare_index()

    def is_after(self, target: YearUnit) -> bool:
        """
        是否在指定时间之后
        :param target: 目标
        :return: true/false
        """
        return self.get_compare_index() > target.get_compare_index()


class MonthUnit(YearUnit, ABC):
    """月"""

    def __init__(self, year: int, month: int):
        super().__init__(year)
        self._month = month

    def get_month(self) -> int:
        return self._month

    def get_compare_index(self) -> int:
        return super().get_compare_index() + (self._month * 2 if self._month > 0 else 1 - self._month * 2) * 100


class MonthUnitValue(MonthUnit):

    def get_name(self) -> str:
        return f'{self._month}月'

    def next(self, n: int) -> MonthUnitValue:
        return MonthUnitValue(self._year, self._month + n)


class DayUnit(MonthUnit, ABC):
    """日"""

    def __init__(self, year: int, month: int, day: int):
        super().__init__(year, month)
        self._day = day

    def get_day(self) -> int:
        return self._day

    def get_compare_index(self) -> int:
        return super().get_compare_index() + self._day


class SecondUnit(DayUnit, ABC):
    """秒"""

    def __init__(self, year: int, month: int, day: int, hour: int, minute: int, second: int):
        super().__init__(year, month, day)
        self._hour = hour
        self._minute = minute
        self._second = second

    def get_hour(self) -> int:
        return self._hour

    def get_minute(self) -> int:
        return self._minute

    def get_second(self) -> int:
        return self._second

    def get_seconds_in_day(self) -> int:
        """当天秒数"""
        return self._hour * 3600 + self._minute * 60 + self._second

    def get_compare_index(self) -> int:
        return super().get_compare_index() * 86400 + self.get_seconds_in_day()

    @staticmethod
    def validate(year: int, month: int, day: int, hour: int, minute: int, second: int) -> None:
        AbstractCulture.validate_range(hour, 0, 23, 'hour')
        AbstractCulture.validate_range(minute, 0, 59, 'minute')
        AbstractCulture.validate_range(second, 0, 59, 'second')


class _SecondUnit(SecondUnit):

    def get_name(self) -> str:
        return ''

    def next(self, n: int) -> _SecondUnit:
        return self


class WeekUnit(MonthUnit, ABC):
    """周"""

    NAMES: List[str] = ['第一周', '第二周', '第三周', '第四周', '第五周', '第六周']
    """名称"""

    def __init__(self, year: int, month: int, index: int, start: int):
        super().__init__(year, month)
        self._index = index
        self._start = start

    def get_index(self) -> int:
        return self._index

    def get_start(self) -> int:
        return self._start

    @staticmethod
    def validate(year: int, month: int, index: int, start: int) -> None:
        AbstractCulture.validate_range(index, 0, 5, 'week index')
        AbstractCulture.validate_range(start, 0, 6, 'week start')


class AbstractYear(YearUnit, ABC):
    """抽象年"""

    def __init__(self, year: int):
        super().__init__(year)

    def get_leap_month(self) -> int:
        """
        闰月
        :return: 闰月数字，1代表闰1月，0代表无闰月
        """
        return 0

    def get_month_count(self) -> int:
        """
        月数
        :return: 月数
        """
        return 12 if self.get_leap_month() < 1 else 13

    def get_name(self) -> str:
        return f"{self._year}年"

    @abstractmethod
    def next(self, n: int) -> Union[AbstractYear, None]:
        pass


class AbstractTraditionalYear(AbstractYear, ABC):
    """传统年抽象"""

    def __init__(self, year: int):
        super().__init__(year)

    def get_sixty_cycle(self):
        from tyme4py.sixtycycle import SixtyCycle
        return SixtyCycle(self._year - 4)

    def get_twenty(self):
        from tyme4py.culture import Twenty
        return Twenty(floor((self._year - 1864) / 20))

    def get_nine_star(self):
        from tyme4py.culture.star.nine import NineStar
        return NineStar(63 + self.get_twenty().get_sixty().get_index() * 3 - self.get_sixty_cycle().get_index())

    def get_jupiter_direction(self):
        from tyme4py.culture import Direction
        return Direction([0, 7, 7, 2, 3, 3, 8, 1, 1, 6, 0, 0][self.get_sixty_cycle().get_earth_branch().get_index()])


class AbstractDay(DayUnit, ABC):
    """抽象日"""

    def __init__(self, year: int, month: int, day: int):
        super().__init__(year, month, day)

    @abstractmethod
    def get_week(self) -> Week:
        pass


class AbstractMonth(MonthUnit, ABC):
    """抽象月"""

    def __init__(self, year: int, month: int):
        super().__init__(year, month)

    def get_month_value(self) -> int:
        return self._month

    def get_week_count(self, start: int) -> int:
        return (self.index_of(self.get_first_day().get_week().get_index() - start, 7) + self.get_day_count() + 6) // 7

    def get_day_count(self) -> int:
        raise NotImplementedError

    def get_first_day(self) -> AbstractDay:
        raise NotImplementedError

    def get_abstract_year(self) -> AbstractYear:
        raise NotImplementedError

    def __str__(self) -> str:
        return f"{self.get_abstract_year()}{self.get_name()}"


class AbstractLeapMonth(AbstractMonth, ABC):
    """支持闰月的月份抽象"""

    def __init__(self, year: int, month: int):
        super().__init__(year, abs(month))
        self._leap = month < 0

    def is_leap(self) -> bool:
        return self._leap

    def get_month_value(self) -> int:
        return -self._month if self._leap else self._month

    def get_index_in_year(self) -> int:
        index: int = self._month - 1
        if self._leap:
            index += 1
        else:
            leap_month: int = self.get_abstract_year().get_leap_month()
            if leap_month > 0 and self._month > leap_month:
                index += 1
        return index

    def next(self, n: int) -> AbstractLeapMonth:
        y: int = self._year
        m: int = self.get_month_value()
        if n != 0:
            i: int = self.get_index_in_year() + 1 + n
            ay: AbstractYear = self.get_abstract_year()
            if n > 0:
                month_count: int = ay.get_month_count()
                while i > month_count:
                    i -= month_count
                    ay = ay.next(1)
                    month_count = ay.get_month_count()
            else:
                while i <= 0:
                    ay = ay.next(-1)
                    i += ay.get_month_count()
            leap: bool = False
            leap_month: int = ay.get_leap_month()
            if leap_month > 0:
                if i == leap_month + 1:
                    leap = True
                if i > leap_month:
                    i -= 1
            y = ay.get_year()
            m = -i if leap else i
        return _AbstractLeapMonthUnit(y, m)


class _AbstractLeapMonthUnit(AbstractLeapMonth):

    def get_name(self) -> str:
        raise NotImplementedError


class AbstractWeek(WeekUnit, ABC):
    """抽象周"""

    def __init__(self, year: int, month: int, index: int, start: int):
        super().__init__(year, month, index, start)

    def get_abstract_month(self) -> AbstractMonth:
        raise NotImplementedError

    def next(self, n: int) -> AbstractWeek:
        d: int = self._index + n
        m: AbstractMonth = self.get_abstract_month()
        if n > 0:
            week_count: int = m.get_week_count(self._start)
            while d >= week_count:
                d -= week_count
                m = m.next(1)
                if m.get_first_day().get_week().get_index() != self._start:
                    d += 1
                week_count = m.get_week_count(self._start)
        elif n < 0:
            while d < 0:
                if m.get_first_day().get_week().get_index() != self._start:
                    d -= 1
                m = m.next(-1)
                d += m.get_week_count(self._start)
        return _AbstractWeekUnit(m.get_year(), m.get_month_value(), d, self._start)

    def __str__(self) -> str:
        return f"{self.get_abstract_month()}{self.get_name()}"


class _AbstractWeekUnit(AbstractWeek):

    def get_name(self) -> str:
        raise NotImplementedError
