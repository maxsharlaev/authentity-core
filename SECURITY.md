# Security Policy

## Supported Versions

We release patches for security vulnerabilities. Which versions are eligible for receiving security updates depends on the CVSS v3.0 Rating:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

Instead, please report them via one of the following methods:

- **Email**: security@your-domain.com (preferred)
- **GitHub Security Advisory**: Use the "Report a vulnerability" button on the repository's Security tab

### What to Include

When reporting a vulnerability, please include:

- Type of vulnerability
- Full paths of source file(s) related to the vulnerability
- The location of the affected code (tag/branch/commit or direct URL)
- Step-by-step instructions to reproduce the issue
- Proof-of-concept or exploit code (if possible)
- Impact of the issue

### What to Expect

- **Acknowledgment**: We'll acknowledge receipt of your report within 48 hours
- **Initial Assessment**: We'll provide an initial assessment within 7 days
- **Updates**: We'll keep you informed of our progress every 7-10 days
- **Resolution**: We'll work with you to understand and resolve the issue quickly

### Disclosure Policy

- We will maintain confidentiality until the vulnerability is resolved
- We will credit you in the security advisory (unless you prefer to remain anonymous)
- We will notify you before public disclosure

## Security Best Practices

### For Users

1. **Keep dependencies updated**: Regularly update all dependencies
2. **Use strong secrets**: Generate strong `MASTER_KEY` and `SECRET_KEY`
3. **Secure your database**: Use strong passwords and restrict access
4. **Enable HTTPS**: Always use HTTPS in production
5. **IP Whitelisting**: Configure `INTERNAL_API_ALLOWED_IPS` properly
6. **Regular audits**: Review access logs and user permissions regularly

### For Developers

1. **Never commit secrets**: Use `.env` files and ensure they're in `.gitignore`
2. **Validate input**: Always validate and sanitize user input
3. **Use parameterized queries**: Prevent SQL injection
4. **Rate limiting**: Implement rate limiting for API endpoints
5. **Error handling**: Don't expose sensitive information in error messages
6. **Dependency scanning**: Regularly scan dependencies for vulnerabilities

## Known Security Considerations

### Master Key

- The `MASTER_KEY` provides full system access
- Store it securely (environment variables, secrets manager)
- Never commit it to version control
- Rotate it periodically

### Project Keys

- Project keys provide project-level access
- Rotate them if compromised
- Use different keys for different environments

### User Tokens

- Tokens expire after 24 hours (configurable)
- Tokens are revoked on logout
- Store tokens securely on the client side

### IP Whitelisting

- Internal API requires IP whitelist
- Configure `INTERNAL_API_ALLOWED_IPS` in production
- Review and update whitelist regularly

## Security Updates

Security updates will be released as:

- **Critical**: Immediate patch release
- **High**: Patch within 7 days
- **Medium**: Patch within 30 days
- **Low**: Included in next regular release

## Additional Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Python Security Best Practices](https://python.readthedocs.io/en/stable/library/security_warnings.html)
- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)

