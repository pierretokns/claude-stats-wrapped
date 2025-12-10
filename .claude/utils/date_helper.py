#!/usr/bin/env python3
"""
Date helper utilities for Claude Code tools
"""

from datetime import datetime

def get_current_year():
    """Get the current year as an integer"""
    return datetime.now().year

def get_year_label():
    """Get the current year as a string"""
    return str(get_current_year())

def get_previous_year():
    """Get the previous year as an integer"""
    return get_current_year() - 1

def is_leap_year(year=None):
    """Check if a year is a leap year"""
    if year is None:
        year = get_current_year()
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)