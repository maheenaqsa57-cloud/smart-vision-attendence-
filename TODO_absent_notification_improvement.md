# Absent Notification Email Improvement

## Current Issues

- Basic email function with minimal error handling
- Hardcoded email content, doesn't use additional message from form
- No proper feedback to user on email sending status
- Email credentials hardcoded in app.py (security issue)

## Planned Improvements

- [ ] Enhance send_absent_notification function with better error handling and logging
- [ ] Include additional message from form in email content
- [ ] Return email sending status in API response
- [ ] Update frontend to show email sending feedback
- [ ] Move email credentials to environment variables
- [ ] Add email validation and retry logic

## Files to Edit

- app.py: Improve email function and /recognize endpoint
- absent_notification.html: Update frontend for better user feedback

## Testing

- [ ] Test successful email sending
- [ ] Test error handling when email fails
- [ ] Test with additional message content
- [ ] Verify email formatting and content
