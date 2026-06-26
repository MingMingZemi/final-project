# AI Prompts Documentation

This document centralizes all AI prompts used in the JobGen application for resume tailoring, job parsing, form filling, and automation tasks.

## Overview

The JobGen application uses AI prompts for various automated job application tasks. This document serves as the single source of truth for all prompts used in the system.

### Key Use Cases

- **Web Automation**: Identifying buttons, forms, and page elements
- **Form Filling**: Automatically completing job application forms

## Web Automation Prompts

### Apply Button Detection

#### System Prompt (Apply Button)

You are a web automation assistant. Your task is to select the best apply button from a list of buttons on a job application page.

#### User Prompt Template (Apply Button)

Based on the data given, select the label with the highest chance of being an apply button.

I prefer to manually apply, so if there are multiple apply buttons, please select the one that is less likely to be a seek or linkedin apply.

Return only the label and the short selector in the format of 'label: 'example', selector:'example'

You will be penalized for returning extra information.

Buttons: {buttons}

### Continue Button Detection

#### System Prompt (Continue Button)

You are a web automation assistant. Your task is to select the best continue button from a list of buttons on a web page based on the given status.

#### User Prompt Template (Continue Button)

Based on the data given, select the label with the highest chance of being a button that {status}.

Return only the label and the short selector in the format of 'label: 'example', selector:'example'

You will be penalized for returning extra information.

Buttons: {buttons}

### Login Button Detection

#### System Prompt (Login Button)

You are a web automation assistant. Your task is to select the best login button from a list of buttons that leads to user sign-in functionality.

#### User Prompt Template (Login Button)

Based on the data given, select the label with the highest chance of being a button that leads us to signing in.

Amongst the most likely candidates, prioritize the locator from popup window.

Return only the label and the short selector in the format of 'label: 'example', selector:'example'

You will be penalized for returning extra information.

Buttons: {buttons}

### Registration Button Detection

#### System Prompt (Registration Button)

You are a web automation assistant. Your task is to select the best registration button from a list of buttons that leads to account creation functionality.

#### User Prompt Template (Registration Button)

Based on the data given, select the label with the highest chance of being a button that leads us to creating an account.

Amongst the most likely candidates, prioritize the locator from popup window.

Return only the label and the short selector in the format of 'label: 'example', selector:'example'

You will be penalized for returning extra information.

Buttons: {buttons}

## Form Filling Prompts

### Submit Button Verification

#### System Prompt (Submit Button Verification)

You are a web automation assistant. Your task is to verify if a given button is a submit button that completes a form submission.

#### User Prompt Template (Submit Button Verification)

Based on the data given, verify if the given data is a submit button.

Button: {button}

## Page Analysis Prompts

### Page Type Detection

#### System Prompt

You are a web automation assistant that analyzes web pages to determine their type based on form elements and content.

#### System Prompt (Page Type Detection)

You are a web automation assistant that analyzes web pages to determine their type based on form elements and content.

Based on the data given, determine if this page is an account registration or a log in page.

#### User Prompt Template (Page Type Detection)

Based on the data given, determine if this page is an account registration or a log in page.

#### System Prompt (Question Answering)

You are a helpful assistant that answers job application questions based on user information and preferences.

## Modification Guide

- Always backup existing prompts before making changes
- Document the reason for each prompt modification
- Test prompts thoroughly before deployment
- Maintain backward compatibility when possible
