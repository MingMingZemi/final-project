# Release Process

This document outlines the release process for the JobGen AI Agent project, including branch management, versioning, and deployment procedures.

## Branch Management

### Branch Structure

- **`main`** - Production-ready code, stable releases only
- **Feature branches** - Named using JIRA ticket format: `W18BCHERRY-{ticket-number}-{description}`
- **`error-logger`** - Current development branch for error handling features
- **Hotfix branches** - `hotfix-{version}-{description}` for critical production fixes

### Branch Naming Convention

```
Feature branches: W18BCHERRY-{ticket-number}-{short-description}
Hotfix branches:  hotfix-{version}-{description}
Release branches: release-{version}
```

Examples:
- `W18BCHERRY-42-Create-a-form-filler-for-LinkedIn`
- `W18BCHERRY-55-Improve-external-apply-coverage`
- `hotfix-1.2.1-linkedin-auth-fix`
- `release-1.3.0`

### Branch Workflow

1. **Feature Development**
   ```bash
   git checkout main
   git pull origin main
   git checkout -b W18BCHERRY-{ticket}-{description}
   ```

2. **Pull Request Process**
   - Create PR against `main` branch
   - Require at least 1 code review
   - Ensure all tests pass
   - Squash commits when merging

3. **Hotfix Process**
   ```bash
   git checkout main
   git checkout -b hotfix-{version}-{description}
   # Make fix
   git checkout main
   git merge hotfix-{version}-{description}
   git tag v{version}
   ```

## Release Process

### 1. Pre-release Checklist

- [ ] All features for the release are merged to `main`
- [ ] All tests pass locally and in CI
- [ ] Documentation is updated
- [ ] Version number is decided
- [ ] Release notes are prepared

### 2. Create Release Branch

```bash
git checkout main
git pull origin main
git checkout -b release-{version}
```

### 3. Version Bump

Update version in relevant files:
- Update `changelog.md` with new version and changes
- Update any version references in documentation
- Update Docker image tags if needed

### 4. Testing

```bash
# Manual testing (no automated tests currently)
# Test Docker image build
docker compose build

# Test application run
docker compose run --rm jobgenagent python -m main "test@example.com"

# Verify key functionality manually:
# 1. LinkedIn login and job scraping
# 2. SEEK login and job scraping  
# 3. Form filling on external sites
# 4. Database operations
```

### 5. Create Release

```bash
# Merge release branch to main
git checkout main
git merge release-{version}

# Create and push tag
git tag -a v{version} -m "Release version {version}"
git push origin main --tags
```

### 6. Docker Release

```bash
# Build production image
docker build -t jobgenagent:{version} .
docker tag jobgenagent:{version} jobgenagent:latest

# Push to registry (if using one)
# docker push jobgenagent:{version}
# docker push jobgenagent:latest
```

### 7. Post-release

- [ ] Update deployment environment
- [ ] Notify team of new release
- [ ] Monitor for any issues
- [ ] Clean up release branch

## Release Notes Process

### Format

```markdown
## [Version] - YYYY-MM-DD

### Added
- New features

### Changed
- Changes to existing functionality

### Deprecated
- Features marked for removal

### Removed
- Removed features

### Fixed
- Bug fixes

### Security
- Security improvements
```

### Example Release Notes

```markdown
## [1.2.0] - 2025-08-12

### Added
- LinkedIn form auto-filler functionality
- External job application tracking
- Error logging and monitoring system

### Changed
- Improved SEEK integration reliability
- Enhanced job matching algorithm

### Fixed
- Authentication timeout issues
- Form selector detection bugs
- Database connection stability

### Security
- Updated dependencies with security patches
- Improved token management
```

## Deployment Strategy

### Environment Progression

1. **Local Development** - Individual developer machines
2. **Staging** - Pre-production testing environment
3. **Production** - Live environment

### Deployment Commands

```bash
# Production deployment
docker compose -f docker-compose.prod.yml up -d

# Staging deployment
docker compose -f docker-compose.staging.yml up -d
```

### Rollback Process

```bash
# Quick rollback to previous version
docker compose down
docker tag jobgenagent:previous jobgenagent:latest
docker compose up -d

# Or rollback to specific version
docker tag jobgenagent:{previous-version} jobgenagent:latest
docker compose up -d
```

## Emergency Procedures

### Critical Bug Fix

1. Create hotfix branch from `main`
2. Implement minimal fix
3. Test thoroughly
4. Fast-track review process
5. Deploy immediately after merge
6. Monitor closely

### Security Vulnerability

1. **Do not** commit sensitive information
2. Create private hotfix branch
3. Coordinate with team lead
4. Prepare security advisory
5. Deploy fix as soon as possible
6. Update security documentation

## Versioning Guidelines

### When to Increment MAJOR

- Breaking API changes
- Removed functionality
- Incompatible database schema changes
- Major architecture changes

### When to Increment MINOR

- New job board integrations
- New AI features
- New API endpoints
- Enhanced form filling capabilities

### When to Increment PATCH

- Bug fixes
- Security patches
- Performance improvements
- Documentation updates
- Dependency updates (non-breaking)

## Tools and Automation

### Required Tools

- Git
- Docker & Docker Compose
- Python 3.8+
- Playwright

### Automation Opportunities

- Automated version bumping
- Automated changelog generation
- Automated Docker builds
- Automated testing in CI/CD
- Automated deployment scripts

---

**Note**: This process should be reviewed and updated as the project evolves. All team members should be familiar with these procedures.