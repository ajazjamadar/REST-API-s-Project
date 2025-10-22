"""
Email service using Mailgun with HTML templates
Handles sending beautiful HTML emails with Jinja2 templates
"""
import os
import requests
from datetime import datetime
from jinja2 import Environment, FileSystemLoader, select_autoescape


class EmailService:
    """Service for sending HTML emails via Mailgun"""
    
    def __init__(self):
        """Initialize email service with Mailgun credentials"""
        self.api_key = os.getenv('MAILGUN_API_KEY')
        self.domain = os.getenv('MAILGUN_DOMAIN')
        self.api_url = f"https://api.mailgun.net/v3/{self.domain}/messages"
        self.from_email = f"{os.getenv('API_TITLE', 'Stores REST API')} <postmaster@{self.domain}>"
        
        # Setup Jinja2 template environment
        template_dir = os.path.join(os.path.dirname(__file__), '..', 'templates', 'emails')
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(['html', 'xml'])
        )
    
    def _send_email(self, to_email, subject, html_content, text_content=None):
        """
        Send email via Mailgun API
        
        Args:
            to_email (str): Recipient email address
            subject (str): Email subject
            html_content (str): HTML email body
            text_content (str, optional): Plain text fallback
        
        Returns:
            dict: Response from Mailgun API
        """
        if not self.api_key or not self.domain:
            return {
                "success": False,
                "message": "Mailgun credentials not configured"
            }
        
        data = {
            "from": self.from_email,
            "to": [to_email],
            "subject": subject,
            "html": html_content
        }
        
        # Add plain text version if provided
        if text_content:
            data["text"] = text_content
        
        try:
            response = requests.post(
                self.api_url,
                auth=("api", self.api_key),
                data=data,
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    "success": True,
                    "message": f"Email sent successfully to {to_email}",
                    "response": response.json()
                }
            else:
                return {
                    "success": False,
                    "message": f"Failed to send email: {response.status_code}",
                    "error": response.text
                }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "message": f"Error sending email: {str(e)}"
            }
    
    def send_welcome_email(self, user_email, user_name, username):
        """
        Send welcome email to new user with HTML template
        
        Args:
            user_email (str): User's email address
            user_name (str): User's display name
            username (str): User's username
        
        Returns:
            dict: Email sending result
        """
        template = self.env.get_template('welcome.html')
        
        # Prepare template variables
        context = {
            'app_name': os.getenv('API_TITLE', 'Stores REST API'),
            'user_name': user_name or username,
            'username': username,
            'email': user_email,
            'api_url': os.getenv('API_URL', 'http://localhost:5000'),
            'year': datetime.now().year
        }
        
        # Render HTML template
        html_content = template.render(**context)
        
        # Plain text fallback
        text_content = f"""
Hello {user_name or username}!

Welcome to {context['app_name']}!

Your account has been successfully created.

Account Details:
Username: {username}
Email: {user_email}

You can now:
- Create and manage stores
- Add and organize items
- Use tags to categorize items
- Access our complete RESTful API

Visit our API documentation: {context['api_url']}/swagger-ui

Best regards,
The {context['app_name']} Team
"""
        
        subject = f"Welcome to {context['app_name']}! 🎉"
        return self._send_email(user_email, subject, html_content, text_content)
    
    def send_password_reset_email(self, user_email, user_name, reset_token):
        """
        Send password reset email with HTML template
        
        Args:
            user_email (str): User's email address
            user_name (str): User's name
            reset_token (str): Password reset token
        
        Returns:
            dict: Email sending result
        """
        template = self.env.get_template('password_reset.html')
        
        app_name = os.getenv('API_TITLE', 'Stores REST API')
        api_url = os.getenv('API_URL', 'http://localhost:5000')
        
        context = {
            'app_name': app_name,
            'user_name': user_name,
            'email': user_email,
            'reset_token': reset_token,
            'reset_url': f"{api_url}/reset-password?token={reset_token}",
            'year': datetime.now().year
        }
        
        html_content = template.render(**context)
        
        text_content = f"""
Hello {user_name}!

We received a request to reset your password for your {app_name} account.

Your password reset token is: {reset_token}

This token will expire in 15 minutes.

If you didn't request this password reset, please ignore this email.

Best regards,
The {app_name} Team
"""
        
        subject = "Password Reset Request 🔐"
        return self._send_email(user_email, subject, html_content, text_content)
    
    def send_notification_email(self, user_email, user_name, subject, message, details=None):
        """
        Send general notification email with HTML template
        
        Args:
            user_email (str): User's email address
            user_name (str): User's name
            subject (str): Email subject
            message (str): Main message content
            details (str, optional): Additional details HTML
        
        Returns:
            dict: Email sending result
        """
        template = self.env.get_template('notification.html')
        
        app_name = os.getenv('API_TITLE', 'Stores REST API')
        
        context = {
            'app_name': app_name,
            'user_name': user_name,
            'subject': subject,
            'message': message,
            'details': details or '',
            'year': datetime.now().year
        }
        
        html_content = template.render(**context)
        
        text_content = f"""
Hello {user_name}!

{message}

{details or ''}

Best regards,
The {app_name} Team
"""
        
        return self._send_email(user_email, subject, html_content, text_content)


# Create singleton instance
email_service = EmailService()
