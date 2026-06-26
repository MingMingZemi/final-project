# Changelog

All notable changes to the JobGen project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Comprehensive documentation for all project components
- AI prompts centralization and management system

## [2.1.0] - 2025-08-12

### Added

- **MCP Architecture Implementation**
  - Converted pagination helpers to MCP class format
  - Implemented ApplyButtonsToolkit class for standardized button detection
  - Added ContinueButtonsToolkit for form navigation
  - Created LoginButtonsToolkit and RegisterButtonsToolkit for authentication flows
  - Introduced ButtonToolkit and TextboxToolkit for UI element detection

- **OpenAI Service Enhancement**
  - Implemented singleton pattern for OpenAIService class
  - Added comprehensive example usage and testing functions
  - Improved error handling and logging

- **JobGen Service Improvements**
  - Moved JWT token from payload to Authorization headers
  - Refactored service methods to use proper instance variables
  - Enhanced error checking and response handling
  - Added comprehensive test functions for all API endpoints

- **Database Optimization**
  - Implemented thread-local SQLite connections with WAL mode
  - Added connection pooling and retry mechanisms
  - Enhanced concurrency handling with busy timeout settings
  - Improved database locking and synchronization

### Changed

- **LinkedIn Job Scraper**
  - Enhanced scrolling implementation with proper eval_on_selector usage
  - Improved job loading and pagination handling
  - Better error handling for apply button detection
  - Optimized job data extraction and processing

- **API Architecture**
  - Standardized all service classes to follow MCP pattern
  - Improved dependency injection across all components
  - Enhanced logging and console output consistency
  - Better separation of concerns in service classes

### Fixed

- Fixed double-clicking issue in LinkedIn apply button functionality
- Resolved JavaScript vs Playwright click conflicts
- Corrected eval_on_selector parameter types and usage
- Fixed database connection issues in multi-threaded environment

## [2.0.0] - 2025-07-29

### Added

- **Multi-Platform Job Scraping**
  - LinkedIn job scraper with Easy Apply detection
  - SEEK job scraper integration
  - Indeed job scraper with RapidAPI integration
  - Comprehensive job data extraction and storage

- **Automated Form Filling**
  - LinkedIn Easy Apply form automation
  - External job application form filling
  - Dynamic form field detection and completion
  - Resume and cover letter upload automation

- **Job Application Management**
  - Job application tracking and status management
  - Duplicate job detection using description hashing
  - Application outcome reporting and analytics
  - Account management for different job platforms

### Changed

- Restructured project to support multiple job platforms
- Enhanced error handling and retry mechanisms
- Improved user interface with Rich console integration
- Better configuration management with environment variables

### Security

- Implemented secure token management for API authentication
- Added proper session handling for job platform logins
- Enhanced data privacy with secure storage practices

## [1.5.0] - 2025-07-15

### Added

- **Web Automation Framework**
  - Playwright integration for browser automation
  - Page navigation and element interaction
  - Modal detection and handling
  - Session state management

- **AI Integration**
  - OpenAI GPT-4o integration for content generation
  - Intelligent button and form detection
  - Automated response generation for application questions
  - Resume and cover letter customization

### Changed

- Migrated from requests-based scraping to browser automation
- Enhanced job matching algorithms
- Improved application success rates

## [1.0.0] - 2025-06-01

### Added

- **Core Job Application System**
  - Basic job search and application functionality
  - User profile and preference management
  - Simple web scraping capabilities
  - Database integration for job storage

- **Authentication System**
  - User registration and login
  - JWT token-based authentication
  - Secure API communication

- **Basic UI Components**
  - Command-line interface
  - Configuration management
  - Logging and error reporting

### Infrastructure

- Docker containerization
- SQLite database setup
- Environment configuration
- Testing framework

## API Changes

### Breaking Changes

#### v2.1.0

- `jobgen_service.py`: Moved JWT token from request payload to Authorization headers
- All service classes now require proper initialization with dependency injection
- Button detection methods now return structured objects instead of simple values

#### v2.0.0

- Complete restructure of job scraping architecture
- New MCP-based class system for all services
- Changed database schema for multi-platform support

### Deprecations

#### v2.1.0

- Old global function-based approach for OpenAI integration (use OpenAIService singleton)
- Direct database access methods (use DB_services class)

#### v2.0.0

- Legacy scraping methods using requests library
- Simple form filling without AI assistance

### From v1.5.0 to v2.0.0

1. **Update Scraping Methods**
   - Replace requests-based scraping with Playwright automation
   - Update selectors to work with dynamic content
   - Implement proper wait conditions

2. **Database Migration**
   - Run database migration scripts for new schema
   - Update data access patterns to use new service classes

## Contributors

- Team Cherry (W18B)
- COMP3900 Capstone Project
- UNSW CSE

## Support

For questions about specific changes or migration assistance:

1. Check the documentation in `/docs/`
2. Review the API documentation in `/docs/api.md`
3. Consult the troubleshooting guide in `/docs/troubleshooting.md`

---

**Note**: This changelog follows semantic versioning. Version numbers are formatted as MAJOR.MINOR.PATCH where:

- MAJOR: Incompatible API changes
- MINOR: Backwards-compatible functionality additions
- PATCH: Backwards-compatible bug fixes
