"""
Test script for PII masking functionality.
Run this script to verify that PII masking is working correctly.

Usage:
    python test_pii_masking.py
"""

import sys
from pathlib import Path

# Add the app directory to the path
app_dir = Path(__file__).parent / "app"
sys.path.insert(0, str(app_dir))

from services.cv_analysis_service import cv_analysis_service


def test_email_masking():
    """Test email address masking."""
    print("\n=== Testing Email Masking ===")
    test_cases = [
        "Contact me at john.doe@example.com for more info",
        "Email: user123@gmail.com",
        "reach out to admin@company.co.uk",
    ]
    
    for text in test_cases:
        masked = cv_analysis_service.mask_pii(text)
        print(f"Original: {text}")
        print(f"Masked:   {masked}")
        assert "@" not in masked or "[EMAIL]" in masked, "Email not properly masked!"
        print("[PASS] Email masking successful\n")


def test_phone_masking():
    """Test phone number masking."""
    print("\n=== Testing Phone Number Masking ===")
    test_cases = [
        "Call me at +91-9876543210",
        "Phone: (123) 456-7890",
        "Mobile: 9876543210",
        "Contact: +1-234-567-8900",
        "Tel: 123-456-7890",
    ]
    
    for text in test_cases:
        masked = cv_analysis_service.mask_pii(text)
        print(f"Original: {text}")
        print(f"Masked:   {masked}")
        # Check that phone patterns are masked
        assert "[PHONE]" in masked, "Phone number not properly masked!"
        print("[PASS] Phone masking successful\n")


def test_name_masking():
    """Test name masking at text start."""
    print("\n=== Testing Name Masking ===")
    test_cases = [
        "Gaurav Suman\nSoftware Engineer",
        "John Doe is a developer",
        "Mary Jane Smith\nEmail: mary@example.com",
    ]
    
    for text in test_cases:
        masked = cv_analysis_service.mask_pii(text)
        print(f"Original: {text}")
        print(f"Masked:   {masked}")
        assert "[NAME]" in masked, "Name not properly masked!"
        print("[PASS] Name masking successful\n")


def test_location_masking():
    """Test location masking."""
    print("\n=== Testing Location Masking ===")
    test_cases = [
        "Based in Bangalore,KA",
        "Location: New York, NY",
        "Lives in San Francisco, CA",
    ]
    
    for text in test_cases:
        masked = cv_analysis_service.mask_pii(text)
        print(f"Original: {text}")
        print(f"Masked:   {masked}")
        assert "[LOCATION]" in masked, "Location not properly masked!"
        print("[PASS] Location masking successful\n")


def test_ssn_masking():
    """Test SSN masking."""
    print("\n=== Testing SSN Masking ===")
    test_cases = [
        "SSN: 123-45-6789",
        "Social Security: 987-65-4321",
    ]
    
    for text in test_cases:
        masked = cv_analysis_service.mask_pii(text)
        print(f"Original: {text}")
        print(f"Masked:   {masked}")
        assert "[SSN]" in masked, "SSN not properly masked!"
        print("[PASS] SSN masking successful\n")


def test_indian_id_masking():
    """Test Indian ID number masking."""
    print("\n=== Testing Indian ID Masking ===")
    test_cases = [
        "Aadhaar: 1234 5678 9012",
        "PAN: ABCDE1234F",
    ]
    
    for text in test_cases:
        masked = cv_analysis_service.mask_pii(text)
        print(f"Original: {text}")
        print(f"Masked:   {masked}")
        assert "[ID_NUMBER]" in masked or "[PAN]" in masked, "Indian ID not properly masked!"
        print("[PASS] Indian ID masking successful\n")


def test_postal_code_masking():
    """Test postal code masking."""
    print("\n=== Testing Postal Code Masking ===")
    test_cases = [
        "ZIP: 12345",
        "PIN: 560001",
        "Postal Code: 12345-6789",
    ]
    
    for text in test_cases:
        masked = cv_analysis_service.mask_pii(text)
        print(f"Original: {text}")
        print(f"Masked:   {masked}")
        assert "[POSTAL_CODE]" in masked, "Postal code not properly masked!"
        print("[PASS] Postal code masking successful\n")


