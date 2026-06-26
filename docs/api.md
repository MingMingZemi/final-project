# API Documentation

This project does not currently expose any public API endpoints. The autonomous job applying agent is designed to run as a standalone script or service, and is executed using:

All core functionality is handled internally, and there is no HTTP interface for external control or integration at this time. If API endpoints are required in the future, they can be added to support remote control, scheduling, or integration with other services.

## Usage

To run the agent, simply execute the main module as shown below. The agent will perform its job application tasks autonomously based on the configured environment and user data.

```bash
cd src
python -m main <email>
```
