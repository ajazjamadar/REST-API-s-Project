# HTML Email System Documentation

## 📧 Overview
Professional HTML email system using Mailgun API and Jinja2 templates for beautiful, responsive emails.

## 📁 File Structure
```
├── email_service.py                 # Main email service class
├── templates/
│   └── emails/
│       ├── welcome.html            # Welcome email template
│       ├── password_reset.html     # Password reset template
│       └── notification.html       # General notification template
├── resources/
│   ├── user.py                     # Uses email service for registration
│   └── tasks.py                    # Background email tasks
└── test_email_templates.py         # Test script for emails
```

## 🎨 Email Templates

### 1. Welcome Email (`welcome.html`)
**Sent when**: New user registers
**Features**:
- Gradient purple header
- Feature list with checkmarks
- Account details box
- CTA button to API documentation
- User personalization

**Usage**:
```python
from email_service import email_service

email_service.send_welcome_email(
    user_email="user@example.com",
    user_name="John Doe",
    username="johndoe"
)
```

### 2. Password Reset Email (`password_reset.html`)
**Sent when**: User requests password reset
**Features**:
- Pink/red gradient header
- Large token display
- Security warning
- Reset link button
- 15-minute expiration notice

**Usage**:
```python
email_service.send_password_reset_email(
    user_email="user@example.com",
    user_name="John Doe",
    reset_token="ABC123XYZ"
)
```

### 3. Notification Email (`notification.html`)
**Sent when**: General notifications needed
**Features**:
- Blue gradient header
- Flexible content area
- Custom subject and message
- Optional details section

**Usage**:
```python
email_service.send_notification_email(
    user_email="user@example.com",
    user_name="John Doe",
    subject="Order Confirmation",
    message="Your order has been received!",
    details="<p><strong>Order #:</strong> 12345</p>"
)
```

## 🔧 Email Service Class

### EmailService
Main class for sending HTML emails via Mailgun.

**Methods**:
- `send_welcome_email(user_email, user_name, username)` - Send welcome email
- `send_password_reset_email(user_email, user_name, reset_token)` - Send reset email
- `send_notification_email(user_email, user_name, subject, message, details)` - Send custom email
- `_send_email(to_email, subject, html_content, text_content)` - Internal send method

**Features**:
- Automatic HTML and plain text versions
- Jinja2 template rendering
- Error handling
- Environment variable configuration
- 10-second timeout protection

## ⚙️ Configuration

### Environment Variables (.env)
```bash
# Mailgun Configuration
MAILGUN_API_KEY=your-mailgun-api-key
MAILGUN_DOMAIN=your-mailgun-domain

# API Configuration
API_TITLE=Stores REST API
API_URL=http://localhost:5000
```

### Template Variables
All templates support these variables:
- `{{ app_name }}` - Application name (from API_TITLE)
- `{{ user_name }}` - User's display name
- `{{ email }}` - User's email address
- `{{ api_url }}` - API base URL
- `{{ year }}` - Current year

## 🧪 Testing

### Test Individual Templates
```powershell
python test_email_templates.py
```

This will send test emails for all three templates.

### Test During Registration
```powershell
# Register a new user - welcome email sent automatically
curl -X POST http://localhost:5000/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "SecurePass123!",
    "email": "your-email@example.com",
    "first_name": "Test"
  }'
```

## 🎨 Template Customization

### Modify Colors
Edit the gradient colors in each template:

**Welcome Email** (Purple):
```css
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
```

**Password Reset** (Pink):
```css
background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
```

**Notification** (Blue):
```css
background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
```

### Add New Template
1. Create HTML file in `templates/emails/`
2. Add method in `email_service.py`:
```python
def send_custom_email(self, user_email, user_name, **kwargs):
    template = self.env.get_template('custom.html')
    html_content = template.render(
        app_name=os.getenv('API_TITLE'),
        user_name=user_name,
        **kwargs
    )
    return self._send_email(user_email, subject, html_content)
```

## 🚀 Background Tasks

### With RQ (Redis Queue)
```python
from flask import current_app
from resources.tasks import send_user_registration_email

# Queue the email task
if current_app.queue:
    current_app.queue.enqueue(
        send_user_registration_email,
        email,
        name,
        username
    )
```

### Synchronous (No Redis)
```python
from email_service import email_service

# Send immediately
email_service.send_welcome_email(email, name, username)
```

## 📱 Responsive Design
All templates are mobile-responsive:
- Max-width: 600px
- Flexible layouts
- Touch-friendly buttons
- Readable font sizes

## ✉️ Plain Text Fallback
All emails include plain text versions for email clients that don't support HTML.

## 🔒 Security
- 10-second timeout on requests
- Environment variable credentials
- No hardcoded sensitive data
- Sanitized email addresses

## 📊 Email Features

### Welcome Email
- ✓ Gradient header
- ✓ Personalized greeting
- ✓ Feature checklist
- ✓ Account details box
- ✓ API documentation link
- ✓ Professional footer

### Password Reset
- ✓ Security warning
- ✓ Large token display
- ✓ Expiration notice
- ✓ Reset button
- ✓ Ignore instructions

### Notification
- ✓ Custom subject
- ✓ Flexible content
- ✓ Optional details
- ✓ Professional layout

## 🐛 Troubleshooting

### Emails Not Sending
1. Check Mailgun credentials in `.env`
2. Verify Mailgun domain is active
3. Check email logs in Mailgun dashboard
4. Test with `test_email_templates.py`

### Template Not Found
```python
FileNotFoundError: [Errno 2] No such file or directory
```
**Solution**: Ensure templates are in `templates/emails/` directory

### Jinja2 Errors
```python
jinja2.exceptions.UndefinedError
```
**Solution**: Check all template variables are provided in context

## 📈 Next Steps
1. Customize email templates with your branding
2. Add more email types (order confirmation, shipping, etc.)
3. Set up email analytics in Mailgun
4. Add email preferences for users
5. Implement email scheduling

## 📝 Notes
- Emails sent via Mailgun sandbox require recipient authorization
- Production domains have no sending limits
- All timestamps use UTC
- Templates support multiple languages with Jinja2
