# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Security Features

### Database Security

#### SQL Injection Prevention
- **Parameterized Values**: Tool parameters passed as SQL values are bound through SQLite placeholders such as `?`
- **Identifier Validation**: Database names, table names, column names, and PRAGMA identifiers interpolated into server-owned SQL must use letters, digits, and underscores, with a letter or underscore first
- **Privileged Raw SQL Tools**: `execute_sql` and `query_sql` intentionally execute caller-supplied SQL text. Treat access to these tools as privileged database access, not as a general-purpose untrusted input surface
- **No Shell Execution Path**: SQL and string parameters are not passed to `os.system`, `subprocess`, or shell command strings

#### Access Control
- **Path Validation**: All file operations are restricted to configured base directories
- **Directory Traversal Protection**: Path resolution prevents `../` attacks
- **Permission Validation**: File system permissions are checked before operations

#### Data Integrity
- **WAL Mode**: Write-Ahead Logging for crash recovery and concurrent access
- **Integrity Checks**: Regular PRAGMA integrity_check operations
- **Backup Verification**: Backup files are validated after creation
- **Transaction Rollback**: Failed operations are automatically rolled back

### Audit & Compliance

#### Audit Trail
- **Complete Logging**: All database operations are logged with timestamps
- **Tamper Detection**: Audit logs use append-only JSONL format
- **Schema Validation**: Audit entries validated against defined schema
- **Retention Policy**: Configurable audit log retention periods

#### Session Management
- **State Tracking**: Complete session state validation and monitoring
- **Connection Limits**: Maximum connection limits prevent resource exhaustion
- **Timeout Enforcement**: Query and connection timeouts prevent hang conditions
- **Resource Monitoring**: Memory and disk usage tracking

### Agent Security

#### Multi-Agent Access Control

| Agent Type | Database Read | Database Write | File System | Audit Access |
|------------|---------------|----------------|-------------|--------------|
| Claude Desktop | ✅ Full | ✅ Full | ✅ Restricted | ✅ Read/Write |
| Codex Agent | ✅ Full | ✅ Restricted | ✅ Restricted | ✅ Read Only |
| GitHub Copilot | ✅ Read Only | ❌ None | ✅ Read Only | ❌ None |
| ChatGPT | ❌ None | ❌ None | ❌ None | ❌ None |
| Custom Agents | ⚠️ Configurable | ⚠️ Configurable | ⚠️ Configurable | ⚠️ Configurable |

#### Authentication & Authorization
- **Agent Identification**: All operations tagged with agent context
- **Permission Enforcement**: Role-based access control for different agent types
- **API Rate Limiting**: Configurable rate limits prevent abuse
- **Resource Quotas**: Memory and disk usage limits per agent

### Configuration Security

#### Secure Defaults
- **Minimal Permissions**: Default configuration uses least privilege principle
- **Safe Settings**: Production-safe SQLite PRAGMA settings
- **Audit Enabled**: Audit logging enabled by default
- **Validation Required**: Input validation cannot be disabled

#### Environment Protection
- **Configuration Validation**: All configuration files validated on startup
- **Environment Variables**: Sensitive settings via environment variables
- **Secrets Management**: No hardcoded credentials or API keys
- **Development Mode**: Debug features disabled in production

## Vulnerability Reporting

### How to Report a Security Vulnerability

If you discover a security vulnerability, please follow these steps:

1. **Do NOT** create a public GitHub issue
2. **Email** the security team at: `security@[your-domain].com`
3. **Include** the following information:
   - Description of the vulnerability
   - Steps to reproduce the issue
   - Potential impact assessment
   - Suggested fix (if available)

### Response Timeline

- **Initial Response**: Within 24 hours
- **Vulnerability Assessment**: Within 72 hours
- **Security Patch**: Within 7 days for critical issues
- **Public Disclosure**: After patch is available and users notified

### Security Updates

Security updates will be:
- Released as patch versions (e.g., 1.0.1, 1.0.2)
- Documented in CHANGELOG.md with security impact
- Announced via GitHub releases and security advisories

## Security Best Practices

### For Administrators

#### Deployment
- **Use HTTPS**: Always deploy with TLS encryption
- **Network Isolation**: Restrict network access to necessary ports only
- **Regular Updates**: Apply security patches promptly
- **Backup Encryption**: Encrypt database backups at rest

#### Monitoring
- **Audit Log Review**: Regular review of audit logs for suspicious activity
- **Performance Monitoring**: Monitor for unusual resource usage patterns
- **Access Logging**: Log all administrative access attempts
- **Integrity Verification**: Regular database integrity checks

#### Configuration
- **Secure Directories**: Ensure database directories have appropriate permissions
- **Log Rotation**: Configure audit log rotation to prevent disk exhaustion
- **Resource Limits**: Set appropriate memory and connection limits
- **Agent Restrictions**: Configure agent permissions based on use case

### For Developers

#### Code Security
- **Input Validation**: Always validate user inputs before processing
- **Error Handling**: Never expose internal details in error messages
- **Logging**: Sanitize sensitive data before logging
- **Dependencies**: Keep dependencies updated and scan for vulnerabilities

#### Testing
- **Security Tests**: Include security test cases in test suite
- **Penetration Testing**: Regular security testing of integrations
- **Code Review**: Security-focused code reviews for all changes
- **Static Analysis**: Use static analysis tools to detect security issues

## Compliance Considerations

### Data Protection
- **Data Minimization**: Only collect and store necessary data
- **Encryption**: Encrypt sensitive data at rest and in transit
- **Access Controls**: Implement proper access controls for personal data
- **Retention Policies**: Define and enforce data retention policies

### Audit Requirements
- **Complete Trails**: Maintain complete audit trails of all operations
- **Tamper Evidence**: Audit logs designed to detect tampering attempts
- **Compliance Reporting**: Generate compliance reports from audit data
- **Data Exports**: Secure export capabilities for compliance purposes

## Security Incident Response

### Incident Classification

#### Critical (P0)
- Remote code execution vulnerabilities
- SQL injection leading to data breach
- Authentication bypass
- Privilege escalation

#### High (P1)
- Data exposure without authentication
- Denial of service vulnerabilities
- Local privilege escalation
- Audit log tampering

#### Medium (P2)
- Information disclosure
- Cross-site scripting in web interfaces
- Weak cryptographic implementation
- Configuration vulnerabilities

#### Low (P3)
- Security misconfigurations
- Weak default settings
- Information leakage in error messages
- Missing security headers

### Response Actions

1. **Immediate**: Contain the threat and assess impact
2. **Short-term**: Develop and test security patch
3. **Medium-term**: Deploy patch and notify users
4. **Long-term**: Improve security processes to prevent recurrence

## Contact Information

For security-related questions or concerns:
- **Security Team**: `security@[your-domain].com`
- **General Issues**: GitHub Issues (for non-security bugs only)
- **Documentation**: See TECHNICAL_SPEC.md for implementation details

---

**Note**: This security policy is reviewed quarterly and updated as needed to address new threats and vulnerabilities.
