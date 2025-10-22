"""
Test script for HTML email templates
Run this to send test emails and verify the templates
"""
import os
from dotenv import load_dotenv
from email_service import email_service

# Load environment variables
load_dotenv()

def test_welcome_email():
    """Test welcome email with HTML template"""
    print("\n📧 Testing Welcome Email...")
    print("-" * 50)
    
    result = email_service.send_welcome_email(
        user_email="test@example.com",  # Change to your email
        user_name="John Doe",
        username="johndoe123"
    )
    
    if result['success']:
        print("✅ Welcome email sent successfully!")
        print(f"   Message: {result['message']}")
    else:
        print("❌ Failed to send welcome email")
        print(f"   Error: {result['message']}")
    
    return result

def test_password_reset_email():
    """Test password reset email with HTML template"""
    print("\n🔐 Testing Password Reset Email...")
    print("-" * 50)
    
    result = email_service.send_password_reset_email(
        user_email="test@example.com",  # Change to your email
        user_name="John Doe",
        reset_token="ABC123XYZ789"
    )
    
    if result['success']:
        print("✅ Password reset email sent successfully!")
        print(f"   Message: {result['message']}")
    else:
        print("❌ Failed to send password reset email")
        print(f"   Error: {result['message']}")
    
    return result

def test_notification_email():
    """Test notification email with HTML template"""
    print("\n📬 Testing Notification Email...")
    print("-" * 50)
    
    result = email_service.send_notification_email(
        user_email="test@example.com",  # Change to your email
        user_name="John Doe",
        subject="New Order Received",
        message="Thank you for your order! We're processing it now.",
        details="<p><strong>Order ID:</strong> #12345</p><p><strong>Total:</strong> $99.99</p>"
    )
    
    if result['success']:
        print("✅ Notification email sent successfully!")
        print(f"   Message: {result['message']}")
    else:
        print("❌ Failed to send notification email")
        print(f"   Error: {result['message']}")
    
    return result

def main():
    """Run all email tests"""
    print("\n" + "="*50)
    print("   HTML EMAIL TEMPLATE TESTS")
    print("="*50)
    
    # Check Mailgun configuration
    if not os.getenv('MAILGUN_API_KEY') or not os.getenv('MAILGUN_DOMAIN'):
        print("\n❌ ERROR: Mailgun credentials not configured!")
        print("   Please set MAILGUN_API_KEY and MAILGUN_DOMAIN in .env file")
        return
    
    print(f"\n✅ Mailgun configured:")
    print(f"   Domain: {os.getenv('MAILGUN_DOMAIN')}")
    print(f"   API URL: {os.getenv('API_URL', 'http://localhost:5000')}")
    
    # Run tests
    test_welcome_email()
    test_password_reset_email()
    test_notification_email()
    
    print("\n" + "="*50)
    print("   TESTS COMPLETED")
    print("="*50 + "\n")

if __name__ == "__main__":
    main()
