"""
DUN-14 (GTIN-14) Code Generator Module

This module implements the official GS1 standard for generating DUN-14 codes
from EAN-13 universal product codes. DUN-14 codes are used to identify
shipping containers and packaging units.

Author: Generated for Mercado Libre packaging requirements
"""


def validate_ean13(code: str) -> bool:
    """
    Validate that the input is a valid 13-digit EAN-13 code.
    
    Args:
        code: String representing the EAN-13 code
        
    Returns:
        True if valid, False otherwise
    """
    # Check if it's exactly 13 digits
    if not code or len(code) != 13:
        return False
    
    # Check if all characters are digits
    if not code.isdigit():
        return False
    
    return True


def calculate_check_digit(digits: str) -> int:
    """
    Calculate the check digit using the GS1 Modulo 10 algorithm.
    
    The algorithm:
    1. Assign alternating weights (3, 1) from right to left
    2. Multiply each digit by its weight and sum all products
    3. Find the nearest higher multiple of 10
    4. Subtract the sum from that multiple (result % 10)
    
    Args:
        digits: String of 13 digits (without check digit)
        
    Returns:
        Integer check digit (0-9)
    """
    if not digits or len(digits) != 13:
        raise ValueError(f"Expected 13 digits, got {len(digits) if digits else 0}")
    
    total = 0
    # Process from right to left, alternating weights 3 and 1
    for i, digit in enumerate(reversed(digits)):
        weight = 3 if i % 2 == 0 else 1
        total += int(digit) * weight
    
    # Calculate check digit: (nearest_multiple_of_10 - total) % 10
    check_digit = (10 - (total % 10)) % 10
    
    return check_digit


def generate_dun14(ean13: str, packaging_level: int = 1) -> str:
    """
    Generate a DUN-14 code from an EAN-13 code.
    
    DUN-14 Structure (14 digits):
    - Digit 1: Packaging level indicator (1-8)
    - Digits 2-13: First 12 digits of EAN-13 (original check digit removed)
    - Digit 14: New check digit calculated via Modulo 10
    
    Args:
        ean13: Valid 13-digit EAN-13 code
        packaging_level: Packaging level (1-8), default is 1 for primary boxes
        
    Returns:
        14-digit DUN-14 code as string
        
    Raises:
        ValueError: If EAN-13 is invalid or packaging_level is out of range
    """
    # Validate input
    if not validate_ean13(ean13):
        raise ValueError(f"Invalid EAN-13 code: {ean13}. Must be 13 digits.")
    
    if not (1 <= packaging_level <= 8):
        raise ValueError(f"Packaging level must be between 1 and 8, got {packaging_level}")
    
    # Build the 13-digit base: packaging_level + first 12 digits of EAN-13
    base_13_digits = str(packaging_level) + ean13[:12]
    
    # Calculate check digit
    check_digit = calculate_check_digit(base_13_digits)
    
    # Construct final DUN-14 code
    dun14 = base_13_digits + str(check_digit)
    
    return dun14


def format_dun14_breakdown(dun14: str) -> dict:
    """
    Break down a DUN-14 code into its components for display.
    
    Args:
        dun14: 14-digit DUN-14 code
        
    Returns:
        Dictionary with components: packaging_level, base_code, check_digit
    """
    if len(dun14) != 14:
        raise ValueError(f"Invalid DUN-14 code: must be 14 digits, got {len(dun14)}")
    
    return {
        'packaging_level': dun14[0],
        'base_code': dun14[1:13],
        'check_digit': dun14[13],
        'full_code': dun14
    }


# Test examples from PDF if run directly
if __name__ == "__main__":
    print("DUN-14 Generator - Testing with PDF examples\n")
    print("=" * 60)
    
    # Test cases from the PDF documentation
    test_cases = [
        ('0704537460138', 4, '10704537460135'),
        ('0616050592565', 2, '10616050592562'),
        ('0616050592688', 28, '10616050592685'),
        ('0616050592671', 14, '10616050592678'),
    ]
    
    all_passed = True
    for ean13, pieces, expected_dun14 in test_cases:
        result = generate_dun14(ean13)
        passed = result == expected_dun14
        all_passed = all_passed and passed
        
        status = '✓' if passed else '✗'
        print(f"{status} EAN-13: {ean13} ({pieces} pzs)")
        print(f"  Generated: {result}")
        print(f"  Expected:  {expected_dun14}")
        
        if passed:
            breakdown = format_dun14_breakdown(result)
            print(f"  Breakdown: [{breakdown['packaging_level']}] + [{breakdown['base_code']}] + [{breakdown['check_digit']}]")
        print()
    
    print("=" * 60)
    if all_passed:
        print("✓ All tests passed!")
    else:
        print("✗ Some tests failed!")
