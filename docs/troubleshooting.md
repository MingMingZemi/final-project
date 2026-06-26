# Troubleshooting Guide

Common issues and solutions for the JobGen AI Agent.

## Common Error Codes

### ERR_FORM_BLOCKED
**Cause**: CAPTCHA or rate limiting  
**Solution**:
```bash
# Clear storage states and increase delays
rm src/storage_states/*.json
# Edit src/contexts/helper.py - increase human_delay()
```

### ERR_LOGIN_REQUIRED
**Cause**: Session expired or corrupted storage state  
**Solution**:
```bash
cd src
playwright codegen --save-storage=storage_states/linkedin_storage_state.json linkedin.com
playwright codegen --save-storage=storage_states/seek_storage_state.json seek.com.au
```

### ERR_SUBMIT_FAILED
**Cause**: Network timeout or validation errors  
**Solution**: Check network, verify required fields, increase timeouts

### ERR_SITE_TIMEOUT / ERR_ELEMENT_NOT_FOUND
**Cause**: Slow loading or DOM changes  
**Solution**:
```python
# Increase timeouts in protocol files
self.page.goto(url, timeout=120_000)  # from 60_000
self.page.wait_for_selector(selector, timeout=30_000)  # from 15_000
```

## Authentication Issues

### Storage State Problems
**Symptoms**: Constant login redirects, authentication loops
```bash
# Fix: Re-create storage states
rm src/storage_states/*.json
playwright codegen --save-storage=storage_states/linkedin_storage_state.json https://linkedin.com/login
```

### Account Locked
**Symptoms**: "Account temporarily locked" messages  
**Solution**: Login manually, complete security verification, wait 24h, recreate storage states

### Two-Factor Authentication
**Solution**: Use headed mode during authentication
```bash
playwright codegen --save-storage=storage_states/linkedin_storage_state.json linkedin.com
# Complete 2FA manually during session
```

## Form Filling Issues

### Fields Not Filled
**Debug**:
```python
# Check field visibility and FAQ data
console.print(f"Field: {label_text} ({tag}, {input_type})")
faq = self.jobgen_service.job_apply_faq()
print(f"FAQ keys: {list(faq.keys())}")
```

### File Upload Failures
**Solution**:
```python
# Verify file download in upload_file()
if os.path.exists(file_path):
    file_input.set_input_files(file_path)
else:
    print(f"File not found: {file_path}")
```

## Job Board Changes

### LinkedIn Selectors
| Element | Current | Alternative |
|---------|---------|-------------|
| Apply Button | `button[aria-label*="Easy Apply"]` | `button:has-text("Easy Apply")` |
| Job Title | `h1.jobs-unified-top-card__job-title` | `[data-automation="job-detail-title"]` |

### SEEK Selectors
| Element | Location | Pattern |
|---------|----------|---------|
| Job Cards | `protocol/SEEK.py` | `article[data-automation^="normalJob"]` |
| Quick Apply | `protocol/SEEK.py` | `button[data-automation="job-detail-apply"]` |

**Update Process**: Inspect → Update selector → Test → Add fallbacks

## API Issues

### OpenAI Rate Limits (429)
**Solution**:
```python
# Add exponential backoff
def api_call_with_retry(func, max_retries=3):
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if "rate limit" in str(e).lower():
                time.sleep((2 ** attempt) + random.uniform(0, 1))
                continue
            raise e
```

### Poor AI Responses
**Debug**:
```python
# Check FAQ quality
faq_data = self.jobgen_service.job_apply_faq()
for key, value in faq_data.items():
    if not value or len(value.strip()) < 3:
        console.print(f"[red]Poor FAQ data for {key}: {value}[/red]")
```

## Database Issues

### SQLite Locked
**Solution**: Already implemented in `_execute()` with exponential backoff

### Duplicate Applications
**Debug**:
```python
# Check hash consistency
hash1 = DB_services.hash_description(description)
print(f"Hash: {hash1}")
```

### Clear Database
```python
db = DB_services()
db.clear_database()
```

## Browser Issues

### Installation Problems
```bash
playwright install --with-deps chromium
# For Docker: already handled in Dockerfile
```

### Debugging Mode
```python
# Change headless=False in contexts/helper.py launch_browser()
headless=False  # For debugging
```

### Memory Issues
- Close pages after use: `self.page.close()`
- Process jobs in smaller batches
- Limit concurrent operations

## Environment Issues

### Missing Variables
```bash
# Check .env file contains:
DB_NAME="JobGen.db"
PASSWORD="your_password"
OPENAI_API_KEY="sk-..."
HF_API_KEY="hf_..."
```

### Docker Problems
```bash
# Clear cache and rebuild
docker system prune -a
docker compose build --no-cache
docker compose logs jobgenagent
```

### Permissions
```bash
chmod 644 src/storage_states/*.json
chown $USER:$USER src/storage_states/*.json
```

## Performance Optimization

### Slow Processing
- Use specific selectors: `input:visible` instead of `input`
- Reduce unnecessary waits
- Increase timeouts for slow connections

### Resource Usage
- Close unused browser tabs
- Use lighter AI models for simple tasks
- Implement job batching

## Debugging Tools

### Screenshots
```python
def debug_screenshot(page, filename):
    page.screenshot(path=f"debug_{filename}.png")
```

### Logging
```python
# Enable verbose output
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Field Analysis
```python
# Analyze form fields
fields = page.locator("input, textarea, select").all()
for i, field in enumerate(fields):
    console.print(f"Field {i}: {field.get_attribute('type')}")
```

## Quick Diagnostics

### Check Logs
```bash
docker compose logs jobgenagent
python -m main "email@example.com" 2>&1 | tee debug.log
```

### Common Patterns
- `TimeoutError` → Update selectors or increase timeout
- `sqlite3.OperationalError` → Check permissions, restart
- `rate limit exceeded` → Wait or upgrade API plan
- `ERR_FORM_BLOCKED` → Clear cookies, different session

### Help Escalation
1. Check this guide
2. Review recent code changes
3. Test components individually
4. Create bug report with:
   - Error messages & screenshots
   - Steps to reproduce
   - Environment details

---
**Updated**: August 2025