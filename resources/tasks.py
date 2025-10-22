"""
Background tasks using RQ (Redis Queue)
This module handles asynchronous tasks like sending emails
"""
import os
import sys
from time import sleep
from pathlib import Path

# Add parent directory to path to import email_service
sys.path.insert(0, str(Path(__file__).parent.parent))
from email_service import email_service


def send_user_registration_email(email, name, username, api_title="Stores REST API"):
    """
    Background task to send welcome email to new users using HTML template
    
    Args:
        email (str): User's email address
        name (str): User's name for personalization
        username (str): User's username
        api_title (str): Application title for email content
    
    Returns:
        dict: Status of email sending operation
    """
    return email_service.send_welcome_email(email, name or username, username)


def send_password_reset_email(email, name, reset_token):
    """
    Background task to send password reset email using HTML template
    
    Args:
        email (str): User's email address
        name (str): User's name
        reset_token (str): Password reset token
    
    Returns:
        dict: Status of email sending operation
    """
    return email_service.send_password_reset_email(email, name, reset_token)


# Example of a long-running task
def generate_report(user_id, report_type):
    """
    Background task to generate user reports
    
    Args:
        user_id (int): User ID requesting the report
        report_type (str): Type of report to generate
    
    Returns:
        dict: Report generation status
    """
    # Simulate long-running task
    sleep(5)
    
    return {
        "success": True,
        "user_id": user_id,
        "report_type": report_type,
        "message": f"Report {report_type} generated for user {user_id}"
    }
