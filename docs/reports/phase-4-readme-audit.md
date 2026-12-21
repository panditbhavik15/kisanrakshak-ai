# Phase 4 README rewrite audit

## Old README headings (section titles)
- 🌾 KisanRakshak AI (title)
- 🌱 Overview
- 🎯 Problem Statement
- 💡 Our Solution
- 🚀 Key Features
- 🛠️ Technology Stack
- 🏗️ Architecture
- 🧩 Reusable Component Architecture
- 📱 Responsive Design
- ♿ Accessibility
- 🔄 Application States
- 🔐 Roles & Security Architecture
- 🔌 Future API Integration
- ⚡ Performance
- 🎨 Design Philosophy
- 🧪 Example User Journey
- 🌾 Why KisanRakshak AI?
- 🏆 Smart India Hackathon
- 📂 Suggested Project Structure
- 🚀 Getting Started
- 🔮 Future Scope
- 🌍 Impact
- ⚠️ Disclaimer
- 🤝 Contributing
- 📜 License
- 👨‍💻 Project

## New README headings
- # KisanRakshak AI
- ## Status
- ## Research program
- ## Architecture
- ## Module map
- ## Quickstart
- ### Frontend (dashboard)
- ## Data status
- ## Limitations
- ## Paper → code traceability
- ## How to cite
- ## License and contributing

## Preserved sections
- Frontend (dashboard) setup instructions preserved verbatim in "### Frontend (dashboard)".

## Removed sections (with reason)
- Marketing/feature sections (Key Features, Design Philosophy, etc.) removed to make README a research-program document; content lives in docs/ and frontend.
- Accuracy/claim language removed per constraints.
- "validated/field-tested/deployed/peer-reviewed" wording removed.

## grep hit list for README-6
Command: grep -niE "(validated|field-tested|deployed|peer-reviewed)" README.md
Hits:
- Line 5: "Design and architecture research phase; no hardware validation, no field trials, no peer-reviewed publication yet."
Justification: required Status sentence (negation); not a capability claim.

## old-README preserved at docs/reports/old-README.md
