# Old Implementation (Ad-Hoc Approach)

This folder contains the first attempt at the News Aggregator solution, built without following structured methodologies like Test-Driven Development (TDD) or systematic planning.

## What Was Built

A Streamlit web application that:
- Fetches news from NewsAPI
- Extracts locations and companies from news text
- Fetches weather and stock data
- Stores everything in SQLite in-memory database
- Displays news with related data in a web UI

## Issues Found During Development

1. **SQLite Threading Error** - Discovered at runtime when Streamlit tried to access DB from multiple threads
2. **NewsAPI Endpoint Issues** - `/everything` endpoint required query parameter, discovered by trial and error
3. **No Date Coverage** - Initially only fetched today's headlines, had to retrofit date-based fetching
4. **No Entity Extraction Validation** - Pattern matching was untested and may miss entities
5. **No Error Handling Tests** - Unknown behavior when APIs fail or return unexpected data

## Why It Was Problematic

- **Reactive bug fixing** instead of proactive prevention
- **No tests** to verify functionality
- **No clear plan** before implementation started
- **Discovered requirements** during implementation (should have been upfront)
- **Technical debt** accumulated quickly

## Lessons Learned

This implementation demonstrates why structured methodologies (TDD, Brainstorming, Planning) exist:
- They prevent bugs before they happen
- They surface edge cases early
- They create confidence in the code
- They make changes safer

The new implementation will use:
- **Test-Driven Development (TDD)**
- **Brainstorm → Plan → Execute** workflow
- **Systematic debugging** when issues arise
- **Verification before completion**