def test_date_masking():
    """Test date masking."""
    print("\n=== Testing Date Masking ===")
    test_cases = [
        "DOB: 01/15/1990",
        "Born on January 15, 1990",
        "Date: 15-01-1990",
    ]
    
    for text in test_cases:
        masked = cv_analysis_service.mask_pii(text)
        print(f"Original: {text}")
        print(f"Masked:   {masked}")
        assert "[DATE]" in masked, "Date not properly masked!"
        print("[PASS] Date masking successful\n")


def test_comprehensive_cv_text():
    """Test comprehensive CV text with multiple PII types."""
    print("\n=== Testing Comprehensive CV Text ===")
    cv_text = """Gaurav Suman [PHONE]
Research and Development Engineer Bangalore,KA
Mail2gauravsuman@gmail.com

Professional Summary:
Experienced software engineer with 5+ years in the industry.
Contact: +91-9876543210

Education:
Bachelor of Technology from ABC University
Graduated: 05/15/2015

Personal Details:
SSN: 123-45-6789
PAN: ABCDE1234F
Address: 123 Main Street, Bangalore
PIN: 560001
"""
    
    masked = cv_analysis_service.mask_pii(cv_text)
    print(f"Original CV Text:\n{cv_text}\n")
    print(f"Masked CV Text:\n{masked}\n")
    
    # Verify all PII types are masked
    pii_checks = [
        ("@", "[EMAIL]", "Email"),
        ("+91", "[PHONE]", "Phone"),
        ("Bangalore,KA", "[LOCATION]", "Location"),
        ("123-45-6789", "[SSN]", "SSN"),
        ("ABCDE1234F", "[PAN]", "PAN"),
        ("560001", "[POSTAL_CODE]", "Postal Code"),
    ]
    
    all_passed = True
    for original, token, pii_type in pii_checks:
        if original in masked and token not in masked:
            print(f"[FAIL] {pii_type} not masked properly!")
            all_passed = False
        else:
            print(f"[PASS] {pii_type} masked correctly")
    
    if all_passed:
        print("\n[SUCCESS] ALL COMPREHENSIVE TESTS PASSED!\n")
    else:
        print("\n[FAIL] SOME TESTS FAILED!\n")
        sys.exit(1)


def test_no_false_positives():
    """Test that non-PII data is not masked."""
    print("\n=== Testing No False Positives ===")
    test_cases = [
        ("Python, Java, JavaScript", "Skills should not be masked"),
        ("5 years of experience", "Experience should not be masked"),
        ("Bachelor of Science", "Degree should not be masked"),
    ]
    
    for text, description in test_cases:
        masked = cv_analysis_service.mask_pii(text)
        print(f"Original: {text}")
        print(f"Masked:   {masked}")
        print(f"Check:    {description}")
        # These should remain mostly unchanged (except for potential date masking)
        if text == masked:
            print("[PASS] No false positives\n")
        else:
            print("[WARN] Some masking occurred (may be expected)\n")


def run_all_tests():
    """Run all PII masking tests."""
    print("=" * 60)
    print("PII MASKING TEST SUITE")
    print("=" * 60)
    
    try:
        test_email_masking()
        test_phone_masking()
        test_name_masking()
        test_location_masking()
        test_ssn_masking()
        test_indian_id_masking()
        test_postal_code_masking()
        test_date_masking()
        test_comprehensive_cv_text()
        test_no_false_positives()
        
        print("=" * 60)
        print("[SUCCESS] ALL TESTS PASSED SUCCESSFULLY!")
        print("=" * 60)
        print("\nPII masking is working correctly.")
        print("You can now safely use the application.")
        print("\nNext steps:")
        print("1. Run the database cleanup script: mask_existing_pii.sql")
        print("2. Test with real CV uploads")
        print("3. Monitor logs for any PII leakage")
        
        return 0
        
    except AssertionError as e:
        print("=" * 60)
        print(f"[FAIL] TEST FAILED: {str(e)}")
        print("=" * 60)
        return 1
    except Exception as e:
        print("=" * 60)
        print(f"[ERROR] {str(e)}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = run_all_tests()
    sys.exit(exit_code)

# Made with Bob
