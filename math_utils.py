"""
Math Utils Module

This module provides functionality for math_utils.
"""

def calculate_sum(a, b):
    """
    Calculate Sum.
    """
    return a + b

def calculate_product(a, b):
    """
    Calculate Product.
    """
    result = a * b
    return result

class MathHelper:
    def divide(self, a, b):
        """
        Divide.
        """
        if b == 0:
            return None
        return a / b
    
    def multiply(self, a, b):
        """
        Multiply.
        """
        return a * b

def process_data(data):
    """
    Process Data.
    """
    results = []
    for item in data:
        if item > 0:
            results.append(item * 2)
    return results
